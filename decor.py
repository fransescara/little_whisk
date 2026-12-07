"""Cafe decorations (Potted Plant, Pastel Rug, Cozy Lamp, Wall Art, String Lights,
Lucky Cat) drawn in the same soft pencil style as the kitchen, avatars and animals.

Every sprite is drawn ONCE at 3x with the kitchen's `Pen` and cached, so drawing the
decor each frame is just a few blits.  Three bits move: the lights twinkle, the lamp
glows, and the lucky cat waves.

    decor.draw_world(canvas, owned, seconds)    # in the cafe
    decor.preview(item_id, size)                # little picture for the shop
"""
import math

import pygame

from kitchen import Pen, ell_pts, rot_pts, rr_pts, INK

OUT = (112, 78, 62)
CREAM = (255, 248, 236)
CREAM2 = (246, 232, 214)
PINK = (250, 190, 202)
PINK2 = (236, 150, 168)
RED = (232, 98, 108)
RED2 = (200, 70, 88)
LEAF = (132, 184, 122)
LEAF2 = (92, 148, 98)
GOLD = (248, 214, 112)
GOLD2 = (222, 170, 76)
WOOD = (232, 196, 150)
WOOD2 = (204, 164, 120)
SAGE = (156, 185, 140)
LAV = (200, 185, 225)
BUTTER = (255, 232, 160)
BULBS = [(255, 214, 120), (250, 150, 170), (150, 205, 150), (186, 168, 232)]

_SPR = {}

# where things stand in the cafe (screen coordinates)
RUG_POS = (520, 205)              # top-left; the rug sits under the dining tables
PLANT_AT = (425, 208)             # bottom-centre
LAMP_AT = (345, 216)
ART_AT = (596, 76)                # top-left
LIGHTS_AT = (546, 64)
CAT_AT = (928, 212)

ORDER = ("rug", "plant", "lamp", "art", "lights", "statue")


def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _leaf(p, bx, by, ang_deg, ln, wd, c1, c2):
    """A leaf growing from (bx, by); ang_deg 0 = straight up."""
    th = math.radians(ang_deg)
    dx, dy = math.sin(th), -math.cos(th)
    cx, cy = bx + dx * ln / 2, by + dy * ln / 2
    ang = math.atan2(dy, dx)
    p.shape(rot_pts(cx, cy, ln / 2, wd, ang, 16), c1, c2, 1.2)
    p.line((bx, by), (bx + dx * ln * 0.86, by + dy * ln * 0.86), 0.8, _mix(c2, OUT, 0.35))


# ------------------------------------------------------------------ plant
def _plant():
    p = Pen(96, 100, seed=21)
    p.soft_shadow(48, 96, 26, 4, 70)
    # leaves, back to front
    leaves = [(-62, 38, 9), (62, 38, 9), (-34, 50, 10), (34, 50, 10), (-10, 54, 10), (14, 46, 9)]
    for i, (a, ln, wd) in enumerate(leaves):
        _leaf(p, 48 + a * 0.05, 62, a, ln, wd, LEAF if i % 2 == 0 else (150, 198, 132),
              LEAF2 if i % 2 == 0 else (108, 160, 104))
    # a little flower on a stem
    p.line((48, 62), (49, 22), 1.4, LEAF2)
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2
        p.ellipse(49 + math.cos(a) * 6, 20 + math.sin(a) * 6, 4.4, 4.4, (255, 226, 232), PINK, 1.0)
    p.ellipse(49, 20, 3.4, 3.4, GOLD, GOLD2, 0.9)
    # soil + pot with a sleepy smile
    p.ellipse(48, 63, 22, 4.5, (150, 104, 84), (120, 80, 64), 1.2)
    p.shape([(27, 66), (69, 66), (63, 94), (33, 94)], (244, 176, 156), (214, 128, 112), 1.5, hatch=40)
    p.rrect(23, 61, 50, 9, 4, (252, 196, 178), (226, 144, 124), 1.5)
    p.shape([(29, 76), (67, 76), (66, 80), (30, 80)], (255, 246, 236), (240, 224, 210), 1.0)   # cream stripe
    p.line((42, 85), (42, 87), 1.8, INK)
    p.line((54, 85), (54, 87), 1.8, INK)
    p.stroke([(45, 89), (48, 91), (51, 89)], 1.1, closed=False, double=False)
    p.dot(38, 89, 2.4, (250, 150, 160))
    p.dot(58, 89, 2.4, (250, 150, 160))
    return p.done()


