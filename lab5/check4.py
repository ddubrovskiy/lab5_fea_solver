import numpy as np
import matplotlib.pyplot as plt
from collections import defaultdict
import math

class Node:
    def __init__(self, x, y):
        self.x = x
        self.y = y

def load_mesh(filename):
    """
    Загружает сетку из вашего формата файла.
    Формат:
      Element 1
      x1 y1
      x2 y2
      x3 y3
      x4 y4
      Element 2
      ...
    """
    nodes = []
    elements = []
    node_map = {}
    node_counter = 0
    
    def get_node(x, y):
        nonlocal node_counter
        key = (x, y)
        if key not in node_map:
            node_map[key] = node_counter
            nodes.append(Node(x, y))
            node_counter += 1
        return node_map[key]
    
    print(f"Загрузка сетки из файла: {filename}")
    with open(filename, 'r') as f:
        current_element = []
        for line in f:
            line = line.strip()
            if not line:
                continue
            
            if "Element" in line:
                if current_element:
                    elements.append(current_element)
                current_element = []
                continue
            
            # Читаем координаты
            parts = line.split()
            if len(parts) >= 2:
                x, y = map(float, parts[:2])
                node_id = get_node(x, y)
                current_element.append(node_id)
    
    # Добавляем последний элемент
    if current_element:
        elements.append(current_element)
    
    print(f"  Узлов: {len(nodes)}")
    print(f"  Элементов: {len(elements)}")
    
    # Определяем тип элементов
    elem_types = defaultdict(int)
    for elem in elements:
        elem_types[len(elem)] += 1
    
    print("  Типы элементов:")
    for n_nodes, count in elem_types.items():
        print(f"    {n_nodes}-угольников: {count}")
    
    return nodes, elements

def check_quad_orientation_signed(nodes_indices, all_nodes):
    """
    Проверяет ориентацию 4-угольного элемента.
    
    Возвращает:
    1  - против часовой стрелки (положительная площадь)
    -1 - по часовой стрелке (отрицательная площадь)
    0  - вырожденный элемент
    """
    if len(nodes_indices) != 4:
        return 0
    
    # Получаем координаты
    points = []
    for idx in nodes_indices:
        node = all_nodes[idx]
        points.append([node.x, node.y])
    
    points = np.array(points)
    
    # Формула шнурка (Shoelace formula) для площади полигона
    x = points[:, 0]
    y = points[:, 1]
    
    # Замыкаем полигон
    x_closed = np.append(x, x[0])
    y_closed = np.append(y, y[0])
    
    # Площадь со знаком
    area = 0.5 * np.sum(x_closed[:-1] * y_closed[1:] - x_closed[1:] * y_closed[:-1])
    
    if abs(area) < 1e-12:
        return 0
    elif area > 0:
        return 1
    else:
        return -1

def check_convexity(nodes_indices, all_nodes):
    """
    Проверяет выпуклость 4-угольника.
    Возвращает True если выпуклый, False если невыпуклый.
    """
    if len(nodes_indices) != 4:
        return True  # для не 4-угольников не проверяем
    
    # Получаем координаты
    points = []
    for idx in nodes_indices:
        node = all_nodes[idx]
        points.append([node.x, node.y])
    
    points = np.array(points)
    
    # Проверяем знаки векторных произведений для всех углов
    signs = []
    
    for i in range(4):
        p0 = points[i]
        p1 = points[(i + 1) % 4]
        p2 = points[(i + 2) % 4]
        
        v1 = p1 - p0
        v2 = p2 - p1
        cross = np.cross(v1, v2)
        signs.append(np.sign(cross))
    
    # Если все знаки одинаковые (не считая нулей) - выпуклый
    non_zero_signs = [s for s in signs if s != 0]
    if len(non_zero_signs) == 0:
        return True  # Все углы 180 градусов (редкий случай)
    
    return all(s == non_zero_signs[0] for s in non_zero_signs)

