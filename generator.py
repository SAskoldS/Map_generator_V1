import numpy as np
import random
from noise import pnoise2
import heapq


def generate_heightmap(width=1000, height=1000, scale=100.0, octaves=6, persistence=0.5, lacunarity=2.0, seed=None):
    if seed is None:
        seed = random.randint(0, 100000)
    heightmap = np.zeros((height, width))
    for y in range(height):
        for x in range(width):
            heightmap[y][x] = pnoise2(x / scale, y / scale,
                                      octaves=octaves,
                                      persistence=persistence,
                                      lacunarity=lacunarity,
                                      repeatx=width,
                                      repeaty=height,
                                      base=seed)
    heightmap = (heightmap - heightmap.min()) / (heightmap.max() - heightmap.min())
    return heightmap

def generate_biomemap(heightmap):
    biomemap = np.zeros_like(heightmap, dtype=int)
    biomemap[heightmap < 0.3] = 0
    biomemap[(heightmap >= 0.3) & (heightmap < 0.45)] = 1
    biomemap[(heightmap >= 0.45) & (heightmap < 0.6)] = 2
    biomemap[(heightmap >= 0.6) & (heightmap < 0.8)] = 3
    biomemap[heightmap >= 0.8] = 4
    return biomemap

def generate_cities(heightmap, count=10):
    names = ["Альдара", "Мирград", "Торнвейл", "Варрон", "Элдхолл",
             "Сиртон", "Гронвуд", "Ларкспур", "Фалмир", "Драккенхольд",
             "Ривенхолм", "Орнвейл", "Вальмир", "Тернрок", "Кардмир"]
    cities = []
    while len(cities) < count:
        x = random.randint(0, heightmap.shape[1] - 1)
        y = random.randint(0, heightmap.shape[0] - 1)
        if heightmap[y][x] > 0.35:
            name = random.choice(names)
            cities.append((x, y, name))
    return cities

def generate_rivers(heightmap, count=5):
    height, width = heightmap.shape
    rivers = []
    for _ in range(count):
        x = random.randint(0, width - 1)
        y = random.randint(0, height - 1)
        if heightmap[y][x] < 0.6:
            continue
        river = []
        for _ in range(500):
            river.append((x, y))
            neighbors = [(nx, ny) for nx in range(max(0, x - 1), min(width, x + 2))
                         for ny in range(max(0, y - 1), min(height, y + 2))
                         if (nx, ny) != (x, y)]
            nx, ny = min(neighbors, key=lambda p: heightmap[p[1]][p[0]])
            if heightmap[ny][nx] >= heightmap[y][x]:
                break
            x, y = nx, ny
            if heightmap[y][x] < 0.3:
                break
        if len(river) > 5:
            rivers.append(river)
    return rivers

# === A* для дорог ===
def astar_path(heightmap, start, goal):
    h, w = heightmap.shape
    def heuristic(a, b):
        return abs(a[0]-b[0]) + abs(a[1]-b[1])

    def neighbors(node):
        x, y = node
        for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
            nx, ny = x+dx, y+dy
            if 0 <= nx < w and 0 <= ny < h:
                yield (nx, ny)

    def cost(a, b):
        ha = heightmap[a[1]][a[0]]
        hb = heightmap[b[1]][b[0]]
        if hb < 0.3:  # вода — почти непроходимо
            return 1000
        return 1 + abs(hb - ha) * 10

    open_set = []
    heapq.heappush(open_set, (0, start))
    came_from = {}
    g_score = {start: 0}
    f_score = {start: heuristic(start, goal)}

    while open_set:
        _, current = heapq.heappop(open_set)
        if current == goal:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(start)
            path.reverse()
            return path
        for nb in neighbors(current):
            tentative_g = g_score[current] + cost(current, nb)
            if nb not in g_score or tentative_g < g_score[nb]:
                came_from[nb] = current
                g_score[nb] = tentative_g
                f_score[nb] = tentative_g + heuristic(nb, goal)
                heapq.heappush(open_set, (f_score[nb], nb))
    return []

def generate_roads(cities, heightmap):
    roads = []
    for i in range(len(cities)):
        for j in range(i+1, len(cities)):
            if random.random() < 0.3:
                sx, sy, _ = cities[i]
                gx, gy, _ = cities[j]
                path = astar_path(heightmap, (sx, sy), (gx, gy))
                if path:
                    roads.append(path)
    return roads
