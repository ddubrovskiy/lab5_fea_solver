import numpy as np
import matplotlib.pyplot as plt
from collections import defaultdict
import sys
import os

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
      [x4 y4]  # для 4-угольников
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

def visualize_mesh_with_node_numbers(nodes, elements, filename="mesh_visualization.png"):
    """
    Визуализирует сетку с номерами узлов.
    """
    print("\nСоздание визуализации сетки...")
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
    
    # 1. Общий вид сетки
    print("  Рисую общий вид сетки...")
    
    # Собираем все координаты для определения границ
    all_x = [node.x for node in nodes]
    all_y = [node.y for node in nodes]
    
    # Определяем цвета для разных типов элементов
    colors = {
        3: 'lightblue',     # треугольники
        4: 'lightgreen',    # 4-угольники
        6: 'lightcoral',    # 6-угольники (если есть)
        8: 'lightyellow'    # 8-угольники (если есть)
    }
    
    # Рисуем все элементы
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
        
        # Цвет в зависимости от типа элемента
        color = colors.get(len(elem), 'lightgray')
        
        # Рисуем элемент
        ax1.fill(coords_closed[:, 0], coords_closed[:, 1], 
                color=color, alpha=0.4, edgecolor='black', linewidth=0.5)
        
        # Подписываем элемент (каждый 5-й или если мало элементов)
        if len(elements) < 50 or i % 5 == 0:
            center = np.mean(coords, axis=0)
            ax1.text(center[0], center[1], str(i), 
                    fontsize=7, ha='center', va='center',
                    bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.8))
    
    # Рисуем узлы с номерами
    print("  Рисую узлы с номерами...")
    
    # Определяем оптимальный размер шрифта в зависимости от количества узлов
    font_size = max(6, min(10, 500 / len(nodes))) if len(nodes) > 0 else 8
    
    for i, node in enumerate(nodes):
        # Рисуем точку узла
        ax1.scatter(node.x, node.y, c='red', s=30, alpha=0.8, zorder=5)
        
        # Подписываем узел
        # Если узлов много, подписываем каждый 10-й
        if len(nodes) < 100 or i % 10 == 0:
            ax1.text(node.x, node.y, str(i), 
                    fontsize=font_size, ha='center', va='center',
                    bbox=dict(boxstyle='circle,pad=0.2', facecolor='yellow', alpha=0.8))
    
    # Настраиваем график
    ax1.set_aspect('equal')
    ax1.grid(True, alpha=0.3)
    ax1.set_title(f"Сетка: {len(elements)} элементов, {len(nodes)} узлов", fontsize=12, fontweight='bold')
    ax1.set_xlabel("X координата")
    ax1.set_ylabel("Y координата")
    
    # Добавляем легенду
    from matplotlib.patches import Patch
    legend_elements = []
    for n_nodes, count in sorted({len(elem) for elem in elements}.items()):
        color = colors.get(n_nodes, 'lightgray')
        legend_elements.append(
            Patch(facecolor=color, edgecolor='black', 
                  label=f'{n_nodes}-угольники: {count}')
        )
    legend_elements.append(
        Patch(facecolor='red', edgecolor='red', label='Узлы')
    )
    
    ax1.legend(handles=legend_elements, loc='upper right', fontsize=8)
    
    # 2. Подробный вид с увеличенными номерами узлов
    print("  Рисую подробный вид...")
    
    # Выбираем область для детального просмотра
    # Берем центральные 50% области
    x_range = max(all_x) - min(all_x)
    y_range = max(all_y) - min(all_y)
    
    center_x = (min(all_x) + max(all_x)) / 2
    center_y = (min(all_y) + max(all_y)) / 2
    
    detail_width = x_range * 0.5
    detail_height = y_range * 0.5
    
    ax2.set_xlim(center_x - detail_width/2, center_x + detail_width/2)
    ax2.set_ylim(center_y - detail_height/2, center_y + detail_height/2)
    
    # Рисуем элементы в детальной области
    for i, elem in enumerate(elements):
        if len(elem) == 0:
            continue
        
        # Получаем координаты узлов
        coords = []
        for node_id in elem:
            node = nodes[node_id]
            coords.append([node.x, node.y])
        
        coords = np.array(coords)
        
        # Проверяем, попадает ли элемент в область просмотра
        elem_x = [node.x for node_id in elem for node in [nodes[node_id]]]
        elem_y = [node.y for node_id in elem for node in [nodes[node_id]]]
        
        if (min(elem_x) < center_x + detail_width/2 and 
            max(elem_x) > center_x - detail_width/2 and
            min(elem_y) < center_y + detail_height/2 and 
            max(elem_y) > center_y - detail_height/2):
            
            # Закрываем полигон
            coords_closed = np.vstack([coords, coords[0]])
            
            # Цвет в зависимости от типа элемента
            color = colors.get(len(elem), 'lightgray')
            
            # Рисуем элемент
            ax2.fill(coords_closed[:, 0], coords_closed[:, 1], 
                    color=color, alpha=0.4, edgecolor='black', linewidth=0.5)
            
            # Подписываем элемент
            center = np.mean(coords, axis=0)
            ax2.text(center[0], center[1], f"Elem {i}", 
                    fontsize=8, ha='center', va='center',
                    bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.9))
            
            # Рисуем и подписываем узлы этого элемента
            for j, node_id in enumerate(elem):
                node = nodes[node_id]
                ax2.scatter(node.x, node.y, c='red', s=40, alpha=1.0, zorder=5)
                ax2.text(node.x, node.y, f"Node {node_id}", 
                        fontsize=9, ha='center', va='center',
                        bbox=dict(boxstyle='circle,pad=0.3', facecolor='yellow', alpha=0.9))
    
    # Настраиваем детальный график
    ax2.set_aspect('equal')
    ax2.grid(True, alpha=0.3, linestyle='--')
    ax2.set_title("Детальный вид (центральная область)", fontsize=12, fontweight='bold')
    ax2.set_xlabel("X координата")
    ax2.set_ylabel("Y координата")
    
    # Добавляем прямоугольник, показывающий область детального просмотра на основном графике
    from matplotlib.patches import Rectangle
    rect = Rectangle((center_x - detail_width/2, center_y - detail_height/2),
                     detail_width, detail_height,
                     linewidth=2, edgecolor='red', facecolor='none', linestyle='--')
    ax1.add_patch(rect)
    ax1.text(center_x, center_y - detail_height/2 - 0.05*detail_height,
             "Область детального просмотра", 
             fontsize=8, ha='center', va='top', color='red')
    
    plt.tight_layout()
    
    # Сохраняем график
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    print(f"  График сохранен как: {filename}")
    
    plt.show()
    
    return fig

