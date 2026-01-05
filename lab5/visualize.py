import numpy as np
import matplotlib.pyplot as plt
import matplotlib.tri as tri
import pandas as pd
import plotly.graph_objects as go
from scipy.interpolate import griddata
import seaborn as sns

# Чтение данных
df = pd.read_csv('./build/output_simple.txt', delim_whitespace=True)
print(f"Data shape: {df.shape}")
print(df.head())
print(df.describe())

# 1. Простая точечная диаграмма
plt.figure(figsize=(12, 10))
scatter = plt.scatter(df['x'], df['y'], c=df['temperature'], 
                      cmap='jet', s=50, alpha=0.8)
plt.colorbar(scatter, label='Temperature')
plt.xlabel('X coordinate')
plt.ylabel('Y coordinate')
plt.title('Temperature Distribution (scatter plot)')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('temperature_scatter.png', dpi=150, bbox_inches='tight')
plt.show()

# 2. Контурный график с интерполяцией
plt.figure(figsize=(12, 10))

# Создаем регулярную сетку для интерполяции
xi = np.linspace(df['x'].min(), df['x'].max(), 200)
yi = np.linspace(df['y'].min(), df['y'].max(), 200)
xi, yi = np.meshgrid(xi, yi)

# Интерполяция
zi = griddata((df['x'], df['y']), df['temperature'], 
              (xi, yi), method='cubic', fill_value=np.nan)

# Отображаем контуры
contour = plt.contourf(xi, yi, zi, levels=100, cmap='jet', alpha=0.9)
plt.colorbar(contour, label='Temperature')

# Отображаем узлы сетки
plt.scatter(df['x'], df['y'], c='k', s=1, alpha=0.5, label='Nodes')

plt.xlabel('X coordinate')
plt.ylabel('Y coordinate')
plt.title('Temperature Distribution (contour plot)')
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig('temperature_contour.png', dpi=150, bbox_inches='tight')
plt.show()

# 3. 3D поверхность
fig = plt.figure(figsize=(14, 10))
ax = fig.add_subplot(111, projection='3d')

# Используем интерполированные данные для гладкой поверхности
surf = ax.plot_surface(xi, yi, zi, cmap='jet', 
                       linewidth=0, antialiased=True, alpha=0.8)

# Добавляем точки узлов
ax.scatter(df['x'], df['y'], df['temperature'], 
           c='k', s=10, alpha=0.5, depthshade=True)

fig.colorbar(surf, ax=ax, shrink=0.5, aspect=5, label='Temperature')
ax.set_xlabel('X coordinate')
ax.set_ylabel('Y coordinate')
ax.set_zlabel('Temperature')
ax.set_title('3D Temperature Distribution')
plt.tight_layout()
plt.savefig('temperature_3d.png', dpi=150, bbox_inches='tight')
plt.show()

# 4. Гистограмма распределения температур
plt.figure(figsize=(12, 8))
plt.subplot(2, 2, 1)
plt.hist(df['temperature'], bins=30, edgecolor='black', alpha=0.7)
plt.xlabel('Temperature')
plt.ylabel('Frequency')
plt.title('Temperature Distribution Histogram')
plt.grid(True, alpha=0.3)

# 5. Боксплот
plt.subplot(2, 2, 2)
sns.boxplot(y=df['temperature'])
plt.ylabel('Temperature')
plt.title('Temperature Box Plot')

# 6. Градиент температуры по X
plt.subplot(2, 2, 3)
plt.scatter(df['x'], df['temperature'], alpha=0.5, s=10)
plt.xlabel('X coordinate')
plt.ylabel('Temperature')
plt.title('Temperature vs X')
plt.grid(True, alpha=0.3)

# 7. Градиент температуры по Y
plt.subplot(2, 2, 4)
plt.scatter(df['y'], df['temperature'], alpha=0.5, s=10)
plt.xlabel('Y coordinate')
plt.ylabel('Temperature')
plt.title('Temperature vs Y')
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('temperature_stats.png', dpi=150, bbox_inches='tight')
plt.show()