# ------------------------------------------------------------------- lamp
def _lamp():
    p = Pen(64, 130, seed=22)
    p.soft_shadow(32, 124, 22, 4, 70)
    p.ellipse(32, 120, 17, 6, (252, 226, 214), (226, 190, 176), 1.4)
    p.rrect(29, 56, 6, 62, 3, GOLD, GOLD2, 1.2)
    p.ellipse(32, 92, 5, 5, GOLD, GOLD2, 1.1)
    # scalloped shade
    shade = [(21, 14), (43, 14), (60, 56), (4, 56)]
    p.shape(shade, (255, 242, 220), (250, 214, 186), 1.5, hatch=46)
    for i in range(5):                      # little scallops along the hem
        p.ellipse(9 + i * 11.5, 56, 6.2, 4.2, (255, 238, 218), (248, 206, 180), 1.1)
    p.shape([(8, 42), (56, 42), (58, 51), (6, 51)], PINK, PINK2, 1.0, hatch=0)
    for i in range(5):
        p.dot(14 + i * 9, 46.5, 1.5, (255, 250, 244))
    p.ellipse(32, 13, 11, 3.4, (255, 250, 236), (240, 226, 204), 1.2)
    p.line((32, 8), (32, 14), 1.4, GOLD2)
    p.dot(32, 7, 2.4, GOLD)
    return p.done()


def _glow(radius, col, peak):
    s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    steps = 14
    for i in range(steps):
        k = 1 - i / steps
        pygame.draw.circle(s, col + (int(peak * (1 - k) ** 1.4 + 2),), (radius, radius), max(1, int(radius * k)))
    return s


# -------------------------------------------------------------------- art
def _art():
    p = Pen(190, 62, seed=23)
    nail = (95, 2)
    p.dot(nail[0], nail[1], 2.6, GOLD2)

    def frame(x, y, w, h, c1, c2, back):
        p.line(nail, (x + 5, y), 0.9, (150, 118, 100))
        p.line(nail, (x + w - 5, y), 0.9, (150, 118, 100))
        p.rrect(x, y, w, h, 3, c1, c2, 1.5)
        p.rrect(x + 4, y + 4, w - 8, h - 8, 2, (255, 252, 244), (246, 238, 226), 1.0)
        p.rrect(x + 7, y + 7, w - 14, h - 14, 1, back, _mix(back, (255, 255, 255), 0.25), 0.8)
        return x + w / 2, y + h / 2

    # 1: strawberry
    cx, cy = frame(8, 14, 38, 46, PINK, PINK2, (255, 226, 230))
    p.shape([(cx - 8, cy - 4), (cx + 8, cy - 4), (cx + 5, cy + 8), (cx, cy + 12), (cx - 5, cy + 8)],
            (240, 96, 108), RED2, 1.2)
    for sx, sy in ((-3, 0), (3, 1), (0, 4), (-2, 7), (3, 6)):
        p.dot(cx + sx, cy + sy, 0.9, (255, 230, 150))
    for a in (-0.9, 0, 0.9):
        p.shape(rot_pts(cx + math.sin(a) * 4, cy - 5, 2, 4.2, a - math.pi / 2 + 0.0, 8), LEAF, LEAF2, 0.9)
    # 2: cupcake
    cx, cy = frame(58, 18, 56, 40, GOLD, GOLD2, (222, 238, 214))
    p.shape([(cx - 8, cy), (cx + 8, cy), (cx + 5.5, cy + 9), (cx - 5.5, cy + 9)], (252, 182, 192), (236, 146, 164), 1.0, hatch=50)
    p.ellipse(cx, cy - 1.5, 9, 4.6, (255, 250, 244), (240, 228, 220), 1.0)
    p.ellipse(cx, cy - 6, 6, 3.6, (255, 250, 244), (240, 228, 220), 1.0)
    p.dot(cx, cy - 10.5, 2.4, RED)
    # 3: whisk
    cx, cy = frame(126, 14, 38, 46, SAGE, (126, 158, 112), (236, 228, 248))
    p.rrect(cx - 2, cy + 3, 4, 11, 2, (246, 214, 150), (226, 180, 112), 1.0)
    for rx in (7.2, 4.4, 1.8):
        p.stroke(ell_pts(cx, cy - 4, rx, 10, 20), 1.0, (150, 130, 150), closed=True, double=False)
    p.rrect(cx - 4, cy + 3, 8, 3, 1, (210, 214, 226), (170, 176, 192), 0.9)
    return p.done()


