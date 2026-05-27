#!/usr/bin/env python3
"""俄罗斯方块 - 使用 tkinter 实现（标准库，无需额外依赖）"""

import random
import tkinter as tk

COLS = 10
ROWS = 20
CELL = 28
SIDE = 180
WIDTH = COLS * CELL + SIDE
HEIGHT = ROWS * CELL + 40

COLORS = [
    "#00F0F0",  # I
    "#F0F000",  # O
    "#A000F0",  # T
    "#00F000",  # S
    "#F00000",  # Z
    "#0000F0",  # J
    "#F0A000",  # L
]

SHAPES = [
    [[(0, 1), (1, 1), (2, 1), (3, 1)]],
    [[(1, 0), (2, 0), (1, 1), (2, 1)]],
    [
        [(1, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (1, 1), (2, 1), (1, 2)],
        [(0, 1), (1, 1), (2, 1), (1, 2)],
        [(1, 0), (0, 1), (1, 1), (1, 2)],
    ],
    [
        [(1, 0), (2, 0), (0, 1), (1, 1)],
        [(1, 0), (1, 1), (2, 1), (2, 2)],
    ],
    [
        [(0, 0), (1, 0), (1, 1), (2, 1)],
        [(2, 0), (1, 1), (2, 1), (1, 2)],
    ],
    [
        [(0, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (1, 2)],
        [(0, 1), (1, 1), (2, 1), (2, 2)],
        [(1, 0), (1, 1), (0, 2), (1, 2)],
    ],
    [
        [(2, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (1, 1), (1, 2), (2, 2)],
        [(0, 1), (1, 1), (2, 1), (0, 2)],
        [(0, 0), (1, 0), (1, 1), (1, 2)],
    ],
]

LINE_SCORES = [0, 100, 300, 500, 800]
DROP_MS_INITIAL = 700
DROP_MS_MIN = 120
DROP_MS_STEP = 45


class Piece:
    def __init__(self, shape_idx: int):
        self.shape_idx = shape_idx
        self.rotations = SHAPES[shape_idx]
        self.rotation = 0
        self.color = COLORS[shape_idx]
        self.x = COLS // 2 - 2
        self.y = 0

    def cells(self):
        if self.shape_idx == 1:
            offsets = self.rotations[0]
        else:
            offsets = self.rotations[self.rotation % len(self.rotations)]
        return [(self.x + cx, self.y + cy) for cx, cy in offsets]


class TetrisApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("俄罗斯方块")
        self.root.resizable(False, False)
        self.root.configure(bg="#0F0F19")

        self.canvas = tk.Canvas(
            self.root,
            width=WIDTH,
            height=HEIGHT,
            bg="#0F0F19",
            highlightthickness=0,
        )
        self.canvas.pack()

        self.root.bind("<Key>", self.on_key)
        self.reset_state()
        self.tick()

    def reset_state(self):
        self.board = [[None] * COLS for _ in range(ROWS)]
        self.score = 0
        self.lines = 0
        self.level = 1
        self.drop_ms = DROP_MS_INITIAL
        self.game_over = False
        self.paused = False
        self.current = self.new_piece()
        self.next_piece = self.new_piece()
        if not self.valid(self.current.cells()):
            self.game_over = True

    def new_piece(self) -> Piece:
        return Piece(random.randint(0, len(SHAPES) - 1))

    def valid(self, cells):
        for x, y in cells:
            if x < 0 or x >= COLS or y >= ROWS:
                return False
            if y >= 0 and self.board[y][x] is not None:
                return False
        return True

    def lock_piece(self):
        for x, y in self.current.cells():
            if y < 0:
                self.game_over = True
                return
            self.board[y][x] = self.current.color
        cleared = self.clear_lines()
        if cleared:
            self.lines += cleared
            self.score += LINE_SCORES[cleared] * self.level
            self.level = 1 + self.lines // 10
            self.drop_ms = max(
                DROP_MS_MIN,
                DROP_MS_INITIAL - (self.level - 1) * DROP_MS_STEP,
            )
        self.current = self.next_piece
        self.next_piece = self.new_piece()
        if not self.valid(self.current.cells()):
            self.game_over = True

    def clear_lines(self) -> int:
        kept = [row for row in self.board if any(c is None for c in row)]
        cleared = ROWS - len(kept)
        for _ in range(cleared):
            kept.insert(0, [None] * COLS)
        self.board = kept
        return cleared

    def move(self, dx, dy):
        if self.game_over or self.paused:
            return False
        self.current.x += dx
        self.current.y += dy
        if not self.valid(self.current.cells()):
            self.current.x -= dx
            self.current.y -= dy
            if dy > 0:
                self.lock_piece()
            return False
        return True

    def rotate(self, direction=1):
        if self.game_over or self.paused or self.current.shape_idx == 1:
            return
        old = self.current.rotation
        self.current.rotation = (self.current.rotation + direction) % len(
            self.current.rotations
        )
        if not self.valid(self.current.cells()):
            for kick in (1, -1, 2, -2):
                self.current.x += kick
                if self.valid(self.current.cells()):
                    return
                self.current.x -= kick
            self.current.rotation = old

    def hard_drop(self):
        if self.game_over or self.paused:
            return
        while self.move(0, 1):
            self.score += 2

    def ghost_cells(self):
        dy = 0
        while self.valid([(x, y + dy + 1) for x, y in self.current.cells()]):
            dy += 1
        return [(x, y + dy) for x, y in self.current.cells()]

    def on_key(self, event):
        key = event.keysym.lower()
        if key == "escape":
            self.root.quit()
            return
        if key == "r":
            self.reset_state()
            return
        if key == "p":
            self.paused = not self.paused
            return
        if self.game_over:
            if key in ("return", "space"):
                self.reset_state()
            return
        if self.paused:
            return
        if key in ("left", "a"):
            self.move(-1, 0)
        elif key in ("right", "d"):
            self.move(1, 0)
        elif key in ("down", "s"):
            if self.move(0, 1):
                self.score += 1
        elif key in ("up", "w"):
            self.rotate(1)
        elif key == "z":
            self.rotate(-1)
        elif key == "space":
            self.hard_drop()

    def tick(self):
        if not (self.game_over or self.paused):
            self.move(0, 1)
        self.draw()
        self.root.after(self.drop_ms, self.tick)

    def draw_cell(self, x, y, color, ox=0, oy=20, ghost=False):
        x1 = ox + x * CELL + 1
        y1 = oy + y * CELL + 1
        x2 = x1 + CELL - 2
        y2 = y1 + CELL - 2
        stipple = "gray50" if ghost else ""
        self.canvas.create_rectangle(
            x1, y1, x2, y2,
            fill=color,
            outline="#E8E8F0",
            stipple=stipple,
        )

    def draw(self):
        self.canvas.delete("all")
        ox, oy = 0, 20
        bw, bh = COLS * CELL, ROWS * CELL
        self.canvas.create_rectangle(ox, oy, ox + bw, oy + bh, outline="#28283C")

        for x in range(COLS + 1):
            self.canvas.create_line(ox + x * CELL, oy, ox + x * CELL, oy + bh, fill="#28283C")
        for y in range(ROWS + 1):
            self.canvas.create_line(ox, oy + y * CELL, ox + bw, oy + y * CELL, fill="#28283C")

        for y in range(ROWS):
            for x in range(COLS):
                if self.board[y][x]:
                    self.draw_cell(x, y, self.board[y][x], ox, oy)

        if not self.game_over:
            for x, y in self.ghost_cells():
                if y >= 0:
                    self.draw_cell(x, y, self.current.color, ox, oy, ghost=True)
            for x, y in self.current.cells():
                if y >= 0:
                    self.draw_cell(x, y, self.current.color, ox, oy)

        px = bw + 16
        labels = [
            ("分数", str(self.score)),
            ("消除行", str(self.lines)),
            ("等级", str(self.level)),
        ]
        ty = 30
        for title, val in labels:
            self.canvas.create_text(px, ty, text=title + ":", fill="#E8E8F0", anchor="nw", font=("", 12))
            ty += 22
            self.canvas.create_text(px, ty, text=val, fill=COLORS[0], anchor="nw", font=("", 16, "bold"))
            ty += 42

        self.canvas.create_text(px, ty, text="下一个:", fill="#E8E8F0", anchor="nw", font=("", 12))
        ty += 24
        preview = Piece(self.next_piece.shape_idx)
        for cx, cy in preview.rotations[0]:
            self.canvas.create_rectangle(
                px + cx * 18, ty + cy * 18,
                px + cx * 18 + 16, ty + cy * 18 + 16,
                fill=preview.color, outline="#E8E8F0",
            )

        help_y = HEIGHT - 150
        for i, line in enumerate([
            "← → : 移动",
            "↑ / Z : 旋转",
            "↓ : 软降  空格: 硬降",
            "P : 暂停  R : 重开",
        ]):
            self.canvas.create_text(px, help_y + i * 22, text=line, fill="#A0A0B8", anchor="nw", font=("", 11))

        if self.paused:
            self._banner("暂停中 (P 继续)")
        elif self.game_over:
            self._banner("游戏结束 — 回车重开")

    def _banner(self, text):
        self.canvas.create_rectangle(0, 20, COLS * CELL, 20 + ROWS * CELL, fill="#000000", stipple="gray50")
        self.canvas.create_text(
            COLS * CELL // 2, 20 + ROWS * CELL // 2,
            text=text, fill="white", font=("", 16, "bold"),
        )

    def run(self):
        self.root.mainloop()


def main():
    app = TetrisApp()
    app.run()


if __name__ == "__main__":
    main()
