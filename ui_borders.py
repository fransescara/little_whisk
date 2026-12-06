"""Bakery-style borders for every pop-up window in Little Whisk.

A frame is built once per window size and cached, so drawing it each frame is
just two blits.  The look:

  * a scalloped "piped cream" edge with little sprinkle dots
  * a stitched (dashed) seam just inside the edge
  * corner clusters  : strawberries, cream swirls, whisk + spoon, rolling pin,
                       cupcake, piping bag, macarons, blossoms
  * a cake-topper on the top edge, a bow on the bottom edge, and small treats
    on the left/right edges of tall windows

The sprites live in assets/borders/ (made by tools/make_borders.py).  If they
are missing the game still runs - you just get the scalloped edge.

Usage (already wired into Game.card / Game.panel):

    under = ui_borders.draw_under(canvas, rect, radius)   # shadow + scallops
    ...draw the window body...
    ui_borders.draw_over(canvas, rect, radius)            # stitches + art
"""

import math
import os

import pygame

_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "borders")

PAD = 52          # extra room around the window for the art that sticks out
CORNER_N, CORNER_K = 120, 31   # corner sprite size and where the window corner sits in it

CREAM_W = (255, 252, 246)
EDGE = (236, 150, 162)        # pink outline of the scallops
STITCH = (244, 170, 180)
SHADOW1 = (228, 210, 192)
SHADOW2 = (205, 184, 164)
DOTS = [(240, 140, 150), (232, 192, 90), (156, 185, 140), (200, 185, 225)]

# style -> (outline radius, fill radius, spacing, dot radius, shadow grow)
STYLES = {
    "full": (11, 9, 17, 3, 9),
    "mini": (7, 5, 12, 2, 6),
}

_IMG = {}
_CACHE = {}


def _img(name):
    """Load a sprite once; None if the file is missing."""
    if name not in _IMG:
        try:
            _IMG[name] = pygame.image.load(os.path.join(_DIR, name + ".png")).convert_alpha()
        except Exception:
            _IMG[name] = None
    return _IMG[name]


def _outline(w, h, r):
    """Dense list of points (about 1px apart) around a rounded rectangle."""
    r = max(1, min(r, w // 2, h // 2))
    pts = []

    def line(x0, y0, x1, y1):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0)))
        pts.extend((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n))

    def arc(cx, cy, a0, a1):
        n = max(2, int(r * abs(a1 - a0)))
        pts.extend(
            (cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n))
            for i in range(n)
        )

    line(r, 0, w - r, 0)
    arc(w - r, r, -math.pi / 2, 0)
    line(w, r, w, h - r)
    arc(w - r, h - r, 0, math.pi / 2)
    line(w - r, h, r, h)
    arc(r, h - r, math.pi / 2, math.pi)
    line(0, h - r, 0, r)
    arc(r, r, math.pi, math.pi * 1.5)
    return pts, r


def _even(pts, step):
    """Pick points spaced evenly (about `step` px apart) so the pattern closes cleanly."""
    n = max(4, int(round(len(pts) / float(step))))
    return [pts[int(i * len(pts) / n)] for i in range(n)]


def _normal(p, w, h, r):
    """Outward direction at a point of the rounded-rect outline."""
    cx = min(max(p[0], r), w - r)
    cy = min(max(p[1], r), h - r)
    dx, dy = p[0] - cx, p[1] - cy
    d = math.hypot(dx, dy) or 1.0
    return dx / d, dy / d


# --------------------------------------------------------------- under layer
def _build_under(w, h, r, style):
    ro, rf, step, rd, grow = STYLES[style]
    surf = pygame.Surface((w + 2 * PAD, h + 2 * PAD), pygame.SRCALPHA)
    body = pygame.Rect(PAD, PAD, w, h)
    # soft shadow that follows the scalloped edge
    pygame.draw.rect(surf, SHADOW1, body.inflate(grow * 2, grow * 2).move(0, 6), border_radius=r + grow)
    pygame.draw.rect(surf, SHADOW2, body.inflate(grow * 2, grow * 2).move(0, 3), border_radius=r + grow)

    pts, rr = _outline(w, h, r)
    pts = _even(pts, step)
    shifted = [(PAD + x, PAD + y) for x, y in pts]
    for x, y in shifted:                       # pink rim
        pygame.draw.circle(surf, EDGE, (int(x), int(y)), ro)
    for x, y in shifted:                       # cream scallop
        pygame.draw.circle(surf, CREAM_W, (int(x), int(y)), rf)
    for i, (x, y) in enumerate(pts):           # sprinkle dot on each scallop
        nx, ny = _normal((x, y), w, h, rr)
        d = (ro + 1) * 0.5
        pygame.draw.circle(
            surf, DOTS[i % len(DOTS)],
            (int(PAD + x + nx * d), int(PAD + y + ny * d)), rd,
        )
    return surf


