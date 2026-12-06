import math
import json
import random
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

NOTE_TEXT = "Hope this made you smile. You have a pretty good taste in gardnening (: ☀"
SAVE_FILE = Path(__file__).with_name("garden_save.json")

class PixelFlowerGarden:
    PALETTE = [
        ("Rose", "#ff7896"),
        ("Lilac", "#b691f4"),
        ("Sunshine", "#ffb84f"),
        ("Berry", "#ec6596"),
        ("Sky", "#65b9e8"),
        ("Mint", "#64c6a1"),
    ]

    THEMES = {
        "day": {
            "ui": "#fff8ee", "border": "#dce9d8", "title": "#31594f",
            "body": "#71877a", "muted": "#a17868", "label": "#8a8174",
            "count": "#55796c", "button_text": "#31594f",
            "main_button": "#d8eee2", "note_button": "#fce4e8",
            "reset_button": "#eee8dc", "mode_button": "#e5e9fa",
            "sky": "#dff3f0", "hill": "#b6dda5", "grass": "#96ce87",
            "path": "#d9d5a8", "stone": "#eee6be", "cloud": "#ffffff",
            "sun": "#ffd36e", "moon": "#fff0b8", "moon_cutout": "#dff3f0",
            "star": "#fff6ca", "sky_text": "#5d8175",
            "distant_a": "#fff0a8", "distant_b": "#f8c4da",
            "distant_stem": "#478c5b", "shadow": "#79b877",
            "stem": "#438c59", "leaf": "#55a96a", "center": "#ffd36e",
            "butterfly_body": "#705d75", "input_bg": "#ffffff", "input_fg": "#31594f",
        },
        "night": {
            "ui": "#191b32", "border": "#343752", "title": "#f4e6fa",
            "body": "#c0bdd6", "muted": "#c7a9d1", "label": "#c0bdd6",
            "count": "#e4d5f2", "button_text": "#302844",
            "main_button": "#c9b0f5", "note_button": "#f2b9d0",
            "reset_button": "#c4c5db", "mode_button": "#f4dc91",
            "sky": "#171d3b", "hill": "#496653", "grass": "#304d43",
            "path": "#77718b", "stone": "#a49bb1", "cloud": "#535c7e",
            "sun": "#ffd36e", "moon": "#fff1bd", "moon_cutout": "#171d3b",
            "star": "#fff2bd", "sky_text": "#d8c9ed",
            "distant_a": "#ffe89b", "distant_b": "#f7b4d2",
            "distant_stem": "#638d69", "shadow": "#263d43",
            "stem": "#70a978", "leaf": "#79c987", "center": "#ffe58a",
            "butterfly_body": "#e4d6ef", "input_bg": "#292d4b", "input_fg": "#f4e6fa",
        },
    }

    def __init__(self, root):
        self.root = root
        self.root.title("The Garden of Tiny Joys")
        self.root.geometry("960x740")
        self.root.minsize(700, 600)
        self.is_night = False
        self.theme = self.THEMES["day"]
        self.root.configure(bg=self.theme["ui"])

        self.flowers = [
            self.make_flower(0.19, 0.90, "#ff7896", "daisy"),
            self.make_flower(0.78, 0.88, "#ffb84f", "tulip"),
            self.make_flower(0.53, 0.94, "#b691f4", "daisy"),
        ]
        self.selected_color = self.PALETTE[0][1]
        self.note_text = NOTE_TEXT
        self.load_garden()
        self.fliers = [
            {"x": 0.22, "day_y": 0.30, "night_y": 0.74, "speed": 0.0011, "phase": 0.0},
            {"x": 0.68, "day_y": 0.43, "night_y": 0.82, "speed": 0.0008, "phase": 2.0},
        ]
        self.sparkles = [
            (0.12, 0.27), (0.37, 0.18), (0.59, 0.31),
            (0.91, 0.20), (0.47, 0.43), (0.29, 0.48),
        ]

        self.build_ui()
        selected_name = next(
            (name for name, color in self.PALETTE if color == self.selected_color),
            "Rose",
        )
        self.choose_color(self.selected_color, selected_name)
        self.apply_theme()
        self.update_count()
        self.root.after(100, self.animate)

    def load_garden(self):
        try:
            saved = json.loads(SAVE_FILE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return
        if not isinstance(saved, dict):
            return

        saved_flowers = saved.get("flowers")
        if isinstance(saved_flowers, list):
            flowers = []
            for item in saved_flowers:
                if not isinstance(item, dict):
                    continue
                try:
                    x = min(max(float(item["x"]), 0.02), 0.98)
                    base_y = min(max(float(item["base_y"]), 0.62), 0.98)
                    stem = min(max(float(item["stem"]), 0.08), 0.40)
                    petal = str(item["petal"])
                except (KeyError, TypeError, ValueError):
                    continue
                if not petal.startswith("#") or len(petal) != 7:
                    petal = self.PALETTE[0][1]
                kind = item.get("kind", "daisy")
                if kind not in ("daisy", "tulip"):
                    kind = "daisy"
                flowers.append(
                    {
                        "x": x,
                        "base_y": base_y,
                        "stem": stem,
                        "petal": petal,
                        "kind": kind,
                        "growth": 1.0,
                    }
                )
            self.flowers = flowers

        saved_color = saved.get("selected_color")
        palette_colors = {color for _name, color in self.PALETTE}
        if isinstance(saved_color, str) and saved_color in palette_colors:
            self.selected_color = saved_color

        self.is_night = bool(saved.get("night", False))
        self.theme = self.THEMES["night" if self.is_night else "day"]
        note = saved.get("note", NOTE_TEXT)
        if isinstance(note, str) and note.strip():
            self.note_text = note[:500]

    def save_garden(self):
        data = {
            "flowers": self.flowers,
            "selected_color": self.selected_color,
            "night": self.is_night,
            "note": self.note_text,
        }
        try:
            SAVE_FILE.write_text(
                json.dumps(data, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError:
            if hasattr(self, "hint_label"):
                self.hint_label.config(text="Garden could not save this time.")

    def build_ui(self):
        self.header = tk.Frame(self.root, bg="#fff8ee")
        self.header.pack(fill="x", padx=28, pady=(20, 10))

        self.kicker_label = tk.Label(
            self.header,
            text="A LITTLE INTERACTIVE PROJECT",
            font=("Segoe UI", 9, "bold"),
            fg="#a17868",
            bg="#fff8ee",
        )
        self.kicker_label.pack()

        self.title_label = tk.Label(
            self.header,
            text="the garden of tiny joys",
            font=("Segoe UI", 27, "bold"),
            fg="#31594f",
            bg="#fff8ee",
        )
        self.title_label.pack(pady=(2, 0))

        self.subtitle_label = tk.Label(
            self.header,
            text="Plant a bloom, switch the sky, and tap a flower for a tiny note.",
            font=("Segoe UI", 11),
            fg="#71877a",
            bg="#fff8ee",
        )
        self.subtitle_label.pack(pady=(3, 0))

        self.garden_frame = tk.Frame(
            self.root,
            bg="#dce9d8",
            padx=5,
            pady=5,
        )
        self.garden_frame.pack(fill="both", expand=True, padx=30, pady=(8, 12))

        self.canvas = tk.Canvas(
            self.garden_frame,
            bg="#dff3f0",
            highlightthickness=0,
            cursor="hand2",
        )
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Button-1>", self.plant_at_click)
        self.canvas.bind("<Configure>", self.draw_scene)

        self.controls = tk.Frame(self.root, bg="#fff8ee")
        self.controls.pack(fill="x", padx=34, pady=(0, 5))

        self.color_area = tk.Frame(self.controls, bg="#fff8ee")
        self.color_area.pack(side="left")

        self.color_title_label = tk.Label(
            self.color_area,
            text="CHOOSE A COLOR",
            font=("Segoe UI", 8, "bold"),
            fg="#8a8174",
            bg="#fff8ee",
        )
        self.color_title_label.pack(anchor="w", pady=(0, 4))

        self.swatches = tk.Frame(self.color_area, bg="#fff8ee")
        self.swatches.pack(anchor="w")

        self.swatch_buttons = []
        for name, color in self.PALETTE:
            button = tk.Button(
                self.swatches,
                text=" ",
                width=2,
                height=1,
                bg=color,
                activebackground=color,
                relief="solid",
                bd=2,
                highlightthickness=0,
                cursor="hand2",
                command=lambda value=color, label=name: self.choose_color(value, label),
            )
            button.pack(side="left", padx=(0, 7))
            self.swatch_buttons.append((button, color))

        self.color_hint = tk.Label(
            self.color_area,
            text="Rose selected",
            font=("Segoe UI", 9),
            fg="#71877a",
            bg="#fff8ee",
        )
        self.color_hint.pack(anchor="w", pady=(3, 0))

        self.buttons = tk.Frame(self.controls, bg="#fff8ee")
        self.buttons.pack(side="right", anchor="center", pady=(12, 0))

        self.mode_button = self.make_button(
            self.buttons, "☾ Night mode", self.toggle_mode, "#e5e9fa"
        )
        self.mode_button.pack(side="left", padx=(0, 7))
        self.surprise_button = self.make_button(
            self.buttons, "Surprise bloom ✿", self.surprise_bloom, "#d8eee2"
        )
        self.surprise_button.pack(
            side="left", padx=(0, 7)
        )
        self.note_button = self.make_button(
            self.buttons, "Write a note ✎", self.open_note, "#fce4e8"
        )
        self.note_button.pack(
            side="left", padx=(0, 7)
        )
        self.reset_button = self.make_button(
            self.buttons, "Start fresh", self.reset_garden, "#eee8dc"
        )
        self.reset_button.pack(
            side="left"
        )

        self.count_label = tk.Label(
            self.root,
            text="",
            font=("Segoe UI", 10, "bold"),
            fg="#55796c",
            bg="#fff8ee",
        )
        self.count_label.pack(pady=(4, 17))

        self.hint_label = tk.Label(
            self.root,
            text="Tap any flower to reveal your note.",
            font=("Segoe UI", 9),
            fg="#71877a",
            bg="#fff8ee",
        )
        self.hint_label.pack(pady=(0, 12))

    def apply_theme(self):
        theme = self.theme
        self.root.configure(bg=theme["ui"])
        for frame in (self.header, self.controls, self.color_area, self.swatches, self.buttons):
            frame.configure(bg=theme["ui"])
        self.garden_frame.configure(bg=theme["border"])

        for label, foreground in (
            (self.kicker_label, "muted"),
            (self.title_label, "title"),
            (self.subtitle_label, "body"),
            (self.color_title_label, "label"),
            (self.color_hint, "body"),
            (self.count_label, "count"),
            (self.hint_label, "body"),
        ):
            label.configure(bg=theme["ui"], fg=theme[foreground])

        self.mode_button.configure(
            text="☀ Day mode" if self.is_night else "☾ Night mode",
            bg=theme["mode_button"],
            activebackground=theme["mode_button"],
            fg=theme["button_text"],
            activeforeground=theme["button_text"],
        )
        for button, key in (
            (self.surprise_button, "main_button"),
            (self.note_button, "note_button"),
            (self.reset_button, "reset_button"),
        ):
            button.configure(
                bg=theme[key],
                activebackground=theme[key],
                fg=theme["button_text"],
                activeforeground=theme["button_text"],
            )

        self.canvas.configure(bg=theme["sky"])
        self.draw_scene()

    def toggle_mode(self):
        self.is_night = not self.is_night
        self.theme = self.THEMES["night" if self.is_night else "day"]
        self.apply_theme()
        self.update_count()
        self.hint_label.config(
            text="Night garden: tap a flower to read your note ✨"
            if self.is_night
            else "Day garden: tap a flower to read your note ✨"
        )
        self.save_garden()

    def make_button(self, parent, text, command, color):
        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 9, "bold"),
            fg="#31594f",
            bg=color,
            activebackground=color,
            activeforeground="#31594f",
            relief="flat",
            padx=12,
            pady=9,
            cursor="hand2",
        )

    def make_flower(self, x, base_y, color, kind=None, growth=1.0):
        return {
            "x": x,
            "base_y": base_y,
            "stem": random.uniform(0.17, 0.27),
            "petal": color,
            "kind": kind or random.choice(("daisy", "tulip", "daisy")),
            "growth": growth,
        }

    def choose_color(self, color, name):
        self.selected_color = color
        self.color_hint.config(text=f"{name} selected")
        for button, button_color in self.swatch_buttons:
            button.config(
                bd=3 if button_color == color else 1,
                relief="solid",
            )
        self.save_garden()

    def plant_at_click(self, event):
        width = max(self.canvas.winfo_width(), 1)
        height = max(self.canvas.winfo_height(), 1)
        grass_top = height * 0.60

        if self.flower_at(event.x, event.y, width, height):
            self.reveal_note()
            return

        if event.y < grass_top + 8:
            self.hint_label.config(text="Tap the meadow below to plant a flower 🌱")
            return

        x = min(max(event.x / width, 0.06), 0.94)
        base_y = min(max(event.y / height, 0.70), 0.97)
        self.flowers.append(self.make_flower(x, base_y, self.selected_color, growth=0.05))
        self.update_count()
        self.hint_label.config(text="Your new bloom is growing ✨")
        self.save_garden()
        self.draw_scene()

    def surprise_bloom(self):
        self.flowers.append(
            self.make_flower(
                random.uniform(0.12, 0.88),
                random.uniform(0.72, 0.94),
                self.selected_color,
                growth=0.05,
            )
        )
        self.update_count()
        self.hint_label.config(text="A surprise bloom is growing ✨")
        self.save_garden()
        self.draw_scene()

    def reset_garden(self):
        self.flowers.clear()
        self.update_count()
        self.hint_label.config(text="A fresh garden. Tap the meadow to plant 🌱")
        self.save_garden()
        self.draw_scene()

    def update_count(self):
        count = len(self.flowers)
        word = "bloom" if count == 1 else "blooms"
        self.count_label.config(text=f"✿  {count} little {word}  ✿")

    def open_note(self):
        editor = tk.Toplevel(self.root)
        editor.title("Write a tiny note")
        editor.configure(bg=self.theme["ui"])
        editor.resizable(False, False)
        editor.transient(self.root)
        editor.grab_set()

        tk.Label(
            editor,
            text="Write a little note for the garden",
            font=("Segoe UI", 12, "bold"),
            fg=self.theme["title"],
            bg=self.theme["ui"],
        ).pack(padx=18, pady=(16, 8))
        note_box = tk.Text(
            editor,
            width=38,
            height=4,
            wrap="word",
            font=("Segoe UI", 10),
            bg=self.theme["input_bg"],
            fg=self.theme["input_fg"],
            insertbackground=self.theme["input_fg"],
            relief="flat",
            padx=10,
            pady=9,
        )
        note_box.pack(padx=18, pady=(0, 10))
        note_box.insert("1.0", self.note_text)

        def save_note():
            note = note_box.get("1.0", "end-1c").strip()
            if not note:
                self.hint_label.config(text="Add a note first, then save it ✎")
                return
            self.note_text = note[:500]
            self.save_garden()
            self.hint_label.config(text="Note saved—tap a flower to reveal it ♡")
            editor.destroy()

        tk.Button(
            editor,
            text="Save note",
            command=save_note,
            font=("Segoe UI", 9, "bold"),
            fg=self.theme["button_text"],
            bg=self.theme["main_button"],
            activebackground=self.theme["main_button"],
            relief="flat",
            padx=15,
            pady=8,
            cursor="hand2",
        ).pack(pady=(0, 16))

    def reveal_note(self):
        messagebox.showinfo("A tiny note", self.note_text, parent=self.root)

    def flower_at(self, x, y, width, height):
        for flower in sorted(self.flowers, key=lambda item: item["base_y"], reverse=True):
            growth = max(0.05, float(flower.get("growth", 1.0)))
            base_cell = max(4, min(7, int(height / 70)))
            cell = max(1, int(base_cell * (0.2 + 0.8 * growth)))
            center_x = int(flower["x"] * width)
            base_y = int(flower["base_y"] * height)
            stem_height = int(flower["stem"] * height * growth)
            head_top = base_y - stem_height - 11 * cell
            if abs(x - center_x) <= 8 * cell and head_top <= y <= head_top + 12 * cell:
                return True
        return False

    def animate(self):
        for flier in self.fliers:
            flier["x"] += flier["speed"]
            flier["phase"] += 0.16
            if flier["x"] > 1.08:
                flier["x"] = -0.08
        for flower in self.flowers:
            flower["growth"] = min(1.0, float(flower.get("growth", 1.0)) + 0.055)
        self.draw_scene()
        self.root.after(90, self.animate)

    def draw_scene(self, _event=None):
        canvas = self.canvas
        width = max(canvas.winfo_width(), 1)
        height = max(canvas.winfo_height(), 1)
        canvas.delete("all")
        theme = self.theme

        grass_top = int(height * 0.61)
        canvas.create_rectangle(0, 0, width, height, fill=theme["sky"], outline="")

        self.draw_cloud(width * 0.14, height * 0.18)
        self.draw_cloud(width * 0.55, height * 0.12)
        self.draw_sun(width * 0.83, height * 0.27)

        # Far hill and layered meadow give the scene a little depth.
        canvas.create_polygon(
            0, grass_top + 30,
            width * 0.18, grass_top - 4,
            width * 0.36, grass_top + 25,
            width * 0.59, grass_top - 12,
            width * 0.80, grass_top + 23,
            width, grass_top - 3,
            width, height,
            0, height,
            fill=theme["hill"],
            outline="",
        )
        canvas.create_rectangle(
            0, grass_top + 39, width, height, fill=theme["grass"], outline=""
        )

        # A soft stepping-stone path winding through the garden.
        canvas.create_polygon(
            width * 0.43, grass_top + 23,
            width * 0.53, grass_top + 23,
            width * 0.68, height,
            width * 0.29, height,
            fill=theme["path"],
            outline="",
        )
        for step in range(4):
            y = grass_top + 58 + step * max(36, int(height * 0.09))
            if y < height - 16:
                x = width * (0.48 + 0.04 * (step % 2))
                canvas.create_rectangle(
                    x - 13, y, x + 13, y + 6,
                    fill=theme["stone"],
                    outline="",
                )

        self.draw_distant_flowers(width, grass_top)

        # Tiny twinkles blink gently in the sky.
        stars = self.sparkles
        if self.is_night:
            stars = stars + [
                (0.08, 0.12), (0.25, 0.38), (0.44, 0.25),
                (0.63, 0.13), (0.76, 0.42), (0.94, 0.34),
                (0.36, 0.48), (0.56, 0.39),
            ]
        for index, (x_ratio, y_ratio) in enumerate(stars):
            if self.is_night or (int(self.fliers[0]["phase"] * 3) + index) % 3 != 0:
                self.draw_sparkle(width * x_ratio, height * y_ratio, 5 if self.is_night else 4)

        for flier in self.fliers:
            if self.is_night:
                self.draw_firefly(flier, width, height)
            else:
                self.draw_bee(flier, width, height)

        # Draw flowers from the back of the meadow toward the front.
        for flower in sorted(self.flowers, key=lambda item: item["base_y"]):
            self.draw_flower(flower, width, height)

        canvas.create_text(
            18,
            17,
            anchor="nw",
            text="✦  your own tiny corner of the world",
            fill=theme["sky_text"],
            font=("Segoe UI", 10, "bold"),
        )

    def draw_cloud(self, x, y):
        size = 12
        color = self.theme["cloud"]
        blocks = [
            (-2, 1, 3, 1),
            (-1, 0, 3, 1),
            (2, 1, 3, 1),
            (4, 0, 3, 1),
            (6, 1, 3, 1),
        ]
        for bx, by, bw, bh in blocks:
            self.canvas.create_rectangle(
                x + bx * size,
                y + by * size,
                x + (bx + bw) * size,
                y + (by + bh) * size,
                fill=color,
                outline=color,
            )

    def draw_sun(self, x, y):
        if self.is_night:
            self.canvas.create_oval(
                x, y, x + 70, y + 70,
                fill=self.theme["moon"], outline=self.theme["moon"],
            )
            self.canvas.create_oval(
                x + 20, y - 10, x + 84, y + 55,
                fill=self.theme["moon_cutout"], outline=self.theme["moon_cutout"],
            )
            self.canvas.create_rectangle(
                x + 14, y + 22, x + 20, y + 28,
                fill="#e4d59d", outline="",
            )
            return

        size = 10
        color = self.theme["sun"]
        for bx, by, bw, bh in [
            (2, 0, 3, 1), (1, 1, 5, 1), (0, 2, 7, 3), (1, 5, 5, 1), (2, 6, 3, 1)
        ]:
            self.canvas.create_rectangle(
                x + bx * size, y + by * size,
                x + (bx + bw) * size, y + (by + bh) * size,
                fill=color, outline=color,
            )
        # Tiny cheerful face.
        canvas = self.canvas
        canvas.create_rectangle(x + 20, y + 23, x + 24, y + 27, fill="#ad8154", outline="")
        canvas.create_rectangle(x + 45, y + 23, x + 49, y + 27, fill="#ad8154", outline="")
        canvas.create_rectangle(x + 28, y + 39, x + 41, y + 43, fill="#e99b69", outline="")

    def draw_distant_flowers(self, width, grass_top):
        theme = self.theme
        for x_ratio, y_offset, color in [
            (0.08, 48, theme["distant_a"]), (0.30, 30, theme["distant_b"]),
            (0.70, 36, theme["distant_a"]), (0.92, 49, theme["distant_b"]),
        ]:
            x = width * x_ratio
            y = grass_top + y_offset
            self.canvas.create_rectangle(x - 2, y + 6, x + 2, y + 25, fill=theme["distant_stem"], outline="")
            self.canvas.create_rectangle(x - 7, y, x - 2, y + 6, fill=color, outline=color)
            self.canvas.create_rectangle(x + 2, y, x + 7, y + 6, fill=color, outline=color)
            self.canvas.create_rectangle(x - 2, y - 4, x + 2, y + 2, fill=color, outline=color)
            self.canvas.create_rectangle(x - 2, y + 1, x + 2, y + 5, fill=theme["center"], outline="")

    def draw_sparkle(self, x, y, size):
        color = self.theme["star"]
        self.canvas.create_rectangle(x - size, y - 1, x + size, y + 1, fill=color, outline="")
        self.canvas.create_rectangle(x - 1, y - size, x + 1, y + size, fill=color, outline="")

    def draw_bee(self, flier, width, height):
        x = flier["x"] * width
        y = flier["day_y"] * height + math.sin(flier["phase"]) * 8
        canvas = self.canvas
        # Pixel wings, striped body, and a tiny stinger.
        canvas.create_rectangle(x - 8, y - 13, x - 1, y - 5, fill="#f7ffff", outline="")
        canvas.create_rectangle(x + 2, y - 14, x + 9, y - 5, fill="#f7ffff", outline="")
        canvas.create_rectangle(x - 12, y - 5, x + 10, y + 7, fill="#ffc94f", outline="")
        canvas.create_rectangle(x - 3, y - 5, x + 1, y + 7, fill="#48404a", outline="")
        canvas.create_rectangle(x + 5, y - 5, x + 8, y + 7, fill="#48404a", outline="")
        canvas.create_rectangle(x + 10, y - 2, x + 15, y + 3, fill="#48404a", outline="")
        canvas.create_rectangle(x - 14, y, x - 11, y + 2, fill="#48404a", outline="")

    def draw_firefly(self, flier, width, height):
        x = flier["x"] * width
        y = flier["night_y"] * height + math.sin(flier["phase"]) * 10
        canvas = self.canvas
        glowing = math.sin(flier["phase"] * 2) > -0.2
        if glowing:
            canvas.create_oval(
                x - 15, y - 15, x + 15, y + 15,
                fill="#61734f", outline="",
            )
            canvas.create_oval(
                x - 9, y - 9, x + 9, y + 9,
                fill="#a3a765", outline="",
            )
        canvas.create_rectangle(
            x - 4, y - 4, x + 5, y + 5,
            fill="#fff1a6" if glowing else "#b7b885",
            outline="",
        )
        canvas.create_rectangle(x - 2, y - 7, x + 3, y - 4, fill="#d2d5a1", outline="")

    def draw_flower(self, flower, width, height):
        canvas = self.canvas
        growth = min(1.0, max(0.05, float(flower.get("growth", 1.0))))
        base_cell = max(4, min(7, int(height / 70)))
        cell = max(1, int(base_cell * (0.2 + 0.8 * growth)))
        center_x = int(flower["x"] * width)
        base_y = int(flower["base_y"] * height)
        stem_height = int(flower["stem"] * height * growth)
        head_top = base_y - stem_height - 11 * cell
        petal_color = flower["petal"]
        stem_color = self.theme["stem"]
        leaf_color = self.theme["leaf"]

        # Small shadow and stem.
        shadow_size = max(4, int(16 * growth))
        canvas.create_oval(
            center_x - shadow_size, base_y - 3, center_x + shadow_size, base_y + 5,
            fill=self.theme["shadow"], outline="",
        )
        stem_x = center_x - cell // 2
        canvas.create_rectangle(
            stem_x, head_top + 9 * cell, stem_x + cell, base_y,
            fill=stem_color, outline=stem_color,
        )
        self.draw_leaf(center_x, base_y - int(stem_height * 0.38), cell, leaf_color, "left")
        self.draw_leaf(center_x, base_y - int(stem_height * 0.68), cell, leaf_color, "right")

        if flower["kind"] == "tulip":
            blocks = [
                (5, 3, 4, 3), (4, 5, 6, 3), (5, 8, 4, 3),
                (3, 4, 2, 3), (9, 4, 2, 3),
            ]
            for bx, by, bw, bh in blocks:
                self.pixel_block(center_x, head_top, cell, bx, by, bw, bh, petal_color)
            self.pixel_block(center_x, head_top, cell, 6, 6, 2, 2, self.theme["center"])
        else:
            blocks = [
                (6, 0, 4, 4), (2, 4, 4, 4), (10, 4, 4, 4),
                (6, 8, 4, 4), (4, 3, 2, 2), (10, 3, 2, 2),
                (4, 7, 2, 2), (10, 7, 2, 2),
            ]
            for bx, by, bw, bh in blocks:
                self.pixel_block(center_x, head_top, cell, bx, by, bw, bh, petal_color)
            canvas.create_rectangle(
                center_x - 2 * cell, head_top + 4 * cell,
                center_x + 2 * cell, head_top + 8 * cell,
                fill=self.theme["center"], outline=self.theme["center"],
            )

    def pixel_block(self, center_x, top, cell, bx, by, bw, bh, color):
        self.canvas.create_rectangle(
            center_x + (bx - 8) * cell,
            top + by * cell,
            center_x + (bx - 8 + bw) * cell,
            top + (by + bh) * cell,
            fill=color,
            outline=color,
        )

    def draw_leaf(self, center_x, y, cell, color, side):
        if side == "left":
            blocks = [(-4, 0), (-3, -1), (-2, -1), (-1, 0), (-3, 1), (-2, 1)]
        else:
            blocks = [(1, 0), (2, -1), (3, -1), (4, 0), (2, 1), (3, 1)]

        for bx, by in blocks:
            self.canvas.create_rectangle(
                center_x + bx * cell, y + by * cell,
                center_x + (bx + 1) * cell, y + (by + 1) * cell,
                fill=color, outline=color,
            )


if __name__ == "__main__":
    app_window = tk.Tk()
    PixelFlowerGarden(app_window)
    app_window.mainloop()
