"""Page / scene transition: a wave of whipped cream pours down over the screen,
holds for a beat, then drips away to show the new screen.

Used by Game.run() in main.py.  Nothing else needs to know about it - any time the
game changes `state` (menu -> setup, summary -> shop, ...) the wave plays.

Skipped for quick in-game popups (play <-> pause / recipes / pantry / cook), so
those still open instantly.
"""
import math
import random

import pygame

CREAM = (255, 250, 240)
LIP_1 = (252, 214, 222)     # strawberry-cream edge
LIP_2 = (246, 176, 190)     # deeper pink right at the rim

INGAME = {"play", "cook", "recipes", "pantry", "pause"}


def wanted(old, new):
    """Should a change from screen `old` to screen `new` play the wave?"""
    if old == new:
        return False
    return not (old in INGAME and new in INGAME)


def _smooth(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


class Transition:
    COVER = 0.80        # seconds for the cream to pour over the screen
    HOLD = 0.14         # fully covered
    REVEAL = 0.85       # seconds for it to drip away
    STEP = 8            # polygon resolution (px)

    def __init__(self, w, h):
        self.W, self.H = w, h
        self.phase = None          # None | "cover" | "reveal"
        self.t = 0.0
        self.snap = None
        rng = random.Random(11)
        # (x, half-width, length) of the drips that lead the wave
        self.drips = [(rng.uniform(0, w), rng.uniform(26, 52), rng.uniform(22, 70)) for _ in range(18)]
        self.max_drip = max(d[2] for d in self.drips)

    # ------------------------------------------------------------ control
    @property
    def active(self):
        return self.phase is not None

    def start(self, snapshot):
        self.snap = snapshot
        self.phase = "cover"
        self.t = 0.0

    def update(self, dt):
        if self.phase is None:
            return
        self.t += dt
        if self.phase == "cover" and self.t >= self.COVER + self.HOLD:
            self.phase, self.t = "reveal", 0.0
        elif self.phase == "reveal" and self.t >= self.REVEAL:
            self.phase, self.snap = None, None

    def input_blocked(self):
        return self.phase == "cover" or (self.phase == "reveal" and self.t < 0.30)

    # ----------------------------------------------------------- geometry
    def _edge_y(self, x, pos, ph, sign):
        y = pos + 15 * math.sin(x * 0.019 + ph) + 8 * math.sin(x * 0.047 - ph * 1.6)
        for dx, w, ln in self.drips:
            d = abs(x - dx)
            if d < w:
                y += sign * ln * math.sqrt(1 - (d / w) ** 2)
        return y

    def polygons(self):
        """[(colour, points), ...] to paint, back to front. Pure geometry (no pygame)."""
        if self.phase is None:
            return []
        W, H = self.W, self.H
        lo = -(self.max_drip + 40)
        hi = H + 45
        if self.phase == "cover":
            k = _smooth(self.t / self.COVER)
            pos = lo + (hi - lo) * k
            ph = self.t * 5.0
            xs = range(0, W + self.STEP, self.STEP)
            edge = [(x, self._edge_y(x, pos, ph, +1)) for x in xs]       # cream hangs down in drips
            polys = []
            for off, col in ((14, LIP_2), (7, LIP_1), (0, CREAM)):
                polys.append((col, [(0, -20), (W, -20)] + [(x, y + off) for x, y in reversed(edge)]))
            return polys
        k = _smooth(self.t / self.REVEAL)
        pos = lo + (hi - lo) * k
        ph = 1.7 + self.t * 5.0
        xs = range(0, W + self.STEP, self.STEP)
        edge = [(x, self._edge_y(x, pos, ph, -1)) for x in xs]            # cream peaks climb up as it drains
        polys = []
        for off, col in ((-14, LIP_2), (-7, LIP_1), (0, CREAM)):
            polys.append((col, [(x, y + off) for x, y in edge] + [(W, H + 20), (0, H + 20)]))
        return polys

    # -------------------------------------------------------------- draw
    def draw(self, canvas):
        if self.phase is None:
            return
        if self.phase == "cover" and self.t >= self.COVER:      # fully covered
            canvas.fill(CREAM)
            self._sparkle(canvas)
            return
        for col, pts in self.polygons():
            pygame.draw.polygon(canvas, col, pts)

    def _sparkle(self, canvas):
        """A few sprinkles on the cream while the screen is hidden."""
        t = self.t
        cols = ((240, 140, 150), (252, 224, 120), (156, 185, 140), (200, 185, 225))
        for i in range(14):
            x = (i * 71 + 40) % self.W
            y = (i * 113 + 60) % self.H
            a = i * 1.3 + t * 2.0
            dx, dy = math.cos(a) * 5, math.sin(a) * 5
            pygame.draw.line(canvas, cols[i % 4], (x - dx, y - dy), (x + dx, y + dy), 3)
