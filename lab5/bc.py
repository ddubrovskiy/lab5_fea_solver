import json
import math
import matplotlib.pyplot as plt
from collections import defaultdict
import numpy as np

EPS = 0.1  # Общий допуск
ANGLE_EPS = 1e-3  # Допуск для углов (в радианах)

# ---------- geometry utils ----------

def dist_point_to_segment(p, a, b):
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    L2 = dx*dx + dy*dy
    if L2 == 0:
        return math.hypot(p[0]-a[0], p[1]-a[1]), 0.0

    t = ((p[0]-a[0])*dx + (p[1]-a[1])*dy) / L2
    t = max(0.0, min(1.0, t))
    px = a[0] + t*dx
    py = a[1] + t*dy
    return math.hypot(p[0]-px, p[1]-py), t

def are_segments_collinear(n1, n2, a, b, eps=ANGLE_EPS):
    """
    Проверяет коллинеарность двух отрезков.
    Возвращает True если отрезки коллинеарны (параллельны).
    """
    # Векторы отрезков
    v1x = n2[0] - n1[0]
    v1y = n2[1] - n1[1]
    v2x = b[0] - a[0]
    v2y = b[1] - a[1]
    
    # Длины векторов
    len1 = math.hypot(v1x, v1y)
    len2 = math.hypot(v2x, v2y)
    
    # Если один из отрезков нулевой
    if len1 < 1e-12 or len2 < 1e-12:
        return (len1 < 1e-12 and len2 < 1e-12)
    
    # Нормализуем векторы
    v1x /= len1; v1y /= len1
    v2x /= len2; v2y /= len2
    
    # Векторное произведение (для 2D: v1 × v2 = v1x*v2y - v1y*v2x)
    cross_product = v1x * v2y - v1y * v2x
    
    # Отрезки коллинеарны если векторное произведение близко к 0
    return abs(cross_product) < eps

def edges_are_coincident(n1, n2, a, b, eps=EPS):
    """
    Проверяет, что отрезки не только коллинеарны, но и фактически совпадают
    (один лежит на другом или перекрывается с ним).
    """
    # Сначала проверяем коллинеарность
    if not are_segments_collinear(n1, n2, a, b):
        return False
    
    # Проверяем расстояния от концов одного отрезка до линии другого
    # Нормаль к вектору n1->n2
    dx = n2[0] - n1[0]
    dy = n2[1] - n1[1]
    length = math.hypot(dx, dy)
    
    if length < 1e-12:
        return False
    
    # Единичная нормаль
    nx = -dy / length
    ny = dx / length
    
    # Расстояния от точек BC до линии элемента
    dist_a = abs(nx * (a[0] - n1[0]) + ny * (a[1] - n1[1]))
    dist_b = abs(nx * (b[0] - n1[0]) + ny * (b[1] - n1[1]))
    
    # Если обе точки BC далеко от линии элемента
    if dist_a > eps or dist_b > eps:
        return False
    
    # Теперь проекции на ось вдоль отрезка
    # Единичный вектор вдоль элемента
    ux = dx / length
    uy = dy / length
    
    # Проекции точек BC на ось элемента
    proj_a = ux * (a[0] - n1[0]) + uy * (a[1] - n1[1])
    proj_b = ux * (b[0] - n1[0]) + uy * (b[1] - n1[1])
    
    # Сортируем проекции
    proj_min = min(proj_a, proj_b)
    proj_max = max(proj_a, proj_b)
    
    # Проекции концов элемента
    proj_n1 = 0.0
    proj_n2 = length
    
    # Проверяем перекрытие проекций
    # Отрезки перекрываются если:
    # proj_min <= proj_n2 + eps И proj_max >= proj_n1 - eps
    overlap = (proj_min <= proj_n2 + eps) and (proj_max >= proj_n1 - eps)
    
    return overlap

def edge_on_boundary(n1, n2, seg):
    """
    Основная функция проверки: ребро элемента соответствует сегменту ГУ.
    Теперь использует двойную проверку:
    1. Старая проверка по расстоянию до середины
    2. Новая проверка коллинеарности и совпадения
    """
    # 1. Старая проверка (для обратной совместимости)
    mid = ((n1[0]+n2[0])/2, (n1[1]+n2[1])/2)
    d, t = dist_point_to_segment(mid, seg[0], seg[1])
    old_check = (d < EPS and 0.0 <= t <= 1.0)
    
    # 2. Новая проверка коллинеарности
    collinear_check = edges_are_coincident(n1, n2, seg[0], seg[1])
    
    # Для надежности используем ИЛИ
    # Но лучше использовать И для более строгой проверки
    return old_check and collinear_check

