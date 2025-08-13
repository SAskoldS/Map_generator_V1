Map Generator — prototype of a medieval 2D map generator

Requirements
Python 3.8+

Install dependencies: pip install -r requirements.txt

Files
main.py — UI (tkinter) for map generation and saving
generator.py — generation logic: terrain (Perlin), biomes, rivers, roads, cities, JSON export
visualizer.py — map rendering (matplotlib + hillshade), generates preview for UI
Run
python main.py

Recommendations
For fast generation, use sizes between 150 and 300.
Increasing the size (e.g., 600+) will significantly increase generation time and memory usage.
