"""Pencil-style ingredient icons (flour, egg, milk ...), matching the dish art.

    ingredients.draw(canvas, name, cx, cy)  -> True if drawn
Each icon sits on a little white plate, 48x48, drawn once and cached.
"""
import math

import pygame

from kitchen import Pen, ell_pts, rot_pts
import dishes

_CACHE = {}
C = 24      # centre of the 48x48 icon


def _flour(p):
    p.shape([(C - 10, C - 8), (C + 10, C - 8), (C + 12, C + 13), (C - 12, C + 13)], (250, 242, 226), (232, 218, 196), 1.3, hatch=40)
    p.shape([(C - 8, C - 8), (C + 8, C - 8), (C + 6, C - 13), (C - 6, C - 13)], (236, 222, 200), (220, 202, 176), 1.1)
    p.line((C - 8, C - 9), (C + 8, C - 9), 1.6, (240, 130, 150))
    p.ellipse(C, C + 3, 6.4, 5.6, (255, 214, 224), (246, 170, 190), 1.0)
    p.line((C - 2.6, C + 3), (C + 2.6, C + 3), 1.0, (230, 120, 140))
    for x, y in ((C - 14, C + 14), (C + 13, C + 15), (C + 15, C - 4)):
        p.dot(x, y, 0.9, (255, 252, 246))


def _egg(p):
    p.ellipse(C, C + 1, 14, 11, (255, 252, 244), (240, 230, 214), 1.4)
    p.ellipse(C - 1, C + 1, 6.4, 5.8, (255, 214, 90), (246, 176, 50), 1.1)
    p.dot(C - 3, C - 1, 1.6, (255, 240, 180))


def _milk(p):
    p.shape([(C - 9, C - 4), (C + 9, C - 4), (C + 9, C + 14), (C - 9, C + 14)], (255, 255, 255), (232, 240, 250), 1.4)
    p.shape([(C - 9, C + 3), (C + 9, C + 3), (C + 9, C + 14), (C - 9, C + 14)], (176, 208, 244), (140, 182, 232), 0.01, ink=False)
    p.shape([(C - 9, C - 4), (C + 9, C - 4), (C + 6, C - 12), (C - 6, C - 12)], (255, 255, 255), (226, 234, 246), 1.3)
    p.shape([(C - 6, C - 12), (C + 6, C - 12), (C + 3, C - 15), (C - 3, C - 15)], (200, 220, 244), (170, 198, 236), 1.0)
    p.dot(C, C + 8, 2.2, (255, 255, 255))


def _bread(p):
    p.rrect(C - 14, C - 4, 28, 18, 6, (232, 178, 108), (206, 140, 76), 1.4)
    p.ellipse(C - 7, C - 4, 8, 7, (236, 184, 114), (212, 148, 82), 1.3)
    p.ellipse(C + 7, C - 4, 8, 7, (236, 184, 114), (212, 148, 82), 1.3)
    p.rrect(C - 12, C - 2, 24, 14, 5, (236, 184, 114), (214, 150, 84), 0.01)
    for x in (-8, 0, 8):
        p.line((C + x - 2, C - 5), (C + x + 2, C - 1), 0.9, (190, 126, 66))


def _cream(p):
    dishes.swirl(p, C, C + 12, 26, (255, 252, 250), (236, 224, 220), 3)
    p.dot(C, C - 5, 2.8, (232, 84, 100))


def _strawberry(p):
    dishes.berry(p, C, C - 2, 1.6)


def _lemon(p):
    p.shape(rot_pts(C, C, 15, 10.5, -0.35, 22), (255, 238, 110), (240, 204, 56), 1.4)
    p.shape([(C + 12, C - 8), (C + 17, C - 11), (C + 14, C - 4)], (255, 238, 110), (240, 204, 56), 1.1)
    p.shape([(C - 13, C + 4), (C - 17, C + 8), (C - 10, C + 8)], (255, 238, 110), (240, 204, 56), 1.1)
    p.dot(C - 5, C - 3, 2.2, (255, 252, 214))
    dishes.mint(p, C + 4, C - 11, 0.8, 0.3)


def _water(p):
    pts = [(C, C - 15), (C + 3, C - 8), (C + 9, C + 1), (C + 10, C + 7), (C + 6, C + 13), (C, C + 15),
           (C - 6, C + 13), (C - 10, C + 7), (C - 9, C + 1), (C - 3, C - 8)]
    p.shape(pts, (170, 214, 250), (100, 168, 232), 1.5)
    p.stroke([(C - 5, C + 3), (C - 5, C + 8), (C - 2, C + 11)], 1.4, (240, 250, 255), closed=False, double=False)


def _sugar(p):
    for dx, dy in ((-7, 5), (7, 5), (0, -6)):
        x, y = C + dx, C + dy
        p.shape([(x - 6, y - 3), (x + 6, y - 3), (x + 9, y - 7), (x - 3, y - 7)], (255, 255, 255), (236, 232, 244), 1.0)
        p.rrect(x - 6, y - 3, 12, 11, 2, (255, 255, 255), (226, 222, 238), 1.2)
        p.dot(x - 2, y + 1, 0.9, (214, 208, 234))


def _butter(p):
    p.shape([(C - 13, C - 2), (C - 7, C - 9), (C + 13, C - 9), (C + 7, C - 2)], (255, 246, 180), (252, 232, 130), 1.2)
    p.shape([(C + 7, C - 2), (C + 13, C - 9), (C + 13, C + 6), (C + 7, C + 12)], (240, 206, 96), (226, 184, 70), 1.2, hatch=60)
    p.rrect(C - 13, C - 2, 20, 14, 2, (255, 238, 150), (250, 218, 108), 1.3)
    p.line((C - 9, C + 2), (C - 2, C + 2), 1.1, (255, 252, 224))


def _noodles(p):
    p.ellipse(C, C + 2, 15, 11, (255, 234, 164), (240, 204, 118), 1.4)
    for k in range(3):
        pts = ell_pts(C, C + 2, 12 - k * 3.6, 8 - k * 2.4, 18)
        p.stroke(pts[1:12], 0.9, (222, 178, 96), closed=False, double=False)
    p.ellipse(C, C - 2, 6, 3.6, (240, 100, 88), (210, 70, 70), 1.0)


def _tomato(p):
    p.ellipse(C, C + 2, 13, 12, (246, 100, 90), (214, 66, 66), 1.5)
    p.dot(C - 5, C - 2, 2.4, (255, 190, 184))
    for a in (-2.5, -1.3, -0.6, 0, 0.6, 1.3, 2.5):
        p.shape(rot_pts(C + math.sin(a) * 4, C - 9, 1.8, 4.8, a - math.pi / 2, 8), (126, 180, 116), (88, 144, 94), 0.8)
    p.line((C, C - 10), (C + 1, C - 15), 1.2, (96, 128, 70))


_ICONS = {
    "flour": _flour, "egg": _egg, "milk": _milk, "bread": _bread, "cream": _cream, "strawberry": _strawberry,
    "lemon": _lemon, "water": _water, "sugar": _sugar, "butter": _butter, "noodles": _noodles, "tomato": _tomato,
}


def _build(key):
    p = Pen(48, 48, seed=sum(map(ord, key)))
    p.soft_shadow(C, C + 18, 16, 3, 50)
    p.ellipse(C, C, 21, 21, (255, 255, 255), (250, 244, 238), 1.4)
    _ICONS[key](p)
    return p.done().convert_alpha()


def has(name):
    return name.lower() in _ICONS


def draw(canvas, name, cx, cy):
    key = name.lower()
    if key not in _ICONS:
        return False
    if key not in _CACHE:
        _CACHE[key] = _build(key)
    canvas.blit(_CACHE[key], (int(cx) - C, int(cy) - C))
    return True
