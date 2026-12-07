"""The Recipe Book as a real, chunky pencil-drawn book (cloth cover, stacked pages that
curve into the spine, a ribbon bookmark).  Drawn once and cached as a single picture.

    book.surface()  ->  960x640 picture to blit at (0, 0)

The page rectangles match what screens/play.py lays its content on:
    LEFT  = (72, 66, 404, 516)      RIGHT = (484, 66, 404, 516)
"""
import pygame

import kitchen
from kitchen import Pen

COVER = (50, 36, 860, 570)
LEFT = (72, 66, 404, 516)
RIGHT = (484, 66, 404, 516)

_CACHE = {}


def _shade_gutter(surf):
    """Pages bend down into the spine: soft shadow near the middle, a crease line, faint grid."""
    over = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
    y0, y1 = LEFT[1] + 6, LEFT[1] + LEFT[3] - 6
    mid_l, mid_r = LEFT[0] + LEFT[2], RIGHT[0]
    for d in range(60):
        a = int(88 * (1 - d / 60.0) ** 2)
        pygame.draw.line(over, (150, 100, 84, a), (mid_l - d, y0), (mid_l - d, y1))
        pygame.draw.line(over, (150, 100, 84, a), (mid_r + d, y0), (mid_r + d, y1))
    for pg in (LEFT, RIGHT):
        # soft edge shading so each page looks slightly domed
        for d in range(10):
            a = int(34 * (1 - d / 10.0))
            x = pg[0] + d if pg is LEFT else pg[0] + pg[2] - d
            pygame.draw.line(over, (150, 100, 84, a), (x, pg[1] + 14), (x, pg[1] + pg[3] - 14))
        for gx in range(pg[0] + 20, pg[0] + pg[2] - 10, 30):
            pygame.draw.line(over, (232, 214, 190, 90), (gx, pg[1] + 18), (gx, pg[1] + pg[3] - 18), 1)
        for gy in range(pg[1] + 20, pg[1] + pg[3] - 10, 30):
            pygame.draw.line(over, (232, 214, 190, 90), (pg[0] + 18, gy), (pg[0] + pg[2] - 18, gy), 1)
    surf.blit(over, (0, 0))
    # the crease itself
    pygame.draw.line(surf, (122, 84, 70), (mid_l + 3, y0 - 2), (mid_l + 3, y1 + 2), 3)
    pygame.draw.line(surf, (190, 150, 130), (mid_l + 6, y0), (mid_l + 6, y1), 1)


def _build():
    old = kitchen.S
    kitchen.S = 2
    try:
        p = Pen(960, 640, seed=77)
        p.soft_shadow(480, 618, 440, 12, 95)
        # cover: thick bottom edge first, then the cloth board
        p.rrect(50, 46, 860, 570, 30, (210, 100, 124), (190, 82, 108), 1.8)
        p.rrect(50, 36, 860, 570, 30, (248, 160, 180), (226, 112, 138), 2.0, hatch=34)
        # page block: a few stacked page edges under each page for thickness
        for k in (4, 3, 2, 1):
            p.rrect(LEFT[0] - k * 1.6, LEFT[1] + k * 2.4, LEFT[2], LEFT[3], 20, (246, 232, 210), (232, 214, 188), 1.0)
            p.rrect(RIGHT[0] + k * 1.6, RIGHT[1] + k * 2.4, RIGHT[2], RIGHT[3], 20, (246, 232, 210), (232, 214, 188), 1.0)
        p.rrect(*LEFT, 20, (255, 251, 240), (250, 239, 218), 1.7)
        p.rrect(*RIGHT, 20, (255, 247, 230), (252, 238, 214), 1.7)
        # spine: ribbed binding showing above and below the pages
        for y0, y1 in ((38, 66), (582, 604)):
            p.rrect(462, y0, 36, y1 - y0, 6, (226, 118, 144), (200, 90, 118), 1.3, hatch=40)
            p.line((471, y0 + 2), (471, y1 - 2), 1.0, (255, 214, 224))
            p.line((489, y0 + 2), (489, y1 - 2), 1.0, (255, 214, 224))
        surf = p.done()
    finally:
        kitchen.S = old
    _shade_gutter(surf)
    return surf.convert_alpha()


def _ribbon():
    old = kitchen.S
    kitchen.S = 2
    try:
        p = Pen(60, 90, ox=420, oy=548, seed=78)
        pts = [(440, 560), (462, 560), (462, 636), (451, 626), (440, 636)]
        p.shape(pts, (240, 96, 108), (206, 66, 86), 1.5, hatch=40)
        p.line((444, 562), (444, 626), 0.9, (255, 190, 196))
        p.ellipse(451, 636 + 2, 5, 5, (252, 216, 112), (222, 170, 76), 1.2)
        s = p.done()
    finally:
        kitchen.S = old
    return s.convert_alpha(), (420, 548)


def surface():
    if "book" not in _CACHE:
        _CACHE["book"] = _build()
        _CACHE["ribbon"] = _ribbon()
    return _CACHE["book"]


def draw(canvas):
    canvas.blit(surface(), (0, 0))


def draw_ribbon(canvas):
    """Bookmark ribbon: draw this AFTER the page contents so it lies on top."""
    surface()
    s, pos = _CACHE["ribbon"]
    canvas.blit(s, pos)
