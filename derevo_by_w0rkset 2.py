#!/usr/bin/env python3
"""
derevo by w0rkset — Animated ASCII Sakura Tree (Bloom & Dissolve)
Pure Python + Tkinter (zero external dependencies).

Usage:
    python derevo_by_w0rkset.py
"""

import math
import random
import time

WINDOW_TITLE = "derevo by w0rkset"
WIDTH = 1000
HEIGHT = 720
TARGET_FPS = 30
CYCLE_DURATION = 18.0  # seconds per full growth -> bloom -> dissolve cycle

PHRASE = "sakura bloom "

# Warm amber / orange / reddish-brown palette for trunk, branches & ground glow
TRUNK_COLORS = [
    "#7c2d12",  # deep reddish-brown
    "#9a3412",  # burnt sienna
    "#c2410c",  # warm rust orange
    "#ea580c",  # bright orange
    "#f97316",  # amber orange
    "#fb923c",  # soft amber
]

# Sakura pink / magenta / coral / white-pink palette for blossoms
BLOOM_COLORS = [
    "#be185d",  # deep magenta
    "#db2777",  # vivid magenta
    "#ec4899",  # sakura pink
    "#f472b6",  # soft pink
    "#fb7185",  # coral pink
    "#fbcfe8",  # pale blossom pink
    "#fff1f2",  # bright white-pink core
]

# Dimmer glow halos drawn behind bright blossom glyphs to simulate bloom
GLOW_COLORS = [
    "#4a041f",
    "#6b0f35",
    "#831843",
]


def generate_tree(cx: float, base_y: float, seed: int):
    """Procedurally generate trunk/branch glyph nodes and lush blossom cluster nodes."""
    rng = random.Random(seed)
    branch_nodes = []   # (x, y, char, color, appear_t)
    blossom_nodes = []  # (x, y, char, color, glow_color, appear_t, drift_vx, drift_vy)
    phrase_idx = 0

    def next_char():
        nonlocal phrase_idx
        ch = PHRASE[phrase_idx % len(PHRASE)]
        phrase_idx += 1
        if ch == " ":
            ch = PHRASE[phrase_idx % len(PHRASE)]
            phrase_idx += 1
        return ch

    def grow_branch(x, y, angle, length, thickness, depth, max_depth, t_start):
        steps = max(5, int(length / 7.5))
        dx = math.cos(angle) * (length / steps)
        dy = math.sin(angle) * (length / steps)

        cur_x, cur_y = x, y
        for s in range(steps):
            frac = s / max(1, steps - 1)
            appear_t = t_start + frac * (0.65 if depth == 0 else 0.48)
            cur_x += dx + rng.uniform(-0.9, 0.9)
            cur_y += dy

            nx, ny = -math.sin(angle), math.cos(angle)
            half_w = max(0, int(thickness * (1.0 - frac * 0.25)))
            for w in range(-half_w, half_w + 1, 4):
                px = cur_x + nx * w + rng.uniform(-1.4, 1.4)
                py = cur_y + ny * w + rng.uniform(-1.4, 1.4)
                dist_ratio = abs(w) / max(1, half_w) if half_w > 0 else 0.0
                c_idx = min(len(TRUNK_COLORS) - 1, int((1.0 - dist_ratio) * (len(TRUNK_COLORS) - 1)))
                if depth >= 3:
                    c_idx = max(1, c_idx - 1)
                branch_nodes.append((px, py, next_char(), TRUNK_COLORS[c_idx], appear_t))

            # Lush sakura blossom clusters on upper branches
            if depth >= max_depth - 2 and s >= steps // 4:
                cluster_count = 6 if depth == max_depth else 3
                for _ in range(cluster_count):
                    spread = 36.0 if depth == max_depth else 24.0
                    bx = cur_x + rng.gauss(0, spread)
                    by = cur_y + rng.gauss(0, spread * 0.68)
                    b_color = rng.choice(BLOOM_COLORS)
                    g_color = rng.choice(GLOW_COLORS)
                    b_appear = appear_t + rng.uniform(0.35, 1.45)
                    blossom_nodes.append((
                        bx,
                        by,
                        next_char(),
                        b_color,
                        g_color,
                        b_appear,
                        rng.uniform(-22.0, 32.0),
                        rng.uniform(22.0, 58.0),
                    ))

        if depth < max_depth:
            next_t = t_start + (0.65 if depth == 0 else 0.48)
            if depth == 0:
                # 3 main boughs (left, center-arch, right) so there is no empty V-gap
                angles = [-0.52 + rng.uniform(-0.08, 0.08), rng.uniform(-0.14, 0.14), 0.52 + rng.uniform(-0.08, 0.08)]
            else:
                num_children = 2 if rng.random() > 0.25 else 3
                if num_children == 2:
                    angles = [-0.40 + rng.uniform(-0.16, 0.16), 0.40 + rng.uniform(-0.16, 0.16)]
                else:
                    angles = [-0.55 + rng.uniform(-0.1, 0.1), rng.uniform(-0.12, 0.12), 0.55 + rng.uniform(-0.1, 0.1)]

            for spread_ang in angles:
                child_len = length * rng.uniform(0.68, 0.82)
                child_thick = max(0.0, thickness * 0.56 - 1.0)
                grow_branch(
                    cur_x,
                    cur_y,
                    angle + spread_ang,
                    child_len,
                    child_thick,
                    depth + 1,
                    max_depth,
                    next_t,
                )

    # Root flare & main trunk
    grow_branch(cx, base_y, -math.pi / 2.0, 155.0, 16.0, 0, 4, 0.35)

    branch_nodes.sort(key=lambda n: n[4])
    blossom_nodes.sort(key=lambda n: n[5])
    return branch_nodes, blossom_nodes


