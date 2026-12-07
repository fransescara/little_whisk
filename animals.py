"""Animal customers (cat, bear, bunny) drawn in the same cute pencil style as the
cafe owner and the kitchen.  Each look is drawn once and cached, so drawing a
customer each frame is just one blit.

A look depends on: animal, shirt colour, mood (normal / happy / worried) and role
(birthday hat, food-critic beret).
"""
import math

import pygame

from kitchen import Pen, ell_pts, INK

W, H = 110, 132
OX, OY = -55, -80          # (0, 0) = the old anchor point of a customer

FUR = {
    "cat": dict(base=(236, 172, 104), dark=(208, 136, 76), muzzle=(255, 238, 216), inner=(246, 176, 188)),
    "bear": dict(base=(178, 128, 98), dark=(146, 100, 76), muzzle=(236, 206, 174), inner=(222, 172, 150)),
    "bunny": dict(base=(250, 246, 246), dark=(226, 218, 222), muzzle=(255, 255, 255), inner=(248, 180, 190)),
}
NOSE = (240, 140, 150)
BLUSH = (252, 168, 170)
PAW_SHOE = {"cat": (206, 128, 74), "bear": (140, 96, 72), "bunny": (232, 222, 226)}


def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _dk(c, k=0.82):
    return tuple(int(v * k) for v in c)