def export_node_coordinates(nodes, filename="node_coordinates.txt"):
    """
    Экспортирует координаты узлов в текстовый файл.
    """
    print(f"\nЭкспорт координат узлов в файл: {filename}")
    
    with open(filename, 'w') as f:
        f.write("NodeID\tX\tY\n")
        f.write("-" * 30 + "\n")
        for i, node in enumerate(nodes):
            f.write(f"{i}\t{node.x:.6f}\t{node.y:.6f}\n")
    
    print(f"  Экспортировано {len(nodes)} узлов")

def export_element_info(elements, nodes, filename="element_info.txt"):
    """
    Экспортирует информацию об элементах.
    """
    print(f"\nЭкспорт информации об элементах в файл: {filename}")
    
    with open(filename, 'w') as f:
        f.write("ElemID\tType\tNodes\tCenter_X\tCenter_Y\n")
        f.write("-" * 50 + "\n")
        
        for i, elem in enumerate(elements):
            if len(elem) == 0:
                continue
            
            # Получаем координаты узлов
            coords = []
            for node_id in elem:
                node = nodes[node_id]
                coords.append([node.x, node.y])
            
            coords = np.array(coords)
            center = np.mean(coords, axis=0)
            
            # Записываем информацию
            nodes_str = ' '.join(map(str, elem))
            f.write(f"{i}\t{len(elem)}-gon\t{nodes_str}\t{center[0]:.6f}\t{center[1]:.6f}\n")
    
    print(f"  Экспортировано {len(elements)} элементов")

