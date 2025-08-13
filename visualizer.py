import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
from matplotlib import colors
from reportlab.pdfgen import canvas
from reportlab.lib import colors as pdf_colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

# Регистрируем шрифт для кириллицы
FONT_PATH = os.path.join(os.path.dirname(__file__), "Serpantin.ttf")
if os.path.exists(FONT_PATH):
    pdfmetrics.registerFont(TTFont("Serpantin", FONT_PATH))
else:
    print(f"[WARN] Шрифт {FONT_PATH} не найден, используется Helvetica")

# 🎨 Классический стиль (PNG)
def visualize_map(heightmap, biomemap, cities, rivers, roads, save_path=None):
    cmap = colors.ListedColormap([
        '#1f78b4',  # вода
        '#ffe599',  # пляж
        '#b6d7a8',  # равнины
        '#6aa84f',  # лес
        '#dddddd',  # горы
    ])
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.imshow(biomemap, cmap=cmap, origin='upper')

    for river in rivers:
        xs, ys = zip(*river)
        ax.plot(xs, ys, color='blue', linewidth=1)

    for road in roads:
        xs, ys = zip(*road)
        ax.plot(xs, ys, color='saddlebrown', linewidth=1, linestyle='--')

    for x, y, name in cities:
        ax.plot(x, y, 'ro', markersize=4)
        ax.text(x + 2, y, name, fontsize=6, color='black')

    ax.axis('off')
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close(fig)
    return Image.open(save_path)

# 🌊 Акварельный стиль (PNG)
def visualize_map_watercolor(heightmap, biomemap, cities, rivers, roads, save_path=None):
    cmap = colors.ListedColormap([
        '#a4c2f4',  # вода
        '#fff2cc',  # пляж
        '#d9ead3',  # равнины
        '#b6d7a8',  # лес
        '#eeeeee',  # горы
    ])
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.imshow(biomemap, cmap=cmap, origin='upper')

    for river in rivers:
        xs, ys = zip(*river)
        ax.plot(xs, ys, color=(0.4, 0.6, 0.9, 0.6), linewidth=1.5)

    for road in roads:
        xs, ys = zip(*road)
        ax.plot(xs, ys, color=(0.5, 0.3, 0.1, 0.4), linewidth=1, linestyle='--')

    for x, y, name in cities:
        ax.plot(x, y, marker='o', color=(0.8, 0.2, 0.2, 0.8), markersize=4)
        ax.text(x + 2, y, name, fontsize=6, color='black', alpha=0.7)

    ax.axis('off')
    paper_texture = np.random.normal(0.5, 0.05, (heightmap.shape[0], heightmap.shape[1], 3))
    ax.imshow(paper_texture, alpha=0.1, origin='upper')

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close(fig)
    return Image.open(save_path)

# 📄 Экспорт в PDF (классический стиль, с кириллицей)
def export_map_pdf(heightmap, biomemap, cities, rivers, roads, filename):
    height, width = heightmap.shape
    c = canvas.Canvas(filename, pagesize=(width, height))

    biome_colors = {
        0: pdf_colors.HexColor("#1f78b4"),  # вода
        1: pdf_colors.HexColor("#ffe599"),  # пляж
        2: pdf_colors.HexColor("#b6d7a8"),  # равнины
        3: pdf_colors.HexColor("#6aa84f"),  # лес
        4: pdf_colors.HexColor("#dddddd"),  # горы
    }

    for y in range(height):
        for x in range(width):
            biome = int(biomemap[y][x])
            c.setFillColor(biome_colors[biome])
            c.rect(x, height - y, 1, 1, stroke=0, fill=1)

    c.setStrokeColor(pdf_colors.blue)
    c.setLineWidth(0.5)
    for river in rivers:
        if len(river) > 1:
            path = c.beginPath()
            path.moveTo(river[0][0], height - river[0][1])
            for px, py in river[1:]:
                path.lineTo(px, height - py)
            c.drawPath(path)

    c.setStrokeColor(pdf_colors.HexColor("#8B4513"))
    c.setLineWidth(0.5)
    for road in roads:
        if len(road) > 1:
            path = c.beginPath()
            path.moveTo(road[0][0], height - road[0][1])
            for px, py in road[1:]:
                path.lineTo(px, height - py)
            c.drawPath(path)

    c.setFillColor(pdf_colors.red)
    font_name = "Serpantin" if "Serpantin" in pdfmetrics.getRegisteredFontNames() else "Helvetica"
    for x, y, name in cities:
        c.circle(x, height - y, 2, stroke=0, fill=1)
        c.setFillColor(pdf_colors.black)
        c.setFont(font_name, 6)
        c.drawString(x + 3, height - y, name)
        c.setFillColor(pdf_colors.red)

    c.save()
    print(f"[PDF] Карта сохранена в {filename}")