def generate_ground_glow(cx: float, base_y: float, seed: int):
    """Soft amber/orange glowing bed of sakura bloom letters at the base."""
    rng = random.Random(seed + 99)
    ground_nodes = []
    for i in range(260):
        gx = cx + rng.gauss(0, 165.0)
        gy = base_y + rng.gauss(6.0, 10.0)
        dist = abs(gx - cx) / 290.0
        c_idx = max(0, min(len(TRUNK_COLORS) - 1, int((1.0 - dist) * len(TRUNK_COLORS))))
        ch = PHRASE[i % len(PHRASE)]
        if ch == " ":
            ch = "."
        ground_nodes.append((gx, gy, ch, TRUNK_COLORS[c_idx]))
    return ground_nodes


class FallingPetal:
    def __init__(self, rng: random.Random, start_random_y: bool = False):
        self.rng = rng
        self.reset(start_random_y=start_random_y)

    def reset(self, start_random_y: bool = False):
        self.x = self.rng.uniform(110, WIDTH - 110)
        self.y = self.rng.uniform(40, HEIGHT - 90) if start_random_y else self.rng.uniform(70, 290)
        self.vy = self.rng.uniform(28.0, 62.0)
        self.vx = self.rng.uniform(-12.0, 18.0)
        self.phase = self.rng.uniform(0, math.tau)
        self.char = self.rng.choice("sakurabloom")
        self.color = self.rng.choice(BLOOM_COLORS)

    def step(self, dt: float, t: float):
        self.x += (self.vx + math.sin(t * 2.1 + self.phase) * 18.0) * dt
        self.y += self.vy * dt
        if self.y > HEIGHT - 45 or self.x < 10 or self.x > WIDTH - 10:
            self.reset(start_random_y=False)


