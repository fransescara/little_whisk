"""Dish art for Little Whisk, drawn in the same cute pencil style as the cafe.

Each dish is drawn once (big, with the kitchen's `Pen`) as a plated sprite and as a
food-only sprite, then scaled and cached per size, so drawing a dish is one blit.

    dishes.draw_plated(canvas, name, x, y, r)   # plate + food (orders, tickets, book)
    dishes.draw_food(canvas, name, x, y, r)     # food only (also used for locked silhouettes)

(x, y) is the plate centre and r the plate radius, exactly like the old circle plates.
"""
import math

import pygame

import kitchen
from kitchen import Pen, ell_pts, rot_pts

D = 100                       # design size of a sprite (units)
CX, CY = 50, 58               # plate centre in the design
PR_X, PR_Y = 44, 37           # plate radii in the design
BUILD_S = 4                   # supersampling used to build the big sprite

CREAM = (255, 250, 244)
CREAM2 = (240, 228, 216)
RED = (240, 100, 112)
RED2 = (204, 66, 84)
GREEN = (126, 180, 116)
GREEN2 = (88, 144, 94)
BUTTER = (255, 238, 150)
BUTTER2 = (246, 210, 100)
PINK = (252, 190, 204)
PINK2 = (238, 148, 170)
SYRUP = (206, 118, 52)
SYRUP2 = (160, 80, 36)
GOLD = (250, 208, 128)
GOLD2 = (222, 158, 80)
GLASS = (226, 240, 248)
GLASS2 = (196, 218, 232)


# ------------------------------------------------------------- bits & pieces
def berry(p, x, y, s=1.0, leaf=True):
    pts = [(x - 6.4 * s, y - 4.6 * s), (x + 6.4 * s, y - 4.6 * s), (x + 4.6 * s, y + 3.4 * s),
           (x, y + 8.4 * s), (x - 4.6 * s, y + 3.4 * s)]
    p.shape(pts, RED, RED2, 1.1)
    for dx, dy in ((-2.6, -1), (2.6, -1), (0, 1.8), (-1.8, 4.2), (1.8, 4.2)):
        p.dot(x + dx * s, y + dy * s, 0.7 * s, (255, 232, 160))
    if leaf:
        for a in (-0.9, 0.0, 0.9):
            p.shape(rot_pts(x + math.sin(a) * 3.2 * s, y - 5.2 * s, 1.8 * s, 3.4 * s, a - math.pi / 2, 8),
                    GREEN, GREEN2, 0.8)


def sliced_berry(p, x, y, s=1.0):
    pts = [(x - 6 * s, y - 4 * s), (x + 6 * s, y - 4 * s), (x + 4.4 * s, y + 3 * s),
           (x, y + 7.6 * s), (x - 4.4 * s, y + 3 * s)]
    p.shape(pts, RED, RED2, 1.1)
    p.shape([(x - 3.2 * s, y - 2 * s), (x + 3.2 * s, y - 2 * s), (x + 2 * s, y + 2 * s),
             (x, y + 4 * s), (x - 2 * s, y + 2 * s)], (255, 214, 214), (252, 180, 188), 0.6, ink=False)


def mint(p, x, y, s=1.0, rot=0.0):
    for a in (-0.6, 0.6):
        p.shape(rot_pts(x + math.sin(a) * 3 * s, y, 3 * s, 6 * s, a + rot - math.pi / 2, 10), GREEN, GREEN2, 0.9)


def swirl(p, x, y, w, col1, col2, tiers=3):
    """Piped cream / frosting swirl, base centre (x, y) and base width w."""
    for i in range(tiers):
        k = 1 - i * 0.26
        yy = y - i * w * 0.2
        p.ellipse(x, yy, w * k / 2, w * 0.2 * k + 1, col1, col2, 1.2)
    top = y - tiers * w * 0.2
    p.shape([(x - w * 0.09, top + w * 0.1), (x + w * 0.09, top + w * 0.1), (x + w * 0.02, top - w * 0.1)], col1, col2, 1.1)


def blob_drip(p, x, y, w, drips, col1, col2):
    """Syrup poured over something: a puddle with dripping tongues."""
    p.ellipse(x, y, w / 2, w * 0.22, col1, col2, 1.2)
    for dx, ln in drips:
        p.rrect(x + dx - 2.2, y, 4.4, ln, 2.2, col1, col2, 1.0)