def calculate_quad_area(nodes_indices, all_nodes):
    """
    Вычисляет площадь 4-угольника со знаком.
    """
    if len(nodes_indices) != 4:
        return 0.0
    
    # Получаем координаты
    points = []
    for idx in nodes_indices:
        node = all_nodes[idx]
        points.append([node.x, node.y])
    
    points = np.array(points)
    x = points[:, 0]
    y = points[:, 1]
    
    # Замыкаем полигон
    x_closed = np.append(x, x[0])
    y_closed = np.append(y, y[0])
    
    # Площадь со знаком
    area = 0.5 * np.sum(x_closed[:-1] * y_closed[1:] - x_closed[1:] * y_closed[:-1])
    return area

def check_mesh_orientation(filename):
    """
    Основная функция для проверки ориентации элементов в сетке.
    """
    print("="*60)
    print("ПРОВЕРКА ОРИЕНТАЦИИ ЭЛЕМЕНТОВ В СЕТКЕ")
    print("="*60)
    
    # Загружаем сетку
    nodes, elements = load_mesh(filename)
    
    # Статистика
    ccw_count = 0  # против часовой стрелки (правильно)
    cw_count = 0   # по часовой стрелке (неправильно)
    zero_area_count = 0  # вырожденные
    non_convex_count = 0  # невыпуклые
    triangle_count = 0
    quad_count = 0
    other_count = 0
    
    wrong_quads = []  # 4-угольники с проблемами
    wrong_triangles = []  # треугольники с проблемами
    
    # Проверяем каждый элемент
    for i, elem in enumerate(elements):
        n_nodes = len(elem)
        
        if n_nodes == 3:
            triangle_count += 1
            # Для треугольников тоже можно проверить ориентацию
            orientation = check_quad_orientation_signed(elem, nodes)  # работает и для 3 узлов
            if orientation == -1:
                wrong_triangles.append(i)
            
        elif n_nodes == 4:
            quad_count += 1
            
            # Проверяем ориентацию
            orientation = check_quad_orientation_signed(elem, nodes)
            
            # Проверяем выпуклость
            is_convex = check_convexity(elem, nodes)
            
            # Площадь
            area = calculate_quad_area(elem, nodes)
            
            if abs(area) < 1e-12:
                zero_area_count += 1
                wrong_quads.append((i, "zero_area", area))
            elif orientation == -1:
                cw_count += 1
                wrong_quads.append((i, "cw", area))
            else:
                ccw_count += 1
            
            if not is_convex:
                non_convex_count += 1
                if (i, "non_convex", area) not in wrong_quads:
                    wrong_quads.append((i, "non_convex", area))
                    
        else:
            other_count += 1
    
    print(f"\nСТАТИСТИКА ОРИЕНТАЦИИ:")
    print(f"  Всего элементов: {len(elements)}")
    print(f"  Треугольников: {triangle_count}")
    print(f"  4-угольников: {quad_count}")
    print(f"  Других: {other_count}")
    
    if quad_count > 0:
        print(f"\nДЛЯ 4-УГОЛЬНИКОВ ({quad_count} шт):")
        print(f"  Правильная ориентация (CCW): {ccw_count} ({ccw_count/quad_count*100:.1f}%)")
        print(f"  Неправильная ориентация (CW): {cw_count} ({cw_count/quad_count*100:.1f}%)")
        print(f"  Вырожденные (нулевая площадь): {zero_area_count} ({zero_area_count/quad_count*100:.1f}%)")
        print(f"  Невыпуклые: {non_convex_count} ({non_convex_count/quad_count*100:.1f}%)")
    
    # Выводим проблемные элементы
    if wrong_quads:
        print(f"\nПРОБЛЕМНЫЕ 4-УГОЛЬНИКИ (первые 10):")
        for i, (elem_id, problem, area) in enumerate(wrong_quads[:10]):
            elem_nodes = elements[elem_id]
            print(f"  Элемент {elem_id}: {problem}, площадь={area:.6e}, узлы={elem_nodes}")
        
        if len(wrong_quads) > 10:
            print(f"  ... и еще {len(wrong_quads) - 10} проблемных элементов")
    
    if wrong_triangles:
        print(f"\nПРОБЛЕМНЫЕ ТРЕУГОЛЬНИКИ (неправильная ориентация): {wrong_triangles}")
    
    # Предупреждения
    if cw_count > 0:
        print(f"\n⚠️  ВНИМАНИЕ: {cw_count} 4-угольников имеют неправильную ориентацию!")
        print("   Это может привести к отрицательным якобианам и ошибкам в МКЭ.")
    
    if non_convex_count > 0:
        print(f"\n⚠️  ВНИМАНИЕ: {non_convex_count} невыпуклых 4-угольников!")
        print("   МКЭ требует выпуклых элементов для корректной работы.")
    
    if zero_area_count > 0:
        print(f"\n⚠️  ВНИМАНИЕ: {zero_area_count} вырожденных 4-угольников!")
        print("   Элементы с нулевой площадью недопустимы.")
    
    print("\n" + "="*60)
    
    # Визуализация
    visualize_mesh_with_orientation(nodes, elements, wrong_quads)
    
    return {
        'nodes': nodes,
        'elements': elements,
        'stats': {
            'total': len(elements),
            'triangles': triangle_count,
            'quads': quad_count,
            'ccw_quads': ccw_count,
            'cw_quads': cw_count,
            'zero_area_quads': zero_area_count,
            'non_convex_quads': non_convex_count,
            'wrong_quads': wrong_quads,
            'wrong_triangles': wrong_triangles
        }
    }