# ---------- load mesh ----------

def load_mesh(filename):
    nodes = []
    elements = []
    node_map = {}

    def get_node(x, y):
        key = (x, y)
        if key not in node_map:
            node_map[key] = len(nodes)
            nodes.append(key)
        return node_map[key]

    with open(filename) as f:
        local = []
        for line in f:
            line = line.strip()
            if not line:
                continue
            if "Element" in line:
                if local:
                    elements.append(local)
                    local = []
                continue
            x, y = map(float, line.split())
            local.append(get_node(x, y))
        if local:
            elements.append(local)

    return nodes, elements

# ---------- main ----------

print("Loading mesh...")
nodes, elements = load_mesh("final_mesh.txt")
print(f"Mesh loaded: {len(nodes)} nodes, {len(elements)} elements")

print("Loading boundary conditions...")
with open("geo") as f:
    cfg = json.load(f)

# collect BC segments
bc_segments = []

# Статистика для отладки
bc_stats = {
    "convection": 0,
    "heat": 0,
    "insulation": 0
}

for bc in cfg["boundary_conditions"]["convection"]:
    for s in bc["sides"]:
        bc_segments.append((
            (s[0][0], s[0][1]),
            (s[1][0], s[1][1]),
            f"conv α={bc['alpha']}, T∞={bc['T_inf']}",
            "red"
        ))
        bc_stats["convection"] += 1

for bc in cfg["boundary_conditions"]["heat"]:
    for s in bc["sides"]:
        bc_segments.append((
            (s[0][0], s[0][1]),
            (s[1][0], s[1][1]),
            "heat flux",
            "blue"
        ))
        bc_stats["heat"] += 1

for bc in cfg["boundary_conditions"]["insulation"]:
    for s in bc["sides"]:
        bc_segments.append((
            (s[0][0], s[0][1]),
            (s[1][0], s[1][1]),
            "insulated",
            "green"
        ))
        bc_stats["insulation"] += 1

print(f"Boundary conditions: {bc_stats}")

# ---------- extract unique edges ----------

print("Extracting edges...")
edges = defaultdict(int)

for el in elements:
    n = len(el)
    for i in range(n):
        a = el[i]
        b = el[(i+1) % n]
        edge = tuple(sorted((a, b)))
        edges[edge] += 1

# boundary edges = appear once
boundary_edges = [e for e, cnt in edges.items() if cnt == 1]
print(f"Total edges: {len(edges)}, Boundary edges: {len(boundary_edges)}")

# ---------- проверка всех граничных ребер ----------
print("\nChecking all boundary edges...")
unassigned_edges = []
assigned_count = 0

for e in boundary_edges:
    n1 = nodes[e[0]]
    n2 = nodes[e[1]]
    
    assigned = False
    for seg_idx, seg in enumerate(bc_segments):
        if edge_on_boundary(n1, n2, seg):
            assigned = True
            assigned_count += 1
            break
    
    if not assigned:
        unassigned_edges.append(e)

print(f"Assigned edges: {assigned_count}")
print(f"Unassigned edges: {len(unassigned_edges)}")

if len(unassigned_edges) > 0:
    print("\nFirst 10 unassigned edges:")
    for i, e in enumerate(unassigned_edges[:10]):
        n1 = nodes[e[0]]
        n2 = nodes[e[1]]
        print(f"  Edge {i}: ({n1[0]:.6f}, {n1[1]:.6f}) - ({n2[0]:.6f}, {n2[1]:.6f})")
    
    # Анализ почему не назначились
    print("\nAnalyzing why edges are not assigned...")
    for e in unassigned_edges[:5]:
        n1 = nodes[e[0]]
        n2 = nodes[e[1]]
        print(f"\nEdge: ({n1[0]:.6f}, {n1[1]:.6f}) - ({n2[0]:.6f}, {n2[1]:.6f})")
        
        for seg_idx, seg in enumerate(bc_segments):
            # Проверяем отдельно каждое условие
            mid = ((n1[0]+n2[0])/2, (n1[1]+n2[1])/2)
            d, t = dist_point_to_segment(mid, seg[0], seg[1])
            
            collinear = are_segments_collinear(n1, n2, seg[0], seg[1])
            coincident = edges_are_coincident(n1, n2, seg[0], seg[1])
            
            print(f"  BC {seg_idx}: dist={d:.6f}, t={t:.3f}, collinear={collinear}, coincident={coincident}")

# ---------- plot ----------

plt.figure(figsize=(12, 10))