def draw_under(canvas, rect, radius=22, style="full"):
    """Shadow + scalloped edge.  Call BEFORE drawing the window body."""
    rect = pygame.Rect(rect)
    key = ("under", rect.w, rect.h, radius, style)
    if key not in _CACHE:
        _CACHE[key] = _build_under(rect.w, rect.h, radius, style)
    canvas.blit(_CACHE[key], (rect.x - PAD, rect.y - PAD))


# ---------------------------------------------------------------- over layer
def _put(surf, sprite, cx, cy):
    surf.blit(sprite, (int(cx - sprite.get_width() / 2), int(cy - sprite.get_height() / 2)))


def _build_over(w, h, r, style, skip, topper_y):
    surf = pygame.Surface((w + 2 * PAD, h + 2 * PAD), pygame.SRCALPHA)
    if style == "full":
        # stitched seam just inside the edge
        inset = 11
        pts, _ = _outline(max(8, w - 2 * inset), max(8, h - 2 * inset), max(4, r - inset))
        for i in range(0, len(pts) - 6, 11):
            a, b = pts[i], pts[i + 6]
            pygame.draw.line(
                surf, STITCH,
                (PAD + inset + a[0], PAD + inset + a[1]),
                (PAD + inset + b[0], PAD + inset + b[1]), 2,
            )

        n, k = CORNER_N, CORNER_K
        corners = {
            "tl": (PAD - k, PAD - k),
            "tr": (PAD + w - (n - k), PAD - k),
            "bl": (PAD - k, PAD + h - (n - k)),
            "br": (PAD + w - (n - k), PAD + h - (n - k)),
        }
        if min(w, h) >= 150:
            for name, pos in corners.items():
                if name in skip:
                    continue
                s = _img("corner_" + name)
                if s:
                    surf.blit(s, pos)

        cx = PAD + w // 2
        if w >= 420 and "top" not in skip:
            s = _img("topper")
            if s:
                # shrink the topper on windows that sit close to the top of the screen
                scale = max(0.5, min(1.0, topper_y / float(s.get_height())))
                if scale < 1.0:
                    s = pygame.transform.smoothscale(
                        s, (int(s.get_width() * scale), int(s.get_height() * scale)))
                surf.blit(s, (cx - s.get_width() // 2, PAD + 20 - s.get_height()))
        if w >= 420 and "bottom" not in skip:
            s = _img("bow")
            if s:
                _put(surf, s, cx, PAD + h + 3)
        if h >= 360:
            cy = PAD + h // 2
            s = _img("mid_left")
            if s and "left" not in skip:
                _put(surf, s, PAD, cy)
            s = _img("mid_right")
            if s and "right" not in skip:
                _put(surf, s, PAD + w, cy)
    else:
        # mini: one strawberry and one blossom on opposite corners
        s = _img("mini_strawberry")
        if s:
            _put(surf, s, PAD - 2, PAD - 2)
        s = _img("mini_blossom")
        if s:
            _put(surf, s, PAD + w + 2, PAD + h + 2)
    return surf


def draw_over(canvas, rect, radius=22, style="full", skip=()):
    """Stitches and bakery art.  Call AFTER the window body (and its page art)."""
    rect = pygame.Rect(rect)
    skip = tuple(skip)
    topper_y = rect.y + 20 - 2                     # room above the window for the topper
    key = ("over", rect.w, rect.h, radius, style, skip, min(topper_y, 60))
    if key not in _CACHE:
        _CACHE[key] = _build_over(rect.w, rect.h, radius, style, skip, max(10, topper_y))
    canvas.blit(_CACHE[key], (rect.x - PAD, rect.y - PAD))


# ------------------------------------------------------- non-rect dialogs
def draw_corner_charms(canvas, pts):
    """Tiny treats on the four corners of a free-form (skewed) dialog box.
    pts = [top-left, top-right, bottom-right, bottom-left]"""
    spots = [
        ("mini_blossom", pts[0], (-10, -2)),
        ("mini_strawberry", pts[1], (8, -4)),
        ("mini_cream", pts[2], (6, 6)),
        ("mini_cupcake", pts[3], (-8, 6)),
    ]
    for name, (x, y), (ox, oy) in spots:
        s = _img(name)
        if s:
            _put(canvas, s, x + ox, y + oy)