def visualize_mesh_with_orientation(nodes, elements, wrong_quads):
    """
    Визуализирует сетку с цветовой индикацией ориентации элементов.
    """
    print("\nСоздание визуализации...")
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
    
    # 1. Общий вид сетки
    print("  Рисую общий вид сетки...")
    for i, elem in enumerate(elements):
        if len(elem) == 0:
            continue
        
        # Получаем координаты узлов
        coords = []
        for node_id in elem:
            node = nodes[node_id]
            coords.append([node.x, node.y])
        
        coords = np.array(coords)
        
        # Закрываем полигон
        coords_closed = np.vstack([coords, coords[0]])
        
        # Определяем цвет элемента
        if len(elem) == 4:
            orientation = check_quad_orientation_signed(elem, nodes)
            if orientation == 1:
                color = 'lightgreen'
                label = "CCW"
            elif orientation == -1:
                color = 'lightcoral'
                label = "CW"
            else:
                color = 'lightgray'
                label = "Deg"
        else:
            color = 'lightblue'
            label = f"{len(elem)}"
        
        # Рисуем элемент
        ax1.fill(coords_closed[:, 0], coords_closed[:, 1], 
                color=color, alpha=0.6, edgecolor='black', linewidth=0.5)
        
        # Центр элемента для подписи
        center = np.mean(coords, axis=0)
        
        # Подписываем только проблемные или каждый 10-й элемент
        is_wrong = any(i == wq[0] for wq in wrong_quads)
        if is_wrong or i % 10 == 0:
            ax1.text(center[0], center[1], str(i), 
                    fontsize=6, ha='center', va='center',
                    bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.7))
    
    # Узлы
    for i, node in enumerate(nodes):
        ax1.scatter(node.x, node.y, c='red', s=10, alpha=0.7, zorder=5)
        if i % 20 == 0:  # Подписываем каждый 20-й узел
            ax1.text(node.x, node.y, str(i), fontsize=6, ha='right', va='bottom')
    
    ax1.set_aspect('equal')
    ax1.grid(True, alpha=0.3)
    ax1.set_title(f"Сетка: {len(elements)} элементов, {len(nodes)} узлов", fontsize=12)
    ax1.set_xlabel("X")
    ax1.set_ylabel("Y")
    
    # 2. Детальный вид проблемных элементов
    print("  Рисую детальный вид проблемных элементов...")
    if wrong_quads:
        # Находим bounding box всех проблемных элементов
        all_problem_coords = []
        for elem_id, problem, _ in wrong_quads:
            elem = elements[elem_id]
            for node_id in elem:
                node = nodes[node_id]
                all_problem_coords.append([node.x, node.y])
        
        if all_problem_coords:
            all_problem_coords = np.array(all_problem_coords)
            x_min, x_max = all_problem_coords[:, 0].min(), all_problem_coords[:, 0].max()
            y_min, y_max = all_problem_coords[:, 1].min(), all_problem_coords[:, 1].max()
            
            # Добавляем отступ
            padding = max((x_max - x_min) * 0.1, (y_max - y_min) * 0.1, 0.1)
            x_min -= padding
            x_max += padding
            y_min -= padding
            y_max += padding
            
            # Рисуем только проблемные элементы
            problem_count = 0
            for elem_id, problem, area in wrong_quads:
                elem = elements[elem_id]
                if len(elem) != 4:
                    continue
                
                # Получаем координаты
                coords = []
                for node_id in elem:
                    node = nodes[node_id]
                    coords.append([node.x, node.y])
                
                coords = np.array(coords)
                coords_closed = np.vstack([coords, coords[0]])
                
                # Цвет в зависимости от проблемы
                if problem == "cw":
                    color = 'red'
                    problem_text = "CW"
                elif problem == "non_convex":
                    color = 'orange'
                    problem_text = "Non-convex"
                elif problem == "zero_area":
                    color = 'gray'
                    problem_text = "Zero area"
                else:
                    color = 'yellow'
                    problem_text = problem
                
                # Рисуем элемент
                ax2.fill(coords_closed[:, 0], coords_closed[:, 1], 
                        color=color, alpha=0.7, edgecolor='black', linewidth=1)
                
                # Центр и подпись
                center = np.mean(coords, axis=0)
                ax2.text(center[0], center[1], f"{elem_id}\n{problem_text}\n{area:.1e}", 
                        fontsize=8, ha='center', va='center',
                        bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.9))
                
                # Номера узлов
                for j, (x, y) in enumerate(coords):
                    ax2.text(x, y, f"{elem[j]}", fontsize=7, ha='center', va='center',
                            bbox=dict(boxstyle='circle,pad=0.2', facecolor='white', alpha=0.7))
                
                problem_count += 1
            
            ax2.set_xlim(x_min, x_max)
            ax2.set_ylim(y_min, y_max)
            ax2.set_aspect('equal')
            ax2.grid(True, alpha=0.3)
            ax2.set_title(f"Проблемные элементы: {problem_count} шт", fontsize=12)
            ax2.set_xlabel("X")
            ax2.set_ylabel("Y")
    else:
        ax2.text(0.5, 0.5, "Нет проблемных элементов!", 
                ha='center', va='center', fontsize=14, 
                transform=ax2.transAxes)
        ax2.set_title("Проблемные элементы: нет", fontsize=12)
    
    # Легенда
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='lightgreen', edgecolor='black', label='4-уг: CCW (правильно)'),
        Patch(facecolor='lightcoral', edgecolor='black', label='4-уг: CW (неправильно)'),
        Patch(facecolor='lightgray', edgecolor='black', label='4-уг: Вырожденный'),
        Patch(facecolor='lightblue', edgecolor='black', label='Треугольники'),
        Patch(facecolor='red', edgecolor='black', alpha=0.7, label='Проблема: CW'),
        Patch(facecolor='orange', edgecolor='black', alpha=0.7, label='Проблема: Non-convex'),
        Patch(facecolor='gray', edgecolor='black', alpha=0.7, label='Проблема: Zero area')
    ]
    
    ax1.legend(handles=legend_elements[:4], loc='upper right', fontsize=8)
    if wrong_quads:
        ax2.legend(handles=legend_elements[4:], loc='upper right', fontsize=8)
    
    plt.tight_layout()
    
    # Сохраняем график
    output_file = "mesh_orientation_check.png"
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"  График сохранен как: {output_file}")
    
    plt.show()

