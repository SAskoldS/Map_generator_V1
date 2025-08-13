import tkinter as tk
from tkinter import ttk, messagebox
import threading
import traceback
from PIL import ImageTk
from generator import generate_heightmap, generate_biomemap, generate_cities, generate_rivers, generate_roads
from visualizer import visualize_map, visualize_map_watercolor, export_map_pdf

class MapApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Генератор карты")
        self.width_var = tk.IntVar(value=500)
        self.height_var = tk.IntVar(value=500)
        self.seed_var = tk.IntVar(value=42)
        self.cities_var = tk.IntVar(value=10)
        self.rivers_var = tk.IntVar(value=5)
        self.style_var = tk.StringVar(value="Классический")

        self.map_data = None  # Сохраняем данные для экспорта

        frm_params = ttk.Frame(root)
        frm_params.pack(pady=5)

        ttk.Label(frm_params, text="Ширина:").grid(row=0, column=0)
        ttk.Entry(frm_params, textvariable=self.width_var, width=6).grid(row=0, column=1, padx=5)
        ttk.Label(frm_params, text="Высота:").grid(row=0, column=2)
        ttk.Entry(frm_params, textvariable=self.height_var, width=6).grid(row=0, column=3, padx=5)
        ttk.Label(frm_params, text="Seed:").grid(row=0, column=4)
        ttk.Entry(frm_params, textvariable=self.seed_var, width=8).grid(row=0, column=5, padx=5)
        ttk.Label(frm_params, text="Города:").grid(row=1, column=0)
        ttk.Entry(frm_params, textvariable=self.cities_var, width=6).grid(row=1, column=1, padx=5)
        ttk.Label(frm_params, text="Реки:").grid(row=1, column=2)
        ttk.Entry(frm_params, textvariable=self.rivers_var, width=6).grid(row=1, column=3, padx=5)
        ttk.Label(frm_params, text="Стиль:").grid(row=1, column=4)
        style_menu = ttk.Combobox(frm_params, textvariable=self.style_var,
                                  values=["Классический", "Акварель"], state="readonly", width=12)
        style_menu.grid(row=1, column=5, padx=5)

        ttk.Button(root, text="Сгенерировать карту", command=self.on_generate).pack(pady=10)
        ttk.Button(root, text="Экспорт в PDF", command=self.on_export_pdf).pack(pady=5)

        self.preview_label = ttk.Label(root, text="Карта пока не создана")
        self.preview_label.pack(pady=10)
        self.preview_image = None

    def on_generate(self):
        w = self.width_var.get()
        h = self.height_var.get()
        seed = self.seed_var.get()
        nc = self.cities_var.get()
        nr = self.rivers_var.get()
        style = self.style_var.get()

        if w <= 16 or h <= 16:
            messagebox.showerror("Ошибка", "Ширина/высота >= 16")
            return

        self.root.config(cursor="watch")
        self.preview_label.config(text="Генерация карты...")
        self.root.update()

        def worker():
            try:
                print(f"\n=== Генерация {w}x{h}, стиль {style} ===")
                hm = generate_heightmap(width=w, height=h, seed=seed)
                bm = generate_biomemap(hm)
                cities = generate_cities(hm, count=nc)
                rivers = generate_rivers(hm, count=nr)
                roads = generate_roads(cities, hm)

                self.map_data = (hm, bm, cities, rivers, roads)

                if style == "Классический":
                    preview = visualize_map(hm, bm, cities, rivers, roads, save_path="map_result.png")
                else:
                    preview = visualize_map_watercolor(hm, bm, cities, rivers, roads, save_path="map_result_watercolor.png")

                def on_done():
                    self.preview_image = ImageTk.PhotoImage(preview.resize((500, 500)))
                    self.preview_label.config(image=self.preview_image, text="")
                    self.root.config(cursor="")
                    messagebox.showinfo("Готово", f"Карта сгенерирована ({style})")

                self.root.after(0, on_done)
            except Exception as e:
                tb = traceback.format_exc()
                def on_error():
                    messagebox.showerror("Ошибка генерации", f"{e}\n\n{tb}")
                    self.root.config(cursor="")
                    self.preview_label.config(text="")
                self.root.after(0, on_error)

        threading.Thread(target=worker, daemon=True).start()

    def on_export_pdf(self):
        if not self.map_data:
            messagebox.showerror("Ошибка", "Сначала сгенерируйте карту!")
            return
        hm, bm, cities, rivers, roads = self.map_data
        export_map_pdf(hm, bm, cities, rivers, roads, filename="map_result.pdf")
        messagebox.showinfo("Экспорт", "Карта сохранена как map_result.pdf")

if __name__ == "__main__":
    root = tk.Tk()
    app = MapApp(root)
    root.mainloop()