# --------------------------------------------------------------------- dishes
def _pancakes(p):
    for i, y in enumerate((68, 56, 44)):
        p.rrect(22, y - 7, 56, 15, 7, (252, 214, 140), (226, 164, 84), 1.5, hatch=30)
        p.ellipse(50, y - 6, 28, 7, (255, 226, 160), (240, 190, 112), 1.3)
    blob_drip(p, 50, 37, 40, ((-14, 14), (-3, 22), (9, 12), (16, 18)), SYRUP, SYRUP2)
    p.rrect(42, 27, 17, 10, 3, BUTTER, BUTTER2, 1.3)
    p.line((44, 30), (52, 29), 0.8, (255, 252, 214))
    berry(p, 74, 74, 0.9)
    p.dot(25, 76, 3.3, (110, 120, 190))
    p.dot(30, 79, 3.3, (96, 106, 176))
    p.dot(24.4, 75.2, 1, (170, 178, 230))


def _toast(p):
    # bread slice: crust (with a soft domed top), then the soft inside
    p.rrect(22, 40, 56, 40, 10, (214, 158, 96), (190, 126, 70), 1.5)
    p.ellipse(35, 41, 15, 10, (214, 158, 96), (200, 140, 80), 1.5)
    p.ellipse(65, 41, 15, 10, (214, 158, 96), (200, 140, 80), 1.5)
    p.rrect(22, 40, 56, 40, 10, (214, 158, 96), (190, 126, 70), 1.0)
    p.rrect(27, 41, 46, 33, 8, (255, 234, 180), (248, 208, 140), 0.8)
    swirl(p, 44, 66, 30, CREAM, (238, 226, 216), 2)
    for x, y, s_ in ((60, 54, 0.95), (36, 52, 0.85), (66, 68, 0.85)):
        sliced_berry(p, x, y, s_)
    mint(p, 52, 46, 0.9, 0.2)
    for x, y in ((30, 66), (74, 58), (52, 74)):
        p.dot(x, y, 1.2, (252, 224, 130))


def _lemonade(p):
    # glass
    glass = [(30, 26), (70, 26), (65, 86), (35, 86)]
    p.shape(glass, GLASS, GLASS2, 1.5)
    liquid = [(31.4, 36), (68.6, 36), (64.2, 84), (35.8, 84)]
    p.shape(liquid, (255, 246, 168), (250, 214, 84), 0.1, ink=False)
    p.ellipse(50, 36, 18.6, 4.2, (255, 250, 200), (250, 230, 130), 1.0)
    # ice and bubbles
    p.rrect(37, 46, 13, 13, 3, (240, 250, 254), (212, 234, 244), 1.0)
    p.rrect(51, 56, 12, 12, 3, (240, 250, 254), (212, 234, 244), 1.0)
    for x, y, r in ((42, 70, 1.8), (58, 46, 1.5), (46, 78, 1.3), (60, 76, 1.8)):
        p.stroke(ell_pts(x, y, r, r, 10), 0.8, (255, 252, 226), closed=True, double=False)
    p.line((36, 32), (39, 78), 1.4, (255, 255, 255))
    p.stroke(glass, 1.5, closed=True)
    # pink striped straw
    p.shape([(53, 40), (57, 40), (66, 8), (62, 7)], PINK, PINK2, 1.2)
    p.line((55, 36), (63, 10), 0.9, (255, 240, 244))
    # lemon wheel on the rim
    cx, cy = 71, 30
    p.ellipse(cx, cy, 13, 13, (252, 232, 90), (240, 200, 50), 1.4)
    p.ellipse(cx, cy, 10, 10, (255, 244, 170), (252, 228, 110), 0.8)
    for k in range(8):
        a = k * math.pi / 4
        p.line((cx + math.cos(a) * 1.5, cy + math.sin(a) * 1.5), (cx + math.cos(a) * 9.4, cy + math.sin(a) * 9.4), 0.8, (236, 196, 60))
    mint(p, 33, 25, 0.9, -0.4)