# ----------------------------------------------------------------- lights
L_W, L_H, L_N, L_STEP = 408, 36, 6, 67
L_BULBS = []                 # (x, y) of every bulb centre inside the sprite
for _k in range(L_N):
    for _u in (0.25, 0.5, 0.75):
        _x = 4 + (_k + _u) * L_STEP
        _y = 4 + 11 * math.sin(math.pi * _u)
        L_BULBS.append((_x, _y + 8))


def _wire_y(x):
    k = min(L_N - 1, max(0, int((x - 4) // L_STEP)))
    u = (x - 4) / L_STEP - k
    return 4 + 11 * math.sin(math.pi * u)


def _lights(lit=True):
    p = Pen(L_W, L_H, seed=24)
    pts = [(4 + i * 3.0, _wire_y(4 + i * 3.0)) for i in range(int((L_W - 8) / 3.0))]
    p.stroke(pts, 1.1, (140, 108, 92), double=False)
    for k in range(L_N + 1):
        p.rrect(4 + k * L_STEP - 2, 1, 4, 7, 1.2, GOLD, GOLD2, 0.9)       # pegs
    for i, (x, y) in enumerate(L_BULBS):
        wy = y - 8
        c = BULBS[i % 4]
        p.line((x, wy), (x, wy + 3), 1.0, (140, 108, 92))
        p.rrect(x - 2, wy + 2, 4, 3.4, 1, (206, 196, 190), (170, 160, 156), 0.8)
        p.ellipse(x, wy + 9, 3.6, 5.2, _mix(c, (255, 255, 255), 0.45), c, 1.0)
        p.dot(x - 1.2, wy + 7.4, 0.9, (255, 255, 255))
    return p.done()


# ----------------------------------------------------------- lucky cat
def _statue(frame=0):
    p = Pen(76, 96, seed=25)
    p.soft_shadow(38, 92, 24, 4, 70)
    # little round stool with a pink cushion
    p.shape([(16, 68), (60, 68), (56, 90), (20, 90)], WOOD, WOOD2, 1.5, hatch=40)
    p.rrect(12, 62, 52, 10, 5, (252, 196, 208), (236, 156, 176), 1.5)
    p.line((20, 72), (18, 91), 1.2, WOOD2)
    p.line((56, 72), (58, 91), 1.2, WOOD2)
    # body
    p.ellipse(38, 52, 17, 14, (255, 252, 246), (236, 224, 214), 1.5, hatch=36)
    p.ellipse(27, 63, 6, 3.8, (255, 252, 246), (236, 224, 214), 1.2)
    p.ellipse(49, 63, 6, 3.8, (255, 252, 246), (236, 224, 214), 1.2)
    # coin held in the left paw
    p.ellipse(51, 52, 6, 8, GOLD, GOLD2, 1.3)
    p.stroke([(51, 47), (51, 57)], 0.8, closed=False, double=False)
    p.ellipse(51, 52, 3, 5, GOLD, (246, 200, 96), 0.7)
    # head
    for ex in (-1, 1):
        cx = 38 + ex * 12
        p.shape([(cx - 6, 30), (cx + 6, 30), (cx + ex * 3, 14)], (255, 252, 246), (236, 224, 214), 1.3)
        p.shape([(cx - 3.2, 28), (cx + 3.2, 28), (cx + ex * 1.6, 19)], (252, 186, 200), (240, 150, 172), 0.8)
    p.ellipse(38, 33, 17, 13, (255, 252, 246), (236, 224, 214), 1.5, hatch=30)
    # face
    for ex in (-1, 1):
        cx = 38 + ex * 7.5
        p.stroke([(cx - 3, 32), (cx, 29.4), (cx + 3, 32)], 1.2, closed=False, double=False)
        p.dot(cx + ex * 4, 36, 2.4, (252, 168, 176))
        for k in (-1, 0, 1):
            p.line((38 + ex * 11, 36 + k * 2.2), (38 + ex * 18, 35 + k * 3.4), 0.7, (150, 120, 104))
    p.ellipse(38, 35.4, 1.9, 1.5, (240, 128, 146), (226, 100, 124), 0.7)
    p.stroke([(34.5, 38), (36.3, 39.6), (38, 38.2), (39.7, 39.6), (41.5, 38)], 0.9, closed=False, double=False)
    # collar + bell
    p.shape([(26, 45), (50, 45), (48, 49.5), (28, 49.5)], RED, RED2, 1.2)
    p.ellipse(38, 52, 3.6, 3.6, GOLD, GOLD2, 1.1)
    p.line((36.4, 52), (39.6, 52), 0.7)
    # the waving paw (two poses)
    if frame == 0:
        arm = [(22, 52), (17, 46), (13, 38), (20, 36), (24, 44), (28, 52)]
        pc, pa = (16.5, 33), -0.35
    else:
        arm = [(22, 52), (15, 47), (8, 41), (14, 36), (22, 43), (28, 52)]
        pc, pa = (11, 36), -0.85
    p.shape(arm, (255, 252, 246), (240, 228, 218), 1.3)
    p.shape(rot_pts(pc[0], pc[1], 6, 5.4, pa, 14), (255, 252, 246), (238, 226, 216), 1.3)
    for k in (-1, 0, 1):
        p.dot(pc[0] + k * 2.6 * math.cos(pa), pc[1] + k * 2.6 * math.sin(pa) + 0.5, 1.0, (252, 168, 176))
    return p.done()


# -------------------------------------------------------------------- rug
def _rug():
    w, h = 430, 285
    p = Pen(w, h, seed=26)
    p.soft_shadow(w / 2, h / 2 + 4, w / 2 - 4, h / 2 - 8, 40)
    for side in (0, 1):                                     # fringe on the short ends
        for i in range(15):
            y = 24 + i * (h - 48) / 14.0
            x0, x1 = (4, 17) if side == 0 else (w - 4, w - 17)
            p.line((x0, y), (x1, y), 1.4, (250, 232, 214))
            p.line((x0, y + 0.6), (x1 - (x1 - x0) * 0.1, y + 0.6), 0.8, (214, 186, 168))
    p.rrect(14, 8, w - 28, h - 16, 26, (252, 214, 222), (246, 188, 204), 2.0, hatch=40)
    p.rrect(24, 18, w - 48, h - 36, 20, (255, 244, 238), (252, 230, 224), 1.2)
    # stitched border
    pts = rr_pts(31, 25, w - 62, h - 50, 15, 6)
    for i in range(0, len(pts) - 1, 2):
        p.line(pts[i], pts[i + 1], 1.0, (240, 160, 178))
    p.rrect(42, 36, w - 84, h - 72, 12, (252, 214, 222), (248, 196, 210), 1.3)
    # centre medallion: a big flower
    cx, cy = w / 2, h / 2
    for k in range(8):
        a = k * math.pi / 4
        p.ellipse(cx + math.cos(a) * 36, cy + math.sin(a) * 28, 18, 14, (255, 250, 244), (250, 226, 230), 1.2)
    p.ellipse(cx, cy, 20, 16, GOLD, GOLD2, 1.4, hatch=40)
    p.ellipse(cx, cy, 11, 8.5, (255, 238, 170), GOLD, 1.0)
    # little hearts and dots in a row each side
    for sx in (-1, 1):
        for j in range(3):
            x = cx + sx * (96 + j * 34)
            p.ellipse(x, cy, 9, 7.5, (255, 250, 244), (252, 232, 234), 1.0)
            p.dot(x, cy, 3, [PINK2, SAGE, LAV][j])
    for sy in (-1, 1):
        for j in range(5):
            x = cx + (j - 2) * 54
            y = cy + sy * 92
            p.ellipse(x, y, 7, 6, (255, 250, 244), (252, 232, 234), 0.9)
            p.dot(x, y, 2.4, [LAV, PINK2, SAGE, PINK2, LAV][j])
    return p.done()


# ------------------------------------------------------------------ cache
_BUILD = {
    "plant": _plant, "lamp": _lamp, "art": _art, "lights": _lights, "rug": _rug,
    "statue0": lambda: _statue(0), "statue1": lambda: _statue(1),
}


def sprite(name):
    if name not in _SPR:
        _SPR[name] = _BUILD[name]().convert_alpha()
    return _SPR[name]


def _glow_cached(radius, col, peak):
    key = ("glow", radius, col, peak)
    if key not in _SPR:
        _SPR[key] = _glow(radius, col, peak).convert_alpha()
    return _SPR[key]


# ------------------------------------------------------------- the cafe
def draw_world(canvas, owned, t):
    """Draw every decoration the player owns.  Call after the floor, before the tables."""
    if "rug" in owned:
        canvas.blit(sprite("rug"), RUG_POS)
    if "plant" in owned:
        s = sprite("plant")
        canvas.blit(s, (PLANT_AT[0] - s.get_width() // 2, PLANT_AT[1] - s.get_height() + 4))
    if "lamp" in owned:
        s = sprite("lamp")
        canvas.blit(_glow_cached(78, (255, 226, 150), 70),
                    (LAMP_AT[0] - 78, LAMP_AT[1] - 100 - 78 + 10))
        canvas.blit(s, (LAMP_AT[0] - s.get_width() // 2, LAMP_AT[1] - s.get_height() + 6))
    if "art" in owned:
        canvas.blit(sprite("art"), ART_AT)
    if "lights" in owned:
        canvas.blit(sprite("lights"), LIGHTS_AT)
        for i, (x, y) in enumerate(L_BULBS):
            if (int(t * 1.7) + i) % 3 != 0:
                g = _glow_cached(15, BULBS[i % 4], 120)
                canvas.blit(g, (LIGHTS_AT[0] + x - 15, LIGHTS_AT[1] + y + 3 - 15))
    if "statue" in owned:
        s = sprite("statue%d" % (int(t * 2.2) % 2))
        canvas.blit(s, (CAT_AT[0] - s.get_width() // 2, CAT_AT[1] - s.get_height() + 4))


# ------------------------------------------------------------- the shop
_PREV = {}


def preview(item, size=76):
    """A little tile showing what the decoration looks like (for the shop)."""
    key = (item, size)
    if key in _PREV:
        return _PREV[key]
    tile = pygame.Surface((size, size), pygame.SRCALPHA)
    wall = item in ("art", "lights")
    top = (255, 232, 228) if wall else (255, 244, 232)
    bot = (250, 214, 218) if wall else (240, 214, 170)
    cut = int(size * {"rug": 0.16, "art": 0.88, "lights": 0.88}.get(item, 0.62))
    for yy in range(size):                                  # wall colour above, floor colour below
        pygame.draw.line(tile, top if yy < cut else bot, (0, yy), (size, yy))
    pygame.draw.line(tile, (240, 190, 190), (0, cut), (size, cut), 2)
    mask = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, size, size), border_radius=14)
    tile.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)

    spr = sprite({"statue": "statue0"}.get(item, item))
    if item == "lights":                                    # one and a half lit scallops
        crop = pygame.Surface((104, L_H), pygame.SRCALPHA)
        crop.blit(spr, (0, 0))
        for i, (x, y) in enumerate(L_BULBS[:4]):
            crop.blit(_glow_cached(15, BULBS[i % 4], 120), (int(x - 15), int(y + 3 - 15)))
        spr = crop
    elif item == "art":                                     # the first two frames
        crop = pygame.Surface((118, 62), pygame.SRCALPHA)
        crop.blit(sprite("art"), (0, 0))
        spr = crop
    if item == "lamp":
        tile.blit(_glow_cached(30, (255, 226, 150), 90), (size // 2 - 30, int(size * 0.1)))
    if item == "rug":
        k = (size - 10) / spr.get_width()
    elif item in ("lights", "art"):
        k = (size - 8) / spr.get_width()
    else:
        k = min((size - 14) / spr.get_width(), (size - 10) / spr.get_height())
    sw, sh = max(1, int(spr.get_width() * k)), max(1, int(spr.get_height() * k))
    spr2 = pygame.transform.smoothscale(spr, (sw, sh))
    x = (size - sw) // 2
    if item == "rug":
        pos = (x, cut + (size - cut - sh) // 2)
    elif item in ("lights", "art"):
        pos = (x, max(4, (cut - sh) // 2 + (6 if item == "lights" else 2)))
    else:
        pos = (x, size - sh - 4)
    tile.blit(spr2, pos)
    pygame.draw.rect(tile, (232, 214, 196), (0, 0, size, size), 2, border_radius=14)
    _PREV[key] = tile
    return tile