def main():
    import tkinter as tk
    import tkinter.font as tkfont

    root = tk.Tk()
    root.title(WINDOW_TITLE)
    root.configure(bg="#000000")
    root.resizable(False, False)

    canvas = tk.Canvas(
        root,
        width=WIDTH,
        height=HEIGHT,
        bg="#000000",
        highlightthickness=0,
        borderwidth=0,
    )
    canvas.pack()

    font_branch = tkfont.Font(family="Consolas", size=10, weight="bold")
    font_blossom = tkfont.Font(family="Consolas", size=11, weight="bold")
    font_glow = tkfont.Font(family="Consolas", size=15, weight="bold")
    font_petal = tkfont.Font(family="Consolas", size=10)

    state = {
        "seed": 42,
        "start_time": time.perf_counter(),
        "last_frame": time.perf_counter(),
    }

    rng = random.Random(state["seed"])
    cx, base_y = WIDTH / 2.0, HEIGHT - 58.0
    branch_nodes, blossom_nodes = generate_tree(cx, base_y, state["seed"])
    ground_nodes = generate_ground_glow(cx, base_y, state["seed"])
    petals = [FallingPetal(rng, start_random_y=True) for _ in range(110)]

    def rebuild_tree(new_seed: int):
        nonlocal branch_nodes, blossom_nodes, ground_nodes
        state["seed"] = new_seed
        state["start_time"] = time.perf_counter()
        branch_nodes, blossom_nodes = generate_tree(cx, base_y, new_seed)
        ground_nodes = generate_ground_glow(cx, base_y, new_seed)

    def on_key(ev):
        k = ev.keysym.lower()
        if k in ("space", "j", "cyrillic_o") or getattr(ev, "keycode", None) == 74:
            state["start_time"] = time.perf_counter()
        elif k == "r":
            rebuild_tree(random.randint(1, 99999))
        elif k in ("q", "escape"):
            root.destroy()

    root.bind("<Key>", on_key)

    def tick():
        now = time.perf_counter()
        dt = min(0.05, now - state["last_frame"])
        state["last_frame"] = now

        elapsed = now - state["start_time"]
        cycle_t = elapsed % CYCLE_DURATION

        dissolve_start = 12.5
        dissolve_progress = max(0.0, (cycle_t - dissolve_start) / (CYCLE_DURATION - dissolve_start))

        canvas.delete("all")

        # 1. Soft glyph-based amber ground glow
        for gx, gy, ch, col in ground_nodes:
            canvas.create_text(gx, gy, text=ch, fill=col, font=font_branch)

        # 2. Trunk & branches
        if dissolve_progress < 0.85:
            trunk_fade = 1.0 - max(0.0, (dissolve_progress - 0.35) / 0.5)
            for px, py, ch, col, appear_t in branch_nodes:
                if cycle_t >= appear_t:
                    if trunk_fade < 1.0 and rng.random() > trunk_fade:
                        continue
                    canvas.create_text(px, py, text=ch, fill=col, font=font_branch)

        # 3. Blossom glow + sakura bloom glyphs
        for bx, by, ch, col, g_col, appear_t, dvx, dvy in blossom_nodes:
            if cycle_t < appear_t:
                continue

            if dissolve_progress > 0.0:
                local_d = max(0.0, dissolve_progress - (hash(ch) % 10) * 0.03)
                if local_d > 0.88:
                    continue
                dx = dvx * local_d * 6.5 + math.sin(elapsed * 2.5 + bx * 0.05) * 14.0 * local_d
                dy = dvy * local_d * 5.2
                px, py = bx + dx, by + dy
                if py > HEIGHT - 45:
                    continue
                canvas.create_text(px, py, text=ch, fill=col, font=font_blossom)
            else:
                sway = math.sin(elapsed * 1.8 + bx * 0.02 + by * 0.02) * 1.8
                px, py = bx + sway, by
                canvas.create_text(px, py, text=ch, fill=g_col, font=font_glow)
                canvas.create_text(px, py, text=ch, fill=col, font=font_blossom)

        # 4. Continuous falling petals
        for p in petals:
            p.step(dt, elapsed)
            canvas.create_text(p.x, p.y, text=p.char, fill=p.color, font=font_petal)

        root.after(int(1000 / TARGET_FPS), tick)

    root.after(10, tick)
    root.mainloop()


if __name__ == "__main__":
    main()