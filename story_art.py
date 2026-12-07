"""Pencil-drawn, layered art for the story scene: the cafe front, the dialogue card,
name ribbon, choice strips, the DAY sign and a few living touches (twinkling lights,
chimney smoke, drifting petals, rain).

Everything solid is drawn once with the kitchen's `Pen` and cached; the animated bits
are cheap alpha sprites.
"""
import math
import os
import random

import pygame

import kitchen
from kitchen import Pen, ell_pts, rr_pts

W, H = 960, 640
_DIR = os.path.dirname(os.path.abspath(__file__))
_C = {}

CREAM = (255, 250, 238)
PINK = (246, 150, 170)
PINK2 = (226, 112, 138)
DPINK = (214, 106, 122)
WOOD = (214, 160, 112)
WOOD2 = (176, 120, 84)
DARKW = (150, 100, 84)
ROSE = (214, 112, 126)
ROSE2 = (170, 76, 96)


def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _patched(fn, ss):
    old = kitchen.S
    kitchen.S = ss
    try:
        return fn()
    finally:
        kitchen.S = old


def _arch(x, y, w, h, n=18):
    """Door/window with a round top: (x, y) = top-left, w wide, h tall."""
    r = w / 2.0
    pts = [(x, y + h), (x, y + r)]
    for i in range(1, n):
        a = math.pi + math.pi * i / n
        pts.append((x + r + math.cos(a) * r, y + r + math.sin(a) * r))
    pts += [(x + w, y + r), (x + w, y + h)]
    return pts