def create_interactive_visualization(nodes, elements):
    """
    Создает интерактивную визуализацию (если установлен plotly).
    """
    try:
        import plotly.graph_objects as go
        import plotly.express as px
        
        print("\nСоздание интерактивной визуализации...")
        
        # Подготовка данных для Plotly
        node_x = [node.x for node in nodes]
        node_y = [node.y for node in nodes]
        node_ids = list(range(len(nodes)))
        
        # Создаем trace для узлов
        node_trace = go.Scatter(
            x=node_x,
            y=node_y,
            mode='markers+text',
            text=[f"Node {i}" for i in node_ids],
            textposition="top center",
            marker=dict(
                size=10,
                color='red',
                symbol='circle'
            ),
            name='Узлы',
            hoverinfo='text',
            textfont=dict(size=10)
        )
        
        # Создаем trace для элементов
        shapes = []
        for i, elem in enumerate(elements):
            if len(elem) < 3:
                continue
            
            # Получаем координаты узлов
            elem_x = [nodes[node_id].x for node_id in elem]
            elem_y = [nodes[node_id].y for node_id in elem]
            
            # Замыкаем полигон
            elem_x.append(elem_x[0])
            elem_y.append(elem_y[0])
            
            shapes.append(
                dict(
                    type="path",
                    path=f"M {elem_x[0]} {elem_y[0]} " + 
                         " ".join([f"L {x} {y}" for x, y in zip(elem_x[1:], elem_y[1:])]) + 
                         f" L {elem_x[0]} {elem_y[0]}",
                    fillcolor="lightblue",
                    line=dict(color="black"),
                    opacity=0.3,
                    name=f"Element {i}"
                )
            )
        
        # Создаем фигуру
        fig = go.Figure(data=[node_trace])
        
        # Добавляем элементы как layout shapes
        fig.update_layout(shapes=shapes)
        
        # Настраиваем layout
        fig.update_layout(
            title=f"Интерактивная визуализация сетки ({len(elements)} элементов, {len(nodes)} узлов)",
            xaxis_title="X координата",
            yaxis_title="Y координата",
            showlegend=True,
            hovermode='closest',
            width=800,
            height=600,
            plot_bgcolor='white'
        )
        
        # Сохраняем как HTML
        output_file = "interactive_mesh.html"
        fig.write_html(output_file)
        print(f"  Интерактивная визуализация сохранена как: {output_file}")
        print(f"  Откройте файл в браузере для просмотра")
        
    except ImportError:
        print("  Plotly не установлен. Для интерактивной визуализации установите:")
        print("  pip install plotly")