def _waffles(p):
    p.rrect(22, 36, 56, 44, 9, (252, 214, 140), (226, 164, 84), 1.6, hatch=30)
    for i in range(4):                       # waffle pockets
        for j in range(3):
            p.rrect(26 + i * 12.8, 40 + j * 12.8, 10, 10, 2.6, (232, 176, 94), (214, 150, 70), 0.0, hatch=0)
            p.rrect(26 + i * 12.8, 40 + j * 12.8, 10, 4.4, 2, (244, 196, 116), (236, 184, 100), 0.0)
    blob_drip(p, 56, 42, 36, ((-10, 12), (2, 20), (14, 10)), SYRUP, SYRUP2)
    p.rrect(32, 50, 17, 11, 3, BUTTER, BUTTER2, 1.3)
    p.line((35, 53), (44, 52), 0.8, (255, 252, 214))
    berry(p, 68, 70, 1.0)
    for x, y in ((28, 74), (40, 77), (60, 77), (72, 52), (30, 42)):       # powdered sugar
        p.dot(x, y, 1.1, (255, 255, 255))


def _cupcake(p):
    wrap = [(29, 62), (71, 62), (65, 90), (35, 90)]
    p.shape(wrap, (226, 198, 242), (188, 154, 214), 1.5, hatch=40)
    for t in (-12, -4, 4, 12):
        p.line((50 + t * 1.15, 63), (50 + t * 0.85, 89), 0.9, (150, 118, 176))
    swirl(p, 50, 62, 46, (255, 206, 220), (240, 160, 184), 3)
    for x, y, c in ((40, 56, (252, 224, 120)), (58, 52, (160, 200, 150)), (48, 46, (200, 186, 230)),
                    (63, 60, (252, 224, 120)), (38, 49, (255, 255, 255)), (52, 38, (160, 200, 150))):
        p.rrect(x - 2.4, y - 0.9, 4.8, 1.8, 0.9, c, c, 0.0)
    p.ellipse(50, 24, 5.4, 5.4, RED, RED2, 1.3)
    p.dot(48.4, 22.4, 1.2, (255, 220, 224))
    p.line((50, 19), (54, 12), 1.1, (120, 150, 90))


def _hot_choc(p):
    # steam
    for x in (42, 54):
        p.stroke([(x, 30), (x + 3, 24), (x - 1, 18), (x + 3, 12)], 1.3, (190, 180, 190), closed=False, double=False)
    # mug + handle
    p.stroke(ell_pts(74, 60, 9, 11, 20), 4.6, (238, 170, 190), closed=True, double=False)
    p.stroke(ell_pts(74, 60, 10.6, 12.6, 20), 1.1, closed=True, double=False)
    p.rrect(25, 44, 50, 42, 11, (255, 222, 230), (240, 170, 192), 1.6, hatch=34)
    p.shape([(25, 62), (75, 62), (75, 70), (25, 70)], (255, 250, 244), (246, 234, 226), 0.0)
    # tiny heart on the mug
    p.shape([(46, 64), (50, 61), (54, 64), (50, 70)], RED, RED2, 0.9)
    # cocoa + cream + marshmallows
    p.ellipse(50, 44, 25, 7, (150, 94, 70), (112, 66, 50), 1.4)
    swirl(p, 50, 46, 34, CREAM, (240, 228, 218), 2)
    p.rrect(32, 36, 9, 9, 2.4, (255, 252, 250), (244, 232, 232), 1.0)
    p.rrect(60, 38, 9, 9, 2.4, (255, 220, 228), (248, 190, 206), 1.0)
    p.line((57, 28), (69, 42), 2.4, (150, 90, 60))        # cinnamon stick
    p.line((57, 28), (69, 42), 1.0, (190, 126, 86))


def _parfait(p):
    glass = [(31, 24), (69, 24), (62, 78), (38, 78)]
    p.shape(glass, GLASS, GLASS2, 1.4)
    layers = [
        ([(32, 40), (68, 40), (66.4, 52), (33.6, 52)], (255, 250, 246), (246, 236, 232)),
        ([(33.6, 52), (66.4, 52), (65, 62), (35, 62)], (244, 108, 126), (214, 74, 94)),
        ([(35, 62), (65, 62), (63.4, 71), (36.6, 71)], (255, 248, 244), (246, 236, 232)),
        ([(36.6, 71), (63.4, 71), (62, 78), (38, 78)], (252, 184, 204), (240, 150, 178)),
    ]
    for pts, c1, c2 in layers:
        p.shape(pts, c1, c2, 0.1, ink=False)
    for x, y in ((42, 57), (53, 59), (60, 56), (47, 46), (58, 45)):
        p.dot(x, y, 1.2, (255, 214, 214) if y > 50 else (252, 224, 150))
    p.line((36, 30), (40, 72), 1.3, (255, 255, 255))
    p.stroke(glass, 1.5, closed=True)
    p.ellipse(50, 24, 19, 4.4, (255, 252, 250), (240, 232, 232), 1.2)
    p.shape([(46, 80), (54, 80), (56, 88), (44, 88)], GLASS, GLASS2, 1.2)
    p.ellipse(50, 90, 17, 4.4, GLASS, GLASS2, 1.3)
    swirl(p, 50, 26, 28, CREAM, (240, 228, 218), 2)
    berry(p, 50, 6, 0.95)
    # wafer stick
    p.shape([(60, 28), (65, 28), (80, 4), (75, 2)], (246, 214, 150), (222, 176, 98), 1.1)
    mint(p, 36, 18, 0.9, -0.3)