def fix_orientation_in_mesh(filename, output_filename=None):
    """
    Исправляет ориентацию элементов в сетке (инвертирует неправильные 4-угольники).
    """
    print("\n" + "="*60)
    print("ИСПРАВЛЕНИЕ ОРИЕНТАЦИИ ЭЛЕМЕНТОВ")
    print("="*60)
    
    # Загружаем сетку
    nodes, elements = load_mesh(filename)
    
    fixed_count = 0
    
    # Проверяем и исправляем каждый 4-угольник
    for i, elem in enumerate(elements):
        if len(elem) == 4:
            orientation = check_quad_orientation_signed(elem, nodes)
            if orientation == -1:  # По часовой стрелке
                # Инвертируем порядок узлов
                # Вариант 1: меняем местами два последних узла
                # Вариант 2: реверсируем весь список (кроме первого)
                elements[i] = [elem[0], elem[3], elem[2], elem[1]]
                fixed_count += 1
                print(f"  Исправлен элемент {i}")
    
    if fixed_count > 0:
        print(f"\nИсправлено элементов: {fixed_count}")
        
        # Сохраняем исправленную сетку
        if output_filename is None:
            output_filename = filename.replace('.txt', '_fixed.txt')
        
        save_mesh(nodes, elements, output_filename)
        print(f"Исправленная сетка сохранена как: {output_filename}")
        
        # Проверяем результат
        print("\nПроверка исправленной сетки:")
        check_mesh_orientation(output_filename)
    else:
        print("Не найдено элементов с неправильной ориентацией.")
    
    print("="*60)

