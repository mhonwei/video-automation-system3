"""
康威生命游戏 (Conway's Game of Life)
使用 tkinter 实现，支持 Windows 运行

规则:
  1. 活细胞周围少于2个活邻居 -> 死亡（孤独）
  2. 活细胞周围有2或3个活邻居 -> 存活
  3. 活细胞周围超过3个活邻居 -> 死亡（过密）
  4. 死细胞周围恰好有3个活邻居 -> 复活
"""

import tkinter as tk
from tkinter import ttk
import random

CELL_SIZE = 12
ROWS = 60
COLS = 80
INTERVAL_MS = 100  # 每帧毫秒数

COLOR_ALIVE = "#00FF88"
COLOR_DEAD  = "#1A1A2E"
COLOR_GRID  = "#16213E"


class GameOfLife:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("康威生命游戏 - Conway's Game of Life")
        self.root.resizable(False, False)

        # 游戏状态
        self.grid = [[False] * COLS for _ in range(ROWS)]
        self.running = False
        self.generation = 0
        self.drawing = False  # 鼠标绘制状态

        self._build_ui()
        self._bind_events()
        self.random_fill()

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        # 顶部控制栏
        ctrl = tk.Frame(self.root, bg="#0F3460", pady=4)
        ctrl.pack(fill=tk.X)

        btn_style = {"bg": "#E94560", "fg": "white", "relief": tk.FLAT,
                     "padx": 10, "pady": 4, "cursor": "hand2"}

        self.btn_start = tk.Button(ctrl, text="▶ 开始", command=self.start, **btn_style)
        self.btn_start.pack(side=tk.LEFT, padx=4)

        tk.Button(ctrl, text="⏸ 暂停", command=self.pause, **btn_style).pack(side=tk.LEFT, padx=4)
        tk.Button(ctrl, text="⏭ 单步", command=self.step, **btn_style).pack(side=tk.LEFT, padx=4)
        tk.Button(ctrl, text="🔀 随机", command=self.random_fill, **btn_style).pack(side=tk.LEFT, padx=4)
        tk.Button(ctrl, text="🗑 清空", command=self.clear, **btn_style).pack(side=tk.LEFT, padx=4)

        # 速度滑块
        tk.Label(ctrl, text="速度:", bg="#0F3460", fg="white").pack(side=tk.LEFT, padx=(16, 2))
        self.speed_var = tk.IntVar(value=5)
        tk.Scale(ctrl, from_=1, to=20, orient=tk.HORIZONTAL, variable=self.speed_var,
                 bg="#0F3460", fg="white", highlightthickness=0, length=100).pack(side=tk.LEFT)

        # 状态栏
        self.status_var = tk.StringVar(value="第 0 代  |  提示: 点击或拖动鼠标绘制细胞")
        tk.Label(ctrl, textvariable=self.status_var,
                 bg="#0F3460", fg="#AAB8C2").pack(side=tk.RIGHT, padx=8)

        # 画布
        canvas_w = COLS * CELL_SIZE
        canvas_h = ROWS * CELL_SIZE
        self.canvas = tk.Canvas(self.root, width=canvas_w, height=canvas_h,
                                bg=COLOR_DEAD, highlightthickness=0)
        self.canvas.pack()

        # 预创建所有矩形对象（避免每帧 delete/create）
        self.rects = []
        for r in range(ROWS):
            row_rects = []
            for c in range(COLS):
                x0, y0 = c * CELL_SIZE + 1, r * CELL_SIZE + 1
                x1, y1 = x0 + CELL_SIZE - 2, y0 + CELL_SIZE - 2
                rect = self.canvas.create_rectangle(x0, y0, x1, y1,
                                                    fill=COLOR_DEAD, outline="")
                row_rects.append(rect)
            self.rects.append(row_rects)

    def _bind_events(self):
        self.canvas.bind("<Button-1>",        self._on_press)
        self.canvas.bind("<B1-Motion>",       self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)

    # ------------------------------------------------------------------ 绘制
    def _on_press(self, event):
        self.drawing = True
        self._toggle_cell(event.x, event.y)

    def _on_drag(self, event):
        if self.drawing:
            self._set_cell(event.x, event.y, True)

    def _on_release(self, _event):
        self.drawing = False

    def _toggle_cell(self, px, py):
        r, c = py // CELL_SIZE, px // CELL_SIZE
        if 0 <= r < ROWS and 0 <= c < COLS:
            self.grid[r][c] = not self.grid[r][c]
            self._paint_cell(r, c)

    def _set_cell(self, px, py, alive: bool):
        r, c = py // CELL_SIZE, px // CELL_SIZE
        if 0 <= r < ROWS and 0 <= c < COLS:
            self.grid[r][c] = alive
            self._paint_cell(r, c)

    def _paint_cell(self, r, c):
        color = COLOR_ALIVE if self.grid[r][c] else COLOR_DEAD
        self.canvas.itemconfig(self.rects[r][c], fill=color)

    def _render(self):
        for r in range(ROWS):
            for c in range(COLS):
                self._paint_cell(r, c)

    # ------------------------------------------------------------------ 逻辑
    def _neighbors(self, r, c) -> int:
        count = 0
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = (r + dr) % ROWS, (c + dc) % COLS  # 环形边界
                if self.grid[nr][nc]:
                    count += 1
        return count

    def _next_generation(self):
        new_grid = [[False] * COLS for _ in range(ROWS)]
        alive_count = 0
        for r in range(ROWS):
            for c in range(COLS):
                n = self._neighbors(r, c)
                if self.grid[r][c]:
                    new_grid[r][c] = n in (2, 3)
                else:
                    new_grid[r][c] = (n == 3)
                if new_grid[r][c]:
                    alive_count += 1
        self.grid = new_grid
        self.generation += 1
        self.status_var.set(f"第 {self.generation} 代  |  存活细胞: {alive_count}")

    # ------------------------------------------------------------------ 控制
    def step(self):
        self._next_generation()
        self._render()

    def start(self):
        if not self.running:
            self.running = True
            self._loop()

    def pause(self):
        self.running = False

    def clear(self):
        self.running = False
        self.generation = 0
        self.grid = [[False] * COLS for _ in range(ROWS)]
        self._render()
        self.status_var.set("第 0 代  |  已清空")

    def random_fill(self, density: float = 0.3):
        self.running = False
        self.generation = 0
        self.grid = [[random.random() < density for _ in range(COLS)] for _ in range(ROWS)]
        self._render()
        self.status_var.set("第 0 代  |  随机填充完成")

    def _loop(self):
        if self.running:
            self._next_generation()
            self._render()
            delay = max(20, 200 - self.speed_var.get() * 10)
            self.root.after(delay, self._loop)


# ------------------------------------------------------------------ 入口
def main():
    root = tk.Tk()
    root.configure(bg="#0F3460")
    GameOfLife(root)
    root.mainloop()


if __name__ == "__main__":
    main()