# 8. Тепловая карта с Seaborn (если данные структурированы)
try:
    # Пытаемся создать pivot table если данные регулярны
    pivot_table = df.pivot_table(values='temperature', 
                                 index='y', columns='x', 
                                 aggfunc='mean')
    
    plt.figure(figsize=(12, 10))
    sns.heatmap(pivot_table, cmap='jet', cbar_kws={'label': 'Temperature'})
    plt.xlabel('X coordinate')
    plt.ylabel('Y coordinate')
    plt.title('Temperature Heatmap')
    plt.tight_layout()
    plt.savefig('temperature_heatmap.png', dpi=150, bbox_inches='tight')
    plt.show()
except:
    print("Cannot create heatmap - data not regular")

# 9. Использование Plotly для интерактивной визуализации
try:
    import plotly.express as px
    
    fig = px.scatter(df, x='x', y='y', color='temperature',
                     color_continuous_scale='jet',
                     title='Temperature Distribution',
                     labels={'temperature': 'Temperature'},
                     size_max=10)
    fig.update_layout(width=800, height=700)
    fig.write_html("temperature_interactive.html")
    print("Interactive plot saved as temperature_interactive.html")
    
    # 3D поверхность Plotly
    fig = go.Figure(data=[go.Surface(z=zi, x=xi[0], y=yi[:,0], colorscale='jet')])
    fig.update_layout(title='3D Temperature Surface',
                      scene=dict(xaxis_title='X',
                                 yaxis_title='Y',
                                 zaxis_title='Temperature'))
    fig.write_html("temperature_3d_interactive.html")
    print("3D interactive plot saved as temperature_3d_interactive.html")
except ImportError:
    print("Plotly not installed. Install with: pip install plotly")

# 10. Триангуляция (для неструктурированных сеток)
plt.figure(figsize=(12, 10))
triang = tri.Triangulation(df['x'], df['y'])

# Убираем слишком вытянутые треугольники (опционально)
mask = tri.TriAnalyzer(triang).get_flat_tri_mask(ratio=0.1)
triang.set_mask(mask)

plt.tripcolor(triang, df['temperature'], cmap='jet', shading='flat', alpha=0.9)
plt.colorbar(label='Temperature')
plt.triplot(triang, 'ko-', linewidth=0.5, markersize=2, alpha=0.3)
plt.xlabel('X coordinate')
plt.ylabel('Y coordinate')
plt.title('Temperature Distribution (triangulation)')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('temperature_triangulation.png', dpi=150, bbox_inches='tight')
plt.show()

# 11. Вычисление градиентов (опционально)
if len(df) > 1:
    # Простой расчет градиента
    from scipy.spatial import Delaunay
    
    try:
        tri = Delaunay(df[['x', 'y']].values)
        
        # Визуализация триангуляции
        plt.figure(figsize=(12, 10))
        plt.triplot(df['x'], df['y'], tri.simplices, 'k-', alpha=0.3)
        plt.scatter(df['x'], df['y'], c=df['temperature'], 
                    cmap='jet', s=50, alpha=0.8)
        plt.colorbar(label='Temperature')
        plt.xlabel('X coordinate')
        plt.ylabel('Y coordinate')
        plt.title('Mesh Triangulation')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig('mesh_triangulation.png', dpi=150, bbox_inches='tight')
        plt.show()
    except Exception as e:
        print(f"Cannot create Delaunay triangulation: {e}")

# 12. Сохранение статистики
stats = {
    'min_temp': df['temperature'].min(),
    'max_temp': df['temperature'].max(),
    'mean_temp': df['temperature'].mean(),
    'std_temp': df['temperature'].std(),
    'nodes': len(df)
}

print("\n" + "="*50)
print("TEMPERATURE STATISTICS:")
print("="*50)
for key, value in stats.items():
    print(f"{key:15s}: {value:.4f}")
print("="*50)

# Сохраняем статистику в файл
with open('temperature_stats.txt', 'w') as f:
    f.write("Temperature Statistics\n")
    f.write("="*40 + "\n")
    for key, value in stats.items():
        f.write(f"{key:15s}: {value:.4f}\n")

print("\nAll visualizations saved as PNG files.")
print("Check the following files:")
print("  - temperature_scatter.png")
print("  - temperature_contour.png")
print("  - temperature_3d.png")
print("  - temperature_stats.png")
print("  - temperature_triangulation.png")
print("  - temperature_stats.txt")