# ============================================================ the cafe front
def _scene(event):
    rain = event == "rain"
    s = pygame.Surface((W, H))
    top, bot = ((190, 200, 222), (240, 204, 198)) if rain else ((250, 214, 182), (240, 170, 160))
    for y in range(H):
        s.fill(_mix(top, bot, min(1.0, y / 420.0)), (0, y, W, 1))
    p = Pen(W, H, seed=5)

    # clouds
    for cx, cy, sc in ((120, 70, 1.0), (520, 40, 0.8), (800, 110, 1.1), (330, 120, 0.7)):
        col = (232, 230, 240) if rain else (255, 238, 232)
        for dx, dy, rx, ry in ((0, 0, 40, 16), (-26, 6, 26, 12), (28, 7, 30, 13), (6, -10, 24, 12)):
            p.ellipse(cx + dx * sc, cy + dy * sc, rx * sc, ry * sc, col, _mix(col, (250, 190, 190), 0.35), 0.9)
    # far little houses
    for i, (x, w, h) in enumerate(((0, 90, 70), (96, 70, 96), (780, 80, 86), (866, 100, 66), (700, 64, 112))):
        base = 520
        c1 = ((246, 204, 200), (236, 214, 220), (252, 226, 200), (226, 214, 232))[i % 4]
        p.rrect(x, base - h, w, h, 4, c1, _mix(c1, (216, 160, 160), 0.4), 1.0)
        p.shape([(x - 5, base - h), (x + w / 2, base - h - 26), (x + w + 5, base - h)], (214, 128, 134), (184, 96, 112), 1.1)
        p.rrect(x + w / 2 - 7, base - h + 18, 14, 18, 3, (255, 236, 184), (250, 214, 150), 0.9)

    # ---- pavement + stones
    for y in range(520, H):
        s.fill(_mix((206, 170, 160), (170, 128, 124), (y - 520) / 120.0), (0, y, W, 1))
    p.shape([(0, 540), (W, 540), (W, H), (0, H)], (206, 170, 160), (172, 130, 126), 1.4)
    rng = random.Random(7)
    for row in range(5):
        y = 548 + row * 22
        x = -rng.randint(0, 40)
        while x < W:
            ww = rng.randint(46, 74)
            p.rrect(x, y, ww - 3, 18, 4, (224, 190, 180), (202, 164, 156), 0.9)
            x += ww

    # ---- roof, chimney, bunting
    p.rrect(566, 36, 44, 70, 3, (214, 130, 124), (182, 98, 100), 1.4, hatch=40)
    p.rrect(560, 30, 56, 12, 3, (236, 190, 176), (210, 156, 148), 1.3)
    p.shape([(104, 156), (716, 156), (684, 90), (136, 90)], (214, 112, 126), (170, 74, 98), 1.8, hatch=26)
    for r_ in range(3):                                     # shingle rows, kept inside the slanted roof
        yc = 110 + r_ * 18
        k = (yc - 90) / 66.0 * 32
        x = 136 - k + 12
        while x <= 684 + k - 12:
            p.ellipse(x, yc, 12, 9, (226, 126, 140), (190, 92, 112), 0.9)
            x += 24
    p.rrect(100, 152, 620, 18, 5, (255, 244, 228), (236, 214, 190), 1.6)

    # ---- facade (clapboards), corner posts, stone base
    p.rrect(128, 168, 564, 376, 6, (252, 218, 206), (240, 188, 180), 1.8)
    for y in range(184, 520, 15):
        p.line((130, y), (690, y), 0.8, (222, 168, 160))
    p.rrect(128, 168, 18, 376, 4, (255, 244, 228), (240, 222, 200), 1.4)
    p.rrect(674, 168, 18, 376, 4, (255, 244, 228), (240, 222, 200), 1.4)
    p.rrect(128, 500, 564, 44, 5, (214, 184, 176), (186, 152, 148), 1.5, hatch=30)
    for i in range(14):
        p.line((128 + i * 42, 502), (128 + i * 42 + 20, 542), 0.8, (170, 134, 130))

    # ---- sign plaque (the logo goes on it at the end)
    p.rrect(296, 178, 228, 58, 14, WOOD, WOOD2, 1.9, hatch=36)
    p.rrect(304, 184, 212, 46, 10, (255, 248, 232), (250, 236, 214), 1.3)
    for x in (312, 508):
        p.dot(x, 190, 1.8, (160, 120, 90))

    # ---- awning: striped, sloped toward the viewer, scalloped hem
    p.rrect(124, 238, 572, 12, 4, (255, 244, 228), (236, 214, 190), 1.5)
    n = 14
    for i in range(n):
        tx0 = 136 + i * (548 / n)
        tx1 = 136 + (i + 1) * (548 / n)
        bx0 = 116 + i * (588 / n)
        bx1 = 116 + (i + 1) * (588 / n)
        pink = i % 2 == 0
        c1, c2 = ((248, 150, 168), (226, 112, 138)) if pink else ((255, 252, 244), (238, 224, 214))
        p.shape([(tx0, 250), (tx1, 250), (bx1, 290), (bx0, 290)], c1, c2, 1.4, hatch=24 if pink else 14)
        p.ellipse((bx0 + bx1) / 2, 290, (bx1 - bx0) / 2, 14, c1, c2, 1.4)
    # shadow the awning throws on the wall
    p.soft_shadow(410, 318, 290, 16, 70)

    # ---- windows: wood frame, glowing glass, shelf of cakes, valance, flower box
    for wx in (166, 536):
        p.rrect(wx - 8, 318, 134, 170, 10, DARKW, (118, 78, 66), 1.8)
        p.rrect(wx, 326, 118, 154, 6, (255, 244, 196), (255, 212, 150), 1.4)
        p.line((wx + 59, 326), (wx + 59, 480), 1.8, DARKW)
        p.line((wx, 400), (wx + 118, 400), 1.8, DARKW)
        for sy in (392, 468):                               # little shelves with cake domes
            p.rrect(wx + 4, sy, 110, 6, 2, WOOD, WOOD2, 1.1)
            for k, c in enumerate(((255, 190, 204), (255, 236, 160), (216, 196, 240))):
                cx = wx + 22 + k * 36
                p.ellipse(cx, sy - 6, 11, 7, c, _mix(c, (230, 130, 150), 0.4), 1.1)
                p.rrect(cx - 12, sy - 6, 24, 6, 2, (255, 252, 246), (236, 226, 220), 1.0)
                p.dot(cx, sy - 14, 2, (232, 84, 100))
        for k in range(6):                                  # scalloped valance
            p.ellipse(wx + 10 + k * 20, 332, 11, 10, (250, 176, 194), (236, 138, 162), 1.2)
        p.rrect(wx - 12, 484, 142, 12, 4, (255, 244, 228), (236, 214, 190), 1.5)   # sill
        p.rrect(wx - 6, 494, 130, 26, 5, (206, 148, 112), (172, 118, 88), 1.6, hatch=34)  # flower box
        for k in range(8):
            fx = wx + 4 + k * 16
            p.shape([(fx - 4, 494), (fx, 480), (fx + 4, 494)], (126, 180, 116), (88, 144, 94), 0.9)
            c = ((250, 168, 188), (255, 252, 244), (216, 196, 240))[k % 3]
            p.ellipse(fx, 488 - (k % 2) * 7, 5.4, 5.4, c, _mix(c, (230, 130, 150), 0.3), 1.0)
            p.dot(fx, 488 - (k % 2) * 7, 1.6, (252, 214, 100))

    # ---- door: stone arch, wood door, glass, wreath, knob
    p.shape(_arch(334, 300, 152, 244), (255, 244, 228), (232, 212, 190), 1.8)
    p.shape(_arch(346, 312, 128, 232), DARKW, (112, 72, 62), 1.8, hatch=30)
    p.shape(_arch(358, 326, 104, 90), (255, 236, 176), (255, 206, 140), 1.3)
    p.line((410, 326), (410, 416), 1.4, DARKW)
    p.rrect(360, 430, 42, 82, 4, (128, 84, 70), (110, 70, 62), 1.2)
    p.rrect(418, 430, 42, 82, 4, (128, 84, 70), (110, 70, 62), 1.2)
    p.line((410, 416), (410, 544), 1.6, (92, 58, 50))
    p.dot(396, 476, 3.4, (252, 214, 112))
    p.stroke(ell_pts(396, 476, 3.4, 3.4, 10), 1.0, closed=True, double=False)
    # wreath
    wcx, wcy = 410, 372
    for k in range(14):
        a = k * math.pi * 2 / 14
        p.ellipse(wcx + math.cos(a) * 15, wcy + math.sin(a) * 15, 6.4, 3.4, (126, 180, 116), (88, 144, 94), 0.9)
    for k in range(5):
        a = k * 1.26 + 0.4
        p.dot(wcx + math.cos(a) * 15, wcy + math.sin(a) * 15, 2.4, (240, 100, 112))
    p.shape([(wcx - 11, wcy + 12), (wcx, wcy + 17), (wcx - 4, wcy + 26)], (250, 176, 194), (236, 138, 162), 1.0)
    p.shape([(wcx + 11, wcy + 12), (wcx, wcy + 17), (wcx + 4, wcy + 26)], (250, 176, 194), (236, 138, 162), 1.0)
    p.ellipse(wcx, wcy + 16, 4, 4, (252, 214, 112), (230, 170, 80), 1.0)
    # steps (front view boxes)
    p.fbox(318, 536, 184, 16, 8, ((226, 204, 196), (200, 172, 166)), ((240, 222, 214), (222, 200, 192)), 3, 1.5)
    p.fbox(304, 552, 212, 18, 9, ((224, 200, 192), (196, 168, 160)), ((240, 220, 212), (220, 198, 190)), 3, 1.5)
    p.rrect(366, 560, 88, 10, 4, (246, 168, 184), (226, 128, 150), 1.2)

    # ---- lamp posts with glowing lanterns
    for lx in (88, 732):
        p.soft_shadow(lx, 556, 22, 5, 70)
        p.rrect(lx - 5, 330, 10, 226, 4, (96, 70, 66), (70, 50, 50), 1.5)
        p.rrect(lx - 12, 548, 24, 12, 4, (110, 82, 76), (82, 60, 58), 1.4)
        p.shape([(lx - 15, 310), (lx + 15, 310), (lx + 11, 280), (lx - 11, 280)], (255, 238, 170), (255, 208, 128), 1.6)
        p.shape([(lx - 17, 280), (lx + 17, 280), (lx, 262)], (110, 82, 76), (82, 60, 58), 1.5)
        p.rrect(lx - 14, 310, 28, 6, 2, (110, 82, 76), (82, 60, 58), 1.3)
        p.line((lx, 330), (lx + (30 if lx < 400 else -30), 346), 1.6, (96, 70, 66))
        p.shape(ell_pts(lx + (36 if lx < 400 else -36), 350, 8, 6, 12), (250, 176, 194), (236, 138, 162), 1.2)

    # ---- chalkboard A-frame + planters
    p.line((584, 548), (592, 500), 2.0, (126, 92, 76))
    p.line((650, 548), (642, 500), 2.0, (126, 92, 76))
    p.rrect(578, 498, 80, 56, 5, (96, 112, 108), (66, 80, 78), 1.9)
    p.rrect(582, 502, 72, 48, 3, (84, 98, 96), (62, 76, 74), 1.0)
    p.stroke([(592, 514), (606, 514)], 1.4, (250, 244, 232), closed=False, double=False)
    p.stroke([(592, 522), (628, 522)], 1.0, (250, 244, 232), closed=False, double=False)
    p.shape([(630, 538), (646, 538), (644, 530), (632, 530)], (255, 190, 204), (240, 150, 172), 0.9)
    p.ellipse(638, 526, 8, 5, (255, 238, 244), (246, 214, 224), 0.9)
    p.dot(638, 520, 2, (240, 100, 112))
    for px in (150, 690):
        p.soft_shadow(px, 556, 26, 5, 60)
        p.shape([(px - 18, 520), (px + 18, 520), (px + 14, 556), (px - 14, 556)], (240, 170, 150), (208, 124, 108), 1.6, hatch=34)
        p.rrect(px - 21, 514, 42, 10, 4, (248, 190, 170), (220, 144, 124), 1.5)
        for k, (dx, dy, r_) in enumerate(((0, -22, 22), (-14, -8, 16), (14, -8, 16), (0, -2, 16))):
            p.ellipse(px + dx, 508 + dy, r_, r_ * 0.9, (140, 192, 126), (96, 152, 100), 1.3)
        for dx, dy in ((-10, -26), (8, -18), (-2, -8), (14, -28)):
            p.ellipse(px + dx, 508 + dy, 4.4, 4.4, (255, 214, 224), (246, 170, 190), 0.9)

    # ---- bunting along the roof edge
    cols = ((250, 168, 188), (255, 232, 160), (200, 186, 232), (176, 212, 160))
    pts = [(112 + i * 6, 172 + 10 * math.sin(math.pi * i / 101.0)) for i in range(102)]
    p.stroke(pts, 1.1, (140, 108, 92), closed=False, double=False)
    for i in range(9):
        x, y = pts[int((i + 0.5) * 11)]
        c = cols[i % 4]
        p.shape([(x - 11, y), (x + 11, y), (x, y + 22)], c, _mix(c, (220, 120, 140), 0.35), 1.2)

    scene = p.done()
    s.blit(scene, (0, 0))
    # logo on the plaque
    try:
        logo = pygame.image.load(os.path.join(_DIR, "assets", "ui", "logo.png")).convert_alpha()
        lw = 196
        lh = int(logo.get_height() * lw / logo.get_width())
        s.blit(pygame.transform.smoothscale(logo, (lw, lh)), (410 - lw // 2, 207 - lh // 2))
    except Exception:
        pass
    # soft dusk dim
    dim = pygame.Surface((W, H), pygame.SRCALPHA)
    dim.fill((70, 40, 50, 46))
    s.blit(dim, (0, 0))
    return s.convert()


def scene(event):
    key = ("scene", "rain" if event == "rain" else "clear")
    if key not in _C:
        _C[key] = _patched(lambda: _scene(event), 2)
    return _C[key]


# ============================================================ UI pieces
def _panel_edge():
    p = Pen(W, H, seed=9)
    a = [(682, -4), (704, -4), (574, H + 4), (550, H + 4)]
    p.shape(a, (252, 178, 194), (232, 126, 150), 2.0, hatch=26)
    p.stroke([(693, 0), (562, H)], 0.0001, closed=False, double=False)
    n = 34
    for i in range(0, n, 2):                                # stitching
        t0, t1 = i / n, (i + 1) / n
        x0, y0 = 693 + (562 - 693) * t0, t0 * H
        x1, y1 = 693 + (562 - 693) * t1, t1 * H
        p.line((x0, y0), (x1, y1), 1.4, (255, 244, 232))
    return p.done().convert_alpha()


def panel_edge():
    if "edge" not in _C:
        _C["edge"] = _patched(_panel_edge, 2)
    return _C["edge"]


def _day_sign():
    w, h = 270, 100
    p = Pen(w, h, ox=0, oy=0, seed=12)
    p.soft_shadow(w / 2, h - 10, w / 2 - 20, 8, 90)
    for x in (52, 218):                                      # strings it hangs from
        p.line((x, 0), (x, 14), 1.5, (140, 108, 92))
    p.rrect(14, 12, 242, 72, 14, (224, 120, 144), (196, 84, 114), 2.0)
    p.rrect(20, 18, 230, 60, 11, (255, 250, 238), (250, 236, 214), 1.6, hatch=16)
    for k in range(0, 200, 14):                              # stitched edge
        p.line((32 + k, 24), (38 + k, 24), 1.1, (240, 150, 170))
        p.line((32 + k, 72), (38 + k, 72), 1.1, (240, 150, 170))
    p.dot(30, 48, 2.4, (240, 150, 170))
    p.dot(240, 48, 2.4, (240, 150, 170))
    return p.done().convert_alpha()


def day_sign():
    if "day" not in _C:
        _C["day"] = _patched(_day_sign, 2)
    return _C["day"]


def _box(w, h):
    pad = 40
    p = Pen(w + pad * 2, h + pad * 2, ox=-pad, oy=-pad, seed=13)
    pts = [(10, 0), (w + 10, -6), (w - 4, h), (-4, h - 4)]
    p.soft_shadow(w / 2 + 4, h + 8, w / 2 + 4, 12, 110)
    for off, c1, c2 in ((11, (226, 160, 170), (206, 126, 144)), (6, (255, 238, 232), (244, 218, 214))):
        p.shape([(x, y + off) for x, y in pts], c1, c2, 1.6)
    p.shape(pts, (255, 252, 242), (252, 238, 216), 2.0, hatch=14)
    p.stroke(pts, 3.0, (240, 140, 156), closed=True, double=False)
    # stitched inner line
    ins = [(24, 12), (w - 2, 7), (w - 14, h - 12), (10, h - 14)]
    for i in range(4):
        a, b = ins[i], ins[(i + 1) % 4]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        k = int(d / 12)
        for j in range(k):
            t0, t1 = j / k, (j + 0.55) / k
            p.line((a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                   (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1), 1.1, (246, 176, 190))
    return p.done().convert_alpha(), pad


def box(w, h):
    key = ("box", w, h)
    if key not in _C:
        _C[key] = _patched(lambda: _box(w, h), 2)
    return _C[key]


def _tag(tw, col):
    h = 38
    pad = 24
    p = Pen(tw + 2 * pad, h + 2 * pad, ox=-pad, oy=-pad + 4, seed=14)
    dark = _mix(col, (60, 30, 40), 0.35)
    p.shape([(14, 6), (tw + 14, 6), (tw, h + 6), (0, h + 6)], dark, dark, 1.4)               # underside
    p.shape([(14, 0), (tw + 14, 0), (tw, h), (0, h)], _mix(col, (255, 255, 255), 0.16), col, 1.8, hatch=24)
    p.line((20, 5), (tw + 8, 5), 1.2, _mix(col, (255, 255, 255), 0.6))
    p.shape([(0, h), (-10, h - 8), (-10, h + 4), (0, h + 8)], dark, dark, 1.2)             # folded tail
    return p.done().convert_alpha(), pad


def tag(tw, col):
    key = ("tag", tw, col)
    if key not in _C:
        _C[key] = _patched(lambda: _tag(tw, col), 2)
    return _C[key]


def _strip(w, h, sel):
    pad = 24
    p = Pen(w + 2 * pad, h + 2 * pad, ox=-pad, oy=-pad, seed=15 + sel)
    pts = [(0, 4), (w, 0), (w - 6, h - 4), (-8, h - 6)]
    p.soft_shadow(w / 2, h + 5, w / 2, 8, 90)
    if sel:
        p.shape([(x, y + 7) for x, y in pts], (214, 110, 134), (190, 80, 108), 1.6)
        p.shape(pts, (252, 186, 202), (238, 146, 168), 2.0, hatch=22)
        inner = [(10, 9), (w - 8, 5), (w - 12, h - 9), (0, h - 10)]
        p.shape(inner, (255, 252, 246), (252, 238, 224), 1.4)
    else:
        p.shape([(x, y + 6) for x, y in pts], (96, 66, 70), (80, 52, 58), 1.4)
        p.shape(pts, (178, 130, 126), (150, 102, 104), 1.6, hatch=34)
        p.line((10, 8), (w - 10, 5), 1.0, (212, 172, 164))
    return p.done().convert_alpha(), pad


def strip(w, h, sel):
    key = ("strip", w, h, bool(sel))
    if key not in _C:
        _C[key] = _patched(lambda: _strip(w, h, sel), 2)
    return _C[key]


def _arrow():
    p = Pen(34, 30, seed=16)
    p.shape([(5, 6), (29, 6), (17, 24)], (240, 120, 142), (214, 90, 118), 1.6)
    p.line((10, 9), (24, 9), 1.0, (255, 214, 224))
    return p.done().convert_alpha()


def arrow():
    if "arrow" not in _C:
        _C["arrow"] = _patched(_arrow, 3)
    return _C["arrow"]


# ============================================================ living touches
def _soft(radius, col, peak):
    key = ("soft", radius, col, peak)
    if key not in _C:
        s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        for i in range(12):
            k = 1 - i / 12.0
            pygame.draw.circle(s, col + (int(peak * (1 - k) ** 1.5 + 2),), (radius, radius), max(1, int(radius * k)))
        _C[key] = s.convert_alpha()
    return _C[key]


_LIGHTS = [(124 + i * 29, 292 + 6 * math.sin(i * 1.3)) for i in range(21)]
_BULB_COLS = ((255, 226, 150), (255, 176, 196), (200, 232, 190), (214, 200, 244))


def draw_fx(canvas, t, event):
    """Twinkling awning lights, window glow, chimney smoke, drifting petals / rain."""
    # window + lantern glow, breathing a little
    pulse = 0.85 + 0.15 * math.sin(t * 1.6)
    for wx in (225, 595):
        g = _soft(92, (255, 226, 150), int(70 * pulse))
        canvas.blit(g, (wx - 92, 404 - 92))
    for lx in (88, 732):
        canvas.blit(_soft(52, (255, 226, 150), int(110 * pulse)), (lx - 52, 296 - 52))
    for i, (x, y) in enumerate(_LIGHTS):
        if (int(t * 1.8) + i) % 3:
            canvas.blit(_soft(11, _BULB_COLS[i % 4], 150), (int(x) - 11, int(y) - 11))
        pygame.draw.circle(canvas, _BULB_COLS[i % 4], (int(x), int(y)), 3)
    # chimney smoke
    for k in range(5):
        u = ((t * 0.18) + k / 5.0) % 1.0
        x = 588 + math.sin(u * 5 + k) * 10 + u * 26
        y = 30 - u * 70
        a = int(120 * (1 - u))
        r = 8 + int(u * 14)
        canvas.blit(_soft(r, (255, 252, 246), a), (int(x) - r, int(y) - r))
    if event == "rain":
        rng = random.Random(3)
        for i in range(70):
            x = (rng.random() * (W + 80) + t * 120) % (W + 80) - 40
            y = (rng.random() * H + t * 520) % (H + 40) - 20
            pygame.draw.line(canvas, (232, 240, 255), (x, y), (x - 6, y + 16), 1)
    else:
        cols = ((255, 200, 214), (255, 236, 240), (255, 214, 200))
        for i in range(16):
            x = (i * 83 + t * (14 + i % 4 * 6) + math.sin(t + i) * 20) % (W + 40) - 20
            y = (i * 61 + t * (22 + i % 3 * 8)) % (H + 30) - 15
            pygame.draw.ellipse(canvas, cols[i % 3], (int(x), int(y), 9, 5))