def _thick(pts, w):
    """Turn a centre-line into a polygon `w` wide (for tails)."""
    L, R = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(len(pts) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        k = w * (1.0 - 0.35 * i / max(1, len(pts) - 1)) / 2
        L.append((x + nx * k, y + ny * k))
        R.append((x - nx * k, y - ny * k))
    return L + R[::-1]


def _style(shirt):
    return sum(shirt) % 4


# ----------------------------------------------------------------------- parts
def _tail(p, kind, f):
    if kind == "cat":
        pts = [(12, 34), (22, 36), (31, 28), (34, 16), (30, 8), (25, 10)]
        p.shape(_thick(pts, 7), f["base"], f["dark"], 1.3, hatch=36)
        p.ellipse(26, 9, 3.6, 3.6, f["dark"], None, 1.0)
    elif kind == "bunny":
        p.ellipse(19, 36, 6.6, 6.6, (255, 255, 255), (236, 226, 230), 1.3, hatch=26)
    else:
        p.ellipse(17, 35, 4.4, 4.4, f["base"], f["dark"], 1.2)


def _ears(p, kind, f, mood):
    if kind == "cat":
        for sx in (-1, 1):
            p.shape([(sx * 6, -22), (sx * 20, -41), (sx * 21, -14)], f["base"], f["dark"], 1.5, hatch=36)
            p.shape([(sx * 9.5, -22), (sx * 18, -34), (sx * 18, -18)], f["inner"], None, 1.0)
    elif kind == "bear":
        for sx in (-1, 1):
            p.ellipse(sx * 15, -23, 7.8, 7.8, f["base"], f["dark"], 1.5, hatch=36)
            p.ellipse(sx * 15, -23, 4.2, 4.2, f["inner"], None, 1.0)
    else:
        droop = mood == "worried"
        # left ear stands up, right ear flops over: more character
        p.ellipse(-9, -38, 5.8, 17, f["base"], f["dark"], 1.5, hatch=30)
        p.ellipse(-9, -38, 3.0, 13, f["inner"], None, 1.0)
        if droop:
            p.ellipse(-9, -38, 5.8, 17, f["base"], f["dark"], 1.5)
            p.ellipse(-9, -38, 3.0, 13, f["inner"], None, 1.0)
        p.shape([(6, -24), (10, -37), (17, -49), (23, -47), (22, -39), (16, -30), (14, -20)], f["base"], f["dark"], 1.5, hatch=30)
        p.shape([(10, -26), (13, -36), (18, -44), (19, -39), (15, -30)], f["inner"], None, 1.0)


def _body(p, kind, f, shirt, st):
    sh = (shirt, _dk(shirt, 0.86))
    paw = f["base"]
    for sx in (-1, 1):                                           # feet
        p.ellipse(sx * 8, 43, 7.8, 4.8, PAW_SHOE[kind], _dk(PAW_SHOE[kind], 0.85), 1.3)
    for sx in (-1, 1):                                           # arms
        p.ellipse(sx * 18.5, 14, 5.4, 8.2, sh[0], sh[1], 1.2)
        p.ellipse(sx * 20.4, 24, 4.2, 4.2, paw, f["dark"], 1.1)
    p.rrect(-15, 1, 30, 40, 12, sh[0], sh[1], 1.5, hatch=26)
    p.ellipse(0, 24, 8.5, 11, _mix(sh[0], (255, 255, 255), 0.22), None, 1.0)   # soft belly patch
    light = _mix(shirt, (255, 255, 255), 0.55)
    if st == 0:      # frilly collar + buttons
        for i in range(-3, 4):
            p.ellipse(i * 3.6, 2.5, 3.0, 2.6, (255, 253, 249), (236, 226, 220), 0.9)
        for yy in (16, 25):
            p.dot(0, yy, 1.5, light)
    elif st == 1:    # stripes
        for yy in (9, 16, 23, 30):
            p.line((-13.5, yy), (13.5, yy), 2.2, light)
    elif st == 2:    # cosy scarf
        sc = (252, 228, 150), (230, 196, 100)
        p.rrect(-13, -1, 26, 7, 3.5, sc[0], sc[1], 1.3, hatch=40)
        p.shape([(5, 4), (11, 4), (12, 17), (6, 17)], sc[0], sc[1], 1.2)
    else:            # hoodie pocket + strings
        p.rrect(-8, 26, 16, 9, 4, _mix(sh[0], (0, 0, 0), 0.08), sh[1], 1.1)
        p.line((-3, 3), (-3, 12), 1.0)
        p.line((3, 3), (3, 12), 1.0)
        p.dot(-3, 12.5, 1.2, light)
        p.dot(3, 12.5, 1.2, light)


def _head(p, kind, f):
    p.shape(ell_pts(0, -8, 19, 17.5), f["base"], f["dark"], 1.6, hatch=0)
    p.hatch(ell_pts(0, -8, 19, 17.5), 18, gap=5)
    if kind == "cat":                                            # tabby marks
        for sx in (-1, 1):
            for dx in (-4, 0, 4):
                p.line((sx * 0 + dx, -25), (dx * 0.8, -19.5), 1.4, f["dark"])
            for k in range(2):
                p.line((sx * 18.6, -10 + k * 4), (sx * 14.4, -9.6 + k * 4), 1.3, f["dark"])
    if kind == "bunny":                                          # fluffy cheeks
        for sx in (-1, 1):
            p.ellipse(sx * 14, -2, 6.2, 5.6, (255, 255, 255), (238, 230, 234), 1.0)


def _face(p, kind, f, mood):
    # muzzle
    if kind == "bear":
        p.ellipse(0, -2, 9.6, 7.6, f["muzzle"], _dk(f["muzzle"], 0.94), 1.2)
    elif kind == "cat":
        p.ellipse(0, -2.6, 8.2, 5.8, f["muzzle"], _dk(f["muzzle"], 0.95), 1.0)
    else:
        p.ellipse(0, -2.4, 6.4, 5.0, f["muzzle"], (240, 234, 236), 0.9)
    for sx in (-1, 1):
        ex = sx * 7.2
        if mood == "happy":
            p.stroke([(ex - 3.2, -8.4), (ex - 1.4, -11.6), (ex + 1.4, -11.6), (ex + 3.2, -8.4)], 1.6, double=False)
        else:
            p.ellipse(ex, -9.6, 2.7, 3.4, INK, None, 0.6)
            p.dot(ex + 1.0, -10.9, 1.2, (255, 255, 255))
            p.dot(ex - 0.8, -8.6, 0.6, (255, 255, 255))
        p.dot(sx * 13.0, -3.2, 3.0 if mood != "happy" else 3.6, BLUSH)
        if mood == "worried":
            p.line((ex - sx * 3.6, -15.2), (ex + sx * 2.6, -13.6), 1.3)
    # nose + mouth
    if kind == "bear":
        p.ellipse(0, -5.6, 3.4, 2.5, (96, 64, 56), None, 0.6)
        p.dot(-0.8, -6.3, 0.8, (200, 170, 160))
        ny = -3
    elif kind == "cat":
        p.shape([(-2.4, -6.4), (2.4, -6.4), (0, -3.6)], NOSE, (214, 110, 124), 0.9)
        ny = -3.4
    else:
        p.ellipse(0, -5.8, 2.2, 1.7, NOSE, None, 0.6)
        ny = -4.2
    if mood == "happy":
        p.shape([(-4.2, ny + 0.6), (4.2, ny + 0.6), (3, ny + 4.4), (0, ny + 5.6), (-3, ny + 4.4)], (122, 70, 70), None, 1.0)
        p.ellipse(0, ny + 4.2, 2.4, 1.3, (252, 150, 160), None, 0.4)
    elif mood == "worried":
        p.stroke([(-3.6, ny + 3.4), (-1.8, ny + 1.8), (0, ny + 3.2), (1.8, ny + 1.8), (3.6, ny + 3.4)], 1.1, double=False)
        p.shape([(15, -20), (13, -15.5), (17, -15.5)], (160, 214, 240), (110, 170, 210), 0.8)       # sweat drop
    else:
        if kind == "bunny":
            p.stroke([(0, -4), (0, -2.6)], 1.0, double=False)
            p.stroke([(-3.2, -1.6), (-1.6, -0.6), (0, -2.4), (1.6, -0.6), (3.2, -1.6)], 1.0, double=False)
            p.rrect(-1.8, -1.2, 3.6, 3.8, 1.2, (255, 255, 255), (232, 224, 224), 0.9)   # buck tooth
        else:
            p.stroke([(0, ny), (0, ny + 1.4)], 1.0, double=False)
            p.stroke([(-3.6, ny + 1.4), (-1.8, ny + 3.0), (0, ny + 1.4), (1.8, ny + 3.0), (3.6, ny + 1.4)], 1.1, double=False)
    if kind == "cat":                                            # whiskers
        for sx in (-1, 1):
            for dy, dyo in ((-3.6, -5.6), (-1.6, -1.6), (0.6, 2.4)):
                p.line((sx * 9.5, dy), (sx * 21, dyo), 0.9, (150, 118, 100))


def _role(p, kind, f, role):
    top = -23 if kind != "bunny" else -25
    if role == "birthday":
        hat = [(-9, top + 4), (9, top + 4), (0, top - 25)]
        p.shape(hat, (246, 150, 168), (224, 112, 134), 1.4, hatch=36)
        for (x, y) in ((-3, top - 3), (3.4, top - 10), (-1, top - 17)):
            p.dot(x, y, 1.9, (255, 250, 246))
        p.ellipse(0, top - 26, 4.4, 4.4, (252, 232, 160), (226, 190, 100), 1.1)
        p.line((-9, top + 4), (9, top + 4), 1.5, (255, 250, 246))
    elif role == "critic":
        p.ellipse(-3, top - 2, 17, 8, (140, 74, 66), (104, 52, 50), 1.5, hatch=40)
        p.dot(4, top - 8.5, 2.4, (104, 52, 50))
        for sx in (-1, 1):
            p.stroke(ell_pts(sx * 7.2, -9.6, 5.6, 5.4, 18), 1.5, (96, 66, 56), closed=True, double=False)
        p.line((-1.6, -9.8), (1.6, -9.8), 1.5, (96, 66, 56))


def _build(kind, shirt, mood, role):
    f = FUR[kind]
    p = Pen(W, H, OX, OY, seed=7 + len(kind) * 13 + sum(shirt) % 50)
    p.soft_shadow(0, 46, 25, 6, 70)
    _tail(p, kind, f)
    _ears(p, kind, f, mood)
    _body(p, kind, f, shirt, _style(shirt))
    _head(p, kind, f)
    _face(p, kind, f, mood)
    if role:
        _role(p, kind, f, role)
    return p.done().convert_alpha()


_cache = {}


def draw_animal(surf, cu, x, y):
    """Draw customer `cu` with its anchor at (x, y)."""
    kind, _col = cu["type"]
    if kind not in FUR:
        kind = "cat"
    state = cu.get("state")
    pat = max(0.0, cu.get("pat", 1.0))
    frac = pat / max(0.001, cu.get("maxpat", 1.0))
    if state == "eating":
        mood = "happy"
    elif state in ("wait", "ordered") and frac < 0.3:
        mood = "worried"
    else:
        mood = "normal"
    role = cu.get("role") if cu.get("role") in ("birthday", "critic") else None
    key = (kind, tuple(cu["shirt"]), mood, role)
    spr = _cache.get(key)
    if spr is None:
        spr = _cache[key] = _build(kind, tuple(cu["shirt"]), mood, role)
    surf.blit(spr, (int(x) + OX, int(y) + OY))