def save_mesh(nodes, elements, filename):
    """
    Сохраняет сетку в исходном формате.
    """
    with open(filename, 'w') as f:
        for i, elem in enumerate(elements):
            f.write(f"Element {i+1}\n")
            for node_id in elem:
                node = nodes[node_id]
                f.write(f"{node.x} {node.y}\n")
            f.write("\n")

# Основная функция для запуска
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Использование: python check_orientation.py <файл_сетки> [--fix]")
        print("Пример: python check_orientation.py final_mesh.txt")
        print("        python check_orientation.py final_mesh.txt --fix")
        sys.exit(1)
    
    mesh_file = sys.argv[1]
    
    # Проверяем существование файла
    import os
    if not os.path.exists(mesh_file):
        print(f"Ошибка: Файл '{mesh_file}' не найден!")
        sys.exit(1)
    
    if len(sys.argv) >= 3 and sys.argv[2] == "--fix":
        # Режим исправления
        output_file = None
        if len(sys.argv) >= 4:
            output_file = sys.argv[3]
        fix_orientation_in_mesh(mesh_file, output_file)
    else:
        # Режим проверки
        result = check_mesh_orientation(mesh_file)
        
        # Дополнительная информация
        print("\nДОПОЛНИТЕЛЬНАЯ ИНФОРМАЦИЯ:")
        print("-" * 40)
        
        # Статистика по размерам элементов
        if result['stats']['quads'] > 0:
            print("Средняя площадь 4-угольников:")
            areas = []
            for i, elem in enumerate(result['elements']):
                if len(elem) == 4:
                    area = calculate_quad_area(elem, result['nodes'])
                    areas.append(abs(area))
            
            if areas:
                print(f"  Минимальная: {min(areas):.6e}")
                print(f"  Максимальная: {max(areas):.6e}")
                print(f"  Средняя: {np.mean(areas):.6e}")
                print(f"  Медиана: {np.median(areas):.6e}")
        
        # Рекомендации
        print("\nРЕКОМЕНДАЦИИ:")
        if result['stats']['cw_quads'] > 0:
            print("1. Исправьте ориентацию 4-угольников командой:")
            print(f"   python {sys.argv[0]} {mesh_file} --fix")
        
        if result['stats']['non_convex_quads'] > 0:
            print("2. Невыпуклые элементы могут вызвать проблемы в МКЭ.")
            print("   Рассмотрите возможность перегенерации сетки.")
        
        if result['stats']['zero_area_quads'] > 0:
            print("3. Вырожденные элементы (нулевая площадь) недопустимы.")
            print("   Удалите или исправьте эти элементы.")