def print_mesh_summary(nodes, elements):
    """
    Выводит подробную информацию о сетке.
    """
    print("\n" + "="*60)
    print("ПОДРОБНАЯ ИНФОРМАЦИЯ О СЕТКЕ")
    print("="*60)
    
    # Статистика по типам элементов
    elem_types = defaultdict(list)
    for i, elem in enumerate(elements):
        elem_types[len(elem)].append(i)
    
    print(f"Всего узлов: {len(nodes)}")
    print(f"Всего элементов: {len(elements)}")
    
    print("\nРаспределение элементов по типам:")
    for n_nodes, elem_list in sorted(elem_types.items()):
        print(f"  {n_nodes}-угольников: {len(elem_list)} ({len(elem_list)/len(elements)*100:.1f}%)")
        if len(elem_list) <= 10:
            print(f"    Элементы: {elem_list}")
    
    # Информация о границах сетки
    x_coords = [node.x for node in nodes]
    y_coords = [node.y for node in nodes]
    
    print(f"\nГраницы сетки:")
    print(f"  X: от {min(x_coords):.4f} до {max(x_coords):.4f}, диапазон: {max(x_coords)-min(x_coords):.4f}")
    print(f"  Y: от {min(y_coords):.4f} до {max(y_coords):.4f}, диапазон: {max(y_coords)-min(y_coords):.4f}")
    
    # Проверка уникальности узлов
    unique_nodes = set((node.x, node.y) for node in nodes)
    if len(unique_nodes) == len(nodes):
        print(f"\n✓ Все узлы уникальны")
    else:
        print(f"\n⚠️  Есть повторяющиеся узлы! Уникальных: {len(unique_nodes)} из {len(nodes)}")
    
    # Среднее количество узлов на элемент
    avg_nodes_per_elem = sum(len(elem) for elem in elements) / len(elements)
    print(f"\nСреднее количество узлов на элемент: {avg_nodes_per_elem:.2f}")
    
    # Примеры узлов (первые 5)
    print(f"\nПримеры узлов (первые 5):")
    for i in range(min(5, len(nodes))):
        node = nodes[i]
        print(f"  Узел {i}: ({node.x:.6f}, {node.y:.6f})")
    
    # Примеры элементов (первые 3)
    print(f"\nПримеры элементов (первые 3):")
    for i in range(min(3, len(elements))):
        elem = elements[i]
        print(f"  Элемент {i} ({len(elem)}-угольник): узлы {elem}")
        coords = [(nodes[node_id].x, nodes[node_id].y) for node_id in elem]
        print(f"    Координаты: {coords}")

def main():
    """
    Основная функция.
    """
    if len(sys.argv) < 2:
        print("Использование: python visualize_mesh.py <файл_сетки> [опции]")
        print("\nОпции:")
        print("  --export      : Экспортировать координаты узлов и информацию об элементах")
        print("  --interactive : Создать интерактивную визуализацию (требует plotly)")
        print("  --summary     : Вывести подробную информацию о сетке")
        print("\nПримеры:")
        print("  python visualize_mesh.py final_mesh.txt")
        print("  python visualize_mesh.py final_mesh.txt --export --summary")
        print("  python visualize_mesh.py ../quad/final_mesh.txt --interactive")
        return
    
    mesh_file = sys.argv[1]
    
    # Проверяем существование файла
    if not os.path.exists(mesh_file):
        print(f"Ошибка: Файл '{mesh_file}' не найден!")
        return
    
    # Загружаем сетку
    nodes, elements = load_mesh(mesh_file)
    
    # Проверяем опции
    do_export = '--export' in sys.argv
    do_interactive = '--interactive' in sys.argv
    do_summary = '--summary' in sys.argv
    
    # Создаем базовую визуализацию
    base_name = os.path.splitext(os.path.basename(mesh_file))[0]
    output_image = f"{base_name}_visualization.png"
    
    fig = visualize_mesh_with_node_numbers(nodes, elements, output_image)
    
    # Дополнительные опции
    if do_export:
        export_node_coordinates(nodes, f"{base_name}_nodes.txt")
        export_element_info(elements, nodes, f"{base_name}_elements.txt")
    
    if do_interactive:
        create_interactive_visualization(nodes, elements)
    
    if do_summary:
        print_mesh_summary(nodes, elements)
    
    print("\n" + "="*60)
    print("ВИЗУАЛИЗАЦИЯ ЗАВЕРШЕНА")
    print("="*60)
    print(f"Основной график: {output_image}")
    
    if do_export:
        print(f"Экспортированные файлы:")
        print(f"  {base_name}_nodes.txt    - координаты всех узлов")
        print(f"  {base_name}_elements.txt - информация об элементах")
    
    print("\nСовет: Используйте интерактивные инструменты для детального просмотра:")
    print("  - Увеличьте центральную область для детального просмотра")
    print("  - На основном графике показана область детального просмотра (красный прямоугольник)")

if __name__ == "__main__":
    main()