# draw mesh (сетка)
for el in elements:
    xs = [nodes[i][0] for i in el] + [nodes[el[0]][0]]
    ys = [nodes[i][1] for i in el] + [nodes[el[0]][1]]
    plt.plot(xs, ys, color="lightgray", linewidth=0.5, alpha=0.7)

# draw boundary edges + BC
assigned_by_type = defaultdict(int)
unassigned_list = []

for e in boundary_edges:
    n1 = nodes[e[0]]
    n2 = nodes[e[1]]
    mx = (n1[0]+n2[0])/2
    my = (n1[1]+n2[1])/2
    edge_length = math.hypot(n2[0]-n1[0], n2[1]-n1[1])

    assigned = False
    for seg in bc_segments:
        if edge_on_boundary(n1, n2, seg):
            # Рисуем ГУ
            plt.plot([n1[0], n2[0]], [n1[1], n2[1]], 
                    color=seg[3], linewidth=3, alpha=0.8)
            
            # Подпись (только для достаточно длинных ребер)
            if edge_length > 0.05:  # Порог для подписи
                plt.text(mx, my, seg[2][:10], fontsize=6, color=seg[3],
                        ha='center', va='center', 
                        bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.7))
            
            assigned_by_type[seg[3]] += 1
            assigned = True
            break

    if not assigned:
        # Не назначенные граничные ребра
        plt.plot([n1[0], n2[0]], [n1[1], n2[1]], 
                color="black", linewidth=2, alpha=0.5, linestyle='--')
        unassigned_list.append((mx, my, edge_length))

# Отмечаем не назначенные ребра
for mx, my, length in unassigned_list:
    if length > 0.03:  # Порог для подписи
        plt.text(mx, my, "NO BC", fontsize=6, color="black",
                ha='center', va='center', fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.2', facecolor='yellow', alpha=0.7))

# Легенда
legend_elements = [
    plt.Line2D([0], [0], color='red', lw=3, label='Convection'),
    plt.Line2D([0], [0], color='blue', lw=3, label='Heat Flux'),
    plt.Line2D([0], [0], color='green', lw=3, label='Insulation'),
    plt.Line2D([0], [0], color='black', lw=2, linestyle='--', label='No BC (boundary)'),
    plt.Line2D([0], [0], color='lightgray', lw=0.5, label='Mesh elements')
]
plt.legend(handles=legend_elements, loc='upper right')

plt.axis("equal")
plt.title(f"Boundary Condition Assignment\nTotal BC segments: {len(bc_segments)}, Assigned edges: {assigned_count}/{len(boundary_edges)}")
plt.xlabel("X coordinate")
plt.ylabel("Y coordinate")
plt.grid(True, alpha=0.3)

# Дополнительная статистика на графике
stats_text = f"""Statistics:
- Total nodes: {len(nodes)}
- Total elements: {len(elements)}
- Boundary edges: {len(boundary_edges)}
- Assigned: {assigned_count}
- Unassigned: {len(unassigned_edges)}
- Conv: {assigned_by_type.get('red', 0)}, Heat: {assigned_by_type.get('blue', 0)}, Insul: {assigned_by_type.get('green', 0)}"""

plt.figtext(0.02, 0.02, stats_text, fontsize=8, 
            bbox=dict(boxstyle='round,pad=0.5', facecolor='white', alpha=0.8))

plt.tight_layout()
plt.savefig("boundary_assignment_check.png", dpi=150, bbox_inches='tight')
plt.show()

# ---------- дополнительный анализ сетки ----------
print("\n" + "="*50)
print("MESH ANALYSIS")
print("="*50)

# Проверка ориентации ребер
horizontal = 0
vertical = 0
diagonal = 0

for e in boundary_edges:
    n1 = nodes[e[0]]
    n2 = nodes[e[1]]
    dx = abs(n2[0] - n1[0])
    dy = abs(n2[1] - n1[1])
    
    if dx < 1e-6 and dy > 1e-6:
        vertical += 1
    elif dy < 1e-6 and dx > 1e-6:
        horizontal += 1
    else:
        diagonal += 1

print(f"Boundary edge orientations:")
print(f"  Horizontal: {horizontal}")
print(f"  Vertical:   {vertical}")
print(f"  Diagonal:   {diagonal}")

# Рекомендации по EPS
print(f"\nRecommendations:")
print(f"  Current EPS: {EPS}")
print(f"  Suggested EPS based on mesh size: {1e-3} to {1e-4}")
print(f"  For quad-tree meshes, consider using edge-length based EPS")

if len(unassigned_edges) > len(boundary_edges) * 0.1:  # Если более 10% не назначено
    print(f"\n⚠️  WARNING: More than 10% of boundary edges are unassigned!")
    print(f"   Consider adjusting EPS or checking BC definitions.")