def _pasta(p):
    p.ellipse(50, 58, 30, 21, (255, 234, 164), (240, 200, 110), 1.5, hatch=30)
    for k in range(4):
        pts = ell_pts(50, 58, 25 - k * 5.4, 16 - k * 3.4, 22)
        p.stroke(pts[1:15], 1.0, (224, 178, 96), closed=False, double=False)
    p.ellipse(50, 50, 20, 11, (240, 100, 88), (206, 64, 66), 1.4, hatch=36)
    for x, y in ((42, 48), (58, 51)):
        p.ellipse(x, y, 6.2, 5.6, (180, 112, 82), (140, 80, 60), 1.2)
        p.dot(x - 1.8, y - 1.8, 1.2, (214, 156, 122))
    for a in (-0.5, 0.5):
        p.shape(rot_pts(52 + a * 8, 42, 3.4, 7.2, a + 0.4 - math.pi / 2, 10), GREEN, GREEN2, 1.0)
    for x, y in ((46, 55), (56, 46), (62, 54), (40, 52)):
        p.dot(x, y, 1.1, (255, 246, 214))
    # fork
    p.rrect(79, 54, 4, 26, 2, (216, 220, 230), (170, 176, 192), 1.0)
    for dx in (-2.4, 0, 2.4):
        p.line((81 + dx, 54), (81 + dx, 44), 1.0, (170, 176, 192))
    p.rrect(77.4, 50, 7.2, 5, 2, (216, 220, 230), (170, 176, 192), 1.0)


_FOOD = {
    "Pancakes": _pancakes, "Strawberry Toast": _toast, "Lemonade": _lemonade, "Waffles": _waffles,
    "Cupcake": _cupcake, "Hot Chocolate": _hot_choc, "Fruit Parfait": _parfait, "Pasta": _pasta,
}


def _plate(p):
    p.soft_shadow(CX, CY + 7, PR_X, 10, 80)
    p.ellipse(CX, CY, PR_X, PR_Y, (255, 252, 248), (234, 226, 220), 1.7)
    p.ellipse(CX, CY - 1, PR_X - 8, PR_Y - 7, (255, 250, 246), (246, 238, 232), 1.0)
    p.stroke(ell_pts(CX, CY - 1, PR_X - 4, PR_Y - 3.6, 48), 0.9, (246, 196, 208), closed=True, double=False)


# ---------------------------------------------------------------------- cache
_BIG = {}
_SCALED = {}
_SIL_PAD = 10                # extra room (design units) so tall dishes are not clipped


def has(name):
    return name in _FOOD


def _big(name, plated):
    key = (name, plated)
    if key not in _BIG:
        old = kitchen.S
        kitchen.S = BUILD_S
        try:
            p = Pen(D, D, seed=sum(map(ord, name)))
            if plated:
                _plate(p)
            _FOOD[name](p)
            _BIG[key] = p.s
        finally:
            kitchen.S = old
    return _BIG[key]


def _sprite(name, r, plated):
    key = (name, r, plated)
    if key not in _SCALED:
        k = r / float(PR_X)
        size = max(2, int(round(D * k)))
        _SCALED[key] = pygame.transform.smoothscale(_big(name, plated), (size, size)).convert_alpha()
    return _SCALED[key]


def _blit(canvas, name, x, y, r, plated):
    r = max(2, int(r))
    s = _sprite(name, r, plated)
    k = r / float(PR_X)
    canvas.blit(s, (int(round(x - CX * k)), int(round(y - CY * k))))


def draw_plated(canvas, name, x, y, r):
    """Plate + food.  False if there is no art for this dish."""
    if name not in _FOOD:
        return False
    _blit(canvas, name, x, y, r, True)
    return True


def draw_food(canvas, name, x, y, r):
    if name not in _FOOD:
        return False
    _blit(canvas, name, x, y, r, False)
    return True
