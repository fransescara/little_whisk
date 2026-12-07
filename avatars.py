"""Cafe-owner avatars: 12 hand-drawn ("pencil") chibi looks.

  looks 0-3   feminine        (Female)
  looks 4-7   masculine       (Male)
  looks 8-11  a mix of both   (Non-binary)
  "Prefer not to say" can pick any of the 12.

They are drawn with the same wobbly-ink + hatching pen as the kitchen, once at 3x
size, then smooth-scaled and cached - so they match the rest of the cafe art.
"""
import math

import pygame

from kitchen import Pen, S, ell_pts, rr_pts, INK

W, H = 110, 132            # sprite box
OX, OY = -55, -80          # (0, 0) of the drawing = where the old avatar's anchor was

FEMALE, MALE, MIXED = range(3)
GENDER_LOOKS = {
    "Female": [0, 1, 2, 3],
    "Male": [4, 5, 6, 7],
    "Non-binary": [8, 9, 10, 11],
    "Prefer not to say": list(range(12)),
}
LOOK_NAMES = ["Bun", "Pigtails", "Bob", "Puffs", "Crop", "Chef", "Baker", "Curly",
              "Wavy", "Undercut", "Beanie", "Shag"]

SKIN = {
    "light": ((254, 228, 206), (244, 207, 180)),
    "tan": ((238, 196, 156), (222, 172, 130)),
    "deep": ((192, 136, 102), (168, 112, 82)),
}
WHITE = ((255, 253, 249), (240, 232, 224))
BLUSH = (252, 170, 172)
SHOE = ((140, 96, 78), (110, 74, 60))


def _hair(a, b=None):
    return (a, b or tuple(int(v * 0.8) for v in a))


LOOKS = [
    # ---- feminine
    dict(g=FEMALE, skin="light", hair=_hair((124, 82, 64)), hs="bun", body="dress",
         top=(246, 160, 172), apron=WHITE, acc=(240, 130, 140)),
    dict(g=FEMALE, skin="light", hair=_hair((248, 208, 112), (226, 174, 78)), hs="pigtails", body="dress",
         top=(170, 208, 150), apron=WHITE, acc=(240, 130, 140)),
    dict(g=FEMALE, skin="tan", hair=_hair((62, 54, 74), (38, 34, 52)), hs="bob", body="dress",
         top=(196, 178, 228), apron=WHITE, acc=(252, 214, 110)),
    dict(g=FEMALE, skin="deep", hair=_hair((92, 56, 44), (62, 36, 30)), hs="puffs", body="dress",
         top=(252, 222, 130), apron=WHITE, acc=(240, 130, 140)),
    # ---- masculine
    dict(g=MALE, skin="light", hair=_hair((116, 80, 58)), hs="short", body="shirt",
         top=(150, 192, 178), apron=((200, 150, 112), (176, 124, 90)), acc=(112, 150, 140)),
    dict(g=MALE, skin="tan", hair=_hair((74, 52, 42)), hs="toque", body="chef",
         top=WHITE, apron=WHITE, acc=(226, 96, 104)),
    dict(g=MALE, skin="light", hair=_hair((56, 46, 46)), hs="cap", body="shirt", beard=True,
         top=(112, 140, 186), apron=((240, 228, 208), (222, 206, 182)), acc=(168, 126, 100)),
    dict(g=MALE, skin="deep", hair=_hair((40, 32, 36), (26, 20, 24)), hs="curlytop", body="shirt", glasses=True,
         top=(240, 198, 98), apron=WHITE, acc=(220, 120, 110)),
    # ---- a mix of both
    dict(g=MIXED, skin="tan", hair=_hair((150, 108, 170), (118, 78, 142)), hs="wavy", body="vest",
         top=WHITE, apron=WHITE, vest=(122, 98, 140), acc=(236, 130, 150)),
    dict(g=MIXED, skin="light", hair=_hair((240, 156, 168), (216, 120, 138)), hs="undercut", body="overalls",
         top=(255, 246, 232), over=(150, 174, 214), earring=True, acc=(252, 214, 110)),
    dict(g=MIXED, skin="deep", hair=_hair((74, 48, 44), (50, 32, 30)), hs="beanie", body="stripes",
         top=(255, 244, 228), apron=WHITE, stripe=(240, 130, 140), acc=(232, 120, 108)),
    dict(g=MIXED, skin="light", hair=_hair((100, 176, 166), (70, 140, 134)), hs="shag", body="cardigan",
         glasses=True, top=(250, 204, 172), apron=WHITE, acc=(252, 226, 120)),
]


# ----------------------------------------------------------------- drawing
def _ell(cx, cy, rx, ry, n=40):
    return ell_pts(cx, cy, rx, ry, n)


def _back_hair(p, L):
    c1, c2 = L["hair"]
    hs = L["hs"]
    if hs == "bun":
        p.ellipse(0, -34, 8.5, 8, c1, c2, 1.4, hatch=40)
        p.ellipse(0, -13, 19, 19, c1, c2, 1.4)
    elif hs == "pigtails":
        for sx in (-1, 1):
            p.shape([(sx * 15, -14), (sx * 24, -12), (sx * 26, 6), (sx * 22, 12), (sx * 17, 4)], c1, c2, 1.3, hatch=44)
        p.ellipse(0, -13, 19, 19, c1, c2, 1.4)
    elif hs == "bob":
        p.rrect(-21, -27, 42, 37, 15, c1, c2, 1.5, hatch=40)
    elif hs == "puffs":
        for sx in (-1, 1):
            cx, cy = sx * 17, -26
            for k in range(7):
                a = k / 7 * 2 * math.pi
                p.ellipse(cx + math.cos(a) * 6, cy + math.sin(a) * 6, 4.6, 4.6, c1, c2, 1.0)
            p.ellipse(cx, cy, 7, 7, c1, c2, 0.8)
        p.ellipse(0, -13, 19, 19, c1, c2, 1.4)
    elif hs == "wavy":
        p.rrect(-21, -27, 42, 32, 15, c1, c2, 1.5, hatch=40)
        for x in (-16, -8, 0, 8, 16):
            p.ellipse(x, 6, 5.4, 5.6, c1, c2, 1.2)
    elif hs == "beanie":
        p.shape([(14, -10), (24, -4), (28, 12), (21, 18), (17, 6)], c1, c2, 1.3, hatch=44)   # low ponytail
        p.ellipse(18, -2, 3.6, 3.6, (240, 130, 140), None, 1.0)
        p.ellipse(0, -13, 18, 18, c1, c2, 1.4)
    elif hs == "shag":
        p.shape([(-18, -22), (-24, -12), (-22, -4), (-26, 4), (-17, 0), (-14, -8)], c1, c2, 1.3)
        p.shape([(18, -22), (24, -12), (22, -4), (26, 4), (17, 0), (14, -8)], c1, c2, 1.3)
        p.ellipse(0, -13, 19, 19, c1, c2, 1.4)
    elif hs == "undercut":
        p.ellipse(0, -13, 18, 18, _mix(c1, SKIN[L["skin"]][0], 0.55), _mix(c2, SKIN[L["skin"]][1], 0.55), 1.3)
    elif hs in ("short", "toque", "cap", "curlytop"):
        p.ellipse(0, -13, 18, 18, c1, c2, 1.4)


def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _body(p, L):
    top = L["top"] if isinstance(L["top"][0], tuple) else (L["top"], _mix(L["top"], (150, 100, 100), 0.18))
    body = L["body"]
    skin = SKIN[L["skin"]]
    arm_c = top

    # legs / shoes
    if body in ("dress",):
        for sx in (-1, 1):
            p.rrect(sx * 6 - 2.5, 36, 5, 7, 2, skin[0], skin[1], 1.0)
    else:
        pants = ((104, 112, 140), (84, 92, 120))
        if body == "chef":
            pants = ((120, 128, 150), (96, 104, 128))
        if body == "overalls":
            pants = (L["over"], _mix(L["over"], (60, 60, 90), 0.2))
        for sx in (-1, 1):
            p.rrect(sx * 7 - 5.5, 31, 11, 13, 3, pants[0], pants[1], 1.1)
    for sx in (-1, 1):
        p.ellipse(sx * 7.5, 44, 7.6, 4.4, SHOE[0], SHOE[1], 1.2)

    # arms (behind torso edge)
    for sx in (-1, 1):
        p.ellipse(sx * 18.5, 14, 5.6, 8, arm_c[0], arm_c[1], 1.2)
        p.ellipse(sx * 20.2, 24, 3.9, 3.9, skin[0], skin[1], 1.1)

    if body == "dress":
        p.shape([(-14, 18), (14, 18), (19, 39), (-19, 39)], top[0], top[1], 1.4, hatch=36)
        p.rrect(-15, 0, 30, 24, 10, top[0], top[1], 1.4)
        ap = L["apron"]
        p.shape([(-11, 20), (11, 20), (15, 39), (-15, 39)], ap[0], ap[1], 1.2, hatch=24)
        p.rrect(-9, 3, 18, 19, 6, ap[0], ap[1], 1.2)
        p.line((-8, 4), (-11, -1), 1.2)
        p.line((8, 4), (11, -1), 1.2)
        _heart(p, 0, 27, 1.0, L["acc"])
    elif body == "shirt":
        p.rrect(-15, 0, 30, 36, 11, top[0], top[1], 1.4, hatch=28)
        ap = L["apron"]
        p.rrect(-11, 7, 22, 31, 6, ap[0], ap[1], 1.3, hatch=34)
        p.line((-8, 7), (-6, 0), 1.3)
        p.line((8, 7), (6, 0), 1.3)
        p.rrect(-6.5, 24, 13, 9, 3, _mix(ap[0], (255, 255, 255), 0.25), ap[1], 1.0)
        p.dot(0, 28, 1.4, L["acc"])
    elif body == "chef":
        p.rrect(-16, 0, 32, 38, 11, WHITE[0], WHITE[1], 1.5, hatch=22)
        p.line((0, 3), (0, 36), 1.0)
        for yy in (11, 19, 27):
            for sx in (-1, 1):
                p.dot(sx * 6, yy, 1.6, (200, 190, 184))
        p.shape([(-6, 0), (6, 0), (0, 8)], L["acc"], _mix(L["acc"], (120, 40, 50), 0.2), 1.1)   # neckerchief
    elif body == "vest":
        p.rrect(-15, 0, 30, 37, 11, WHITE[0], WHITE[1], 1.4)
        v = (L["vest"], _mix(L["vest"], (40, 30, 60), 0.25))
        p.shape([(-15, 8), (-6, 3), (0, 14), (6, 3), (15, 8), (15, 30), (-15, 30)], v[0], v[1], 1.3, hatch=34)
        for yy in (20, 26):
            p.dot(0, yy, 1.3, (236, 224, 200))
        p.shape([(0, 3), (-8, -1), (-8, 7)], L["acc"], None, 1.1)                                # bow tie
        p.shape([(0, 3), (8, -1), (8, 7)], L["acc"], None, 1.1)
        p.dot(0, 3, 2.0, _mix(L["acc"], (255, 255, 255), 0.4))
        p.rrect(-12, 28, 24, 10, 4, WHITE[0], WHITE[1], 1.1)                                       # waist apron
    elif body == "overalls":
        p.rrect(-15, 0, 30, 26, 11, top[0], top[1], 1.4)
        o = (L["over"], _mix(L["over"], (60, 60, 100), 0.2))
        p.rrect(-15, 18, 30, 22, 7, o[0], o[1], 1.4, hatch=30)
        p.rrect(-8.5, 6, 17, 16, 4, o[0], o[1], 1.3, hatch=30)
        p.line((-7, 6), (-10, 0), 1.6)
        p.line((7, 6), (10, 0), 1.6)
        p.dot(-7, 8, 1.5, L["acc"])
        p.dot(7, 8, 1.5, L["acc"])
        p.rrect(-5, 13, 10, 7, 2, _mix(o[0], (255, 255, 255), 0.25), o[1], 0.9)
    elif body == "stripes":
        p.rrect(-15, 0, 30, 34, 11, top[0], top[1], 1.4)
        for yy in (6, 13, 20, 27):
            p.line((-14, yy), (14, yy), 2.4, L["stripe"])
        ap = L["apron"]
        p.rrect(-12, 22, 24, 16, 5, ap[0], ap[1], 1.2)
        p.dot(0, 30, 1.4, L["acc"])
    else:                                    # cardigan
        p.rrect(-15, 0, 30, 36, 11, top[0], top[1], 1.4, hatch=30)
        p.shape([(-6, 0), (6, 0), (3, 30), (-3, 30)], (255, 248, 236), (244, 232, 214), 1.0)
        for yy in (8, 16, 24):
            p.dot(-3.4, yy, 1.4, (150, 100, 90))
        ap = L["apron"]
        p.rrect(-11, 20, 22, 18, 5, ap[0], ap[1], 1.2)
        p.rrect(-5, 28, 10, 7, 2, _mix(ap[0], (255, 255, 255), 0.2), ap[1], 0.9)


def _heart(p, x, y, k, col):
    pts = []
    for i in range(28):
        t = i / 28 * 2 * math.pi
        pts.append((x + 16 * math.sin(t) ** 3 * k * 0.22,
                    y - (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * k * 0.22))
    p.shape(pts, col, None, 0.8, ink=False)


def _head(p, L):
    skin = SKIN[L["skin"]]
    for sx in (-1, 1):                                     # ears
        p.ellipse(sx * 16.8, -8, 3.2, 3.8, skin[0], skin[1], 1.0)
    p.shape(_ell(0, -10, 17, 16), skin[0], skin[1], 1.5, hatch=0)
    # chin shading
    p.hatch(_ell(0, -10, 17, 16), 22, gap=5)


def _face(p, L):
    g = L["g"]
    for sx in (-1, 1):
        ex = sx * 6.2
        p.ellipse(ex, -9, 2.3, 3.0, INK, None, 0.6)
        p.dot(ex + 0.8, -10.2, 1.0, (255, 255, 255))
        p.dot(ex - 0.8, -7.8, 0.55, (255, 255, 255))
        if g == FEMALE:
            p.line((ex + sx * 2.2, -10.6), (ex + sx * 3.5, -11.3), 0.8)          # soft little lash flick
            p.stroke([(ex - sx * 2.6, -13.6), (ex, -14.6), (ex + sx * 2.6, -13.9)], 0.8,
                     _mix(L["hair"][1], (150, 100, 80), 0.4), closed=False, double=False)   # gentle raised brow
        elif g == MIXED:
            p.line((ex + sx * 2.2, -10.6), (ex + sx * 3.3, -11.2), 0.8)
        if g == MALE:
            p.line((ex - sx * 3.2, -15.8), (ex + sx * 3.4, -14.6), 1.6, INK)      # friendly, slightly raised brows
        elif g == MIXED:
            p.line((ex - sx * 3.2, -14.6), (ex + sx * 3.0, -15.0), 1.1)
        p.dot(sx * 10.8, -3.8, 2.8, BLUSH)
    p.line((0.2, -6.6), (1.0, -5.0), 0.9)                       # tiny nose
    if not L.get("beard"):
        p.stroke([(-3.2, -2.4), (-1.4, -0.7), (0, -0.4), (1.4, -0.7), (3.2, -2.4)], 1.1, double=False)
    else:
        hc = L["hair"]
        p.shape([(-15, -3), (-12, 7), (-5, 11), (0, 11.6), (5, 11), (12, 7), (15, -3), (10, 0), (0, 0.5), (-10, 0)],
                hc[0], hc[1], 1.3, hatch=44)
        p.shape([(-6.5, -4.4), (0, -5.6), (6.5, -4.4), (3.5, -1.6), (-3.5, -1.6)], hc[0], hc[1], 1.1)
        p.stroke([(-2.2, 3.4), (0, 4.6), (2.2, 3.4)], 1.0, (255, 190, 190), double=False)
    if L.get("glasses"):
        for sx in (-1, 1):
            p.stroke(_ell(sx * 6.2, -9, 5.8, 5.6, 18), 1.4, (120, 84, 72), closed=True, double=False)
        p.line((-0.4, -9.5), (0.4, -9.5), 1.3, (120, 84, 72))
    if L.get("earring"):
        p.stroke(_ell(-17, -2.6, 2.0, 2.4, 10), 1.2, (222, 176, 70), closed=True, double=False)


def _fringe(p, L, edge, ink=True):
    c1, c2 = L["hair"]
    top = [(math.cos(math.radians(a)) * 17.6, -10 + math.sin(math.radians(a)) * 17.6)
           for a in range(180, 361, 15)]
    p.shape(top + edge, c1, c2, 1.5, hatch=44)


def _front_hair(p, L):
    c1, c2 = L["hair"]
    hs = L["hs"]
    if hs == "bun":
        _fringe(p, L, [(17.6, -10), (13, -15), (6, -13), (1, -19), (-5, -13), (-12, -15), (-17.6, -10)])
    elif hs == "pigtails":
        _fringe(p, L, [(17.6, -10), (12, -16), (5, -12), (0, -17), (-6, -12), (-12, -16), (-17.6, -10)])
        for sx in (-1, 1):                                   # ribbons
            p.shape([(sx * 20, -13), (sx * 27, -17), (sx * 27, -9)], L["acc"], None, 1.0)
            p.shape([(sx * 20, -13), (sx * 13, -17), (sx * 13, -9)], L["acc"], None, 1.0)
            p.dot(sx * 20, -13, 1.8, (255, 220, 224))
    elif hs == "bob":
        _fringe(p, L, [(17.6, -10), (16, -14), (8, -14), (0, -16), (-8, -14), (-16, -14), (-17.6, -10)])
        p.shape([(10, -21), (13, -18), (16, -21), (13, -23)], L["acc"], None, 0.9)       # clip
    elif hs == "puffs":
        _fringe(p, L, [(17.6, -10), (11, -17), (4, -14), (-3, -17), (-10, -14), (-17.6, -10)])
        p.shape([(-17, -16), (17, -16), (17, -20), (-17, -20)], L["acc"], _mix(L["acc"], (160, 80, 90), 0.15), 1.1)   # headband
    elif hs == "short":
        _fringe(p, L, [(17.6, -10), (15, -16), (8, -18), (1, -22), (-7, -17), (-14, -15), (-17.6, -10)])
        p.ellipse(2, -28, 3.6, 3, c1, c2, 1.0)
    elif hs == "toque":
        _fringe(p, L, [(17.6, -10), (15, -17), (-15, -17), (-17.6, -10)])
        p.rrect(-15, -30, 30, 10, 3, WHITE[0], WHITE[1], 1.4, hatch=30)
        for (cx, cy, r) in ((-9, -36, 8), (9, -36, 8), (0, -41, 9)):
            p.ellipse(cx, cy, r, r, WHITE[0], WHITE[1], 1.3, hatch=26)
        p.rrect(-14.5, -29.5, 29, 9, 3, WHITE[0], WHITE[1], 1.1)
    elif hs == "cap":
        _fringe(p, L, [(17.6, -10), (16, -14), (-16, -14), (-17.6, -10)])
        cap = ((168, 132, 106), (136, 102, 80))
        p.ellipse(0, -24, 19, 10, cap[0], cap[1], 1.5, hatch=40)
        p.shape([(-19, -18), (19, -18), (21, -14), (0, -11.5), (-21, -14)], cap[0], cap[1], 1.4)
        p.dot(0, -33, 2.0, cap[1])
    elif hs == "curlytop":
        for k in range(8):
            a = math.radians(190 + k * 20)
            p.ellipse(math.cos(a) * 14.4, -10 + math.sin(a) * 14.4, 6.0, 6.0, c1, c2, 1.1)
        p.shape(_ell(0, -18, 16, 8), c1, c2, 1.0, ink=False)
        _fringe(p, L, [(17.6, -10), (14, -16), (8, -17), (0, -18), (-8, -17), (-14, -16), (-17.6, -10)])
    elif hs == "wavy":
        _fringe(p, L, [(17.6, -10), (15, -19), (9, -12), (3, -22), (0, -24), (-3, -22), (-9, -12), (-15, -19), (-17.6, -10)])
    elif hs == "undercut":
        p.shape([(-16, -15), (-9, -28), (2, -35), (13, -33), (19, -24), (17, -19), (9, -23), (1, -19), (-7, -16)],
                c1, c2, 1.5, hatch=44)
    elif hs == "beanie":
        p.shape([(-17, -13), (-16, -9), (-11, -13)], c1, c2, 1.0)
        p.shape([(17, -13), (16, -9), (11, -13)], c1, c2, 1.0)
        be = (L["acc"], _mix(L["acc"], (120, 50, 50), 0.2))
        p.ellipse(0, -22, 18.4, 11, be[0], be[1], 1.5, hatch=44)
        p.rrect(-18.6, -20, 37.2, 8, 3, _mix(L["acc"], (255, 255, 255), 0.25), be[1], 1.3)
        for x in range(-15, 16, 6):
            p.line((x, -19), (x, -13), 0.8)
        p.ellipse(0, -33.5, 4.4, 4.4, (255, 244, 228), (236, 220, 200), 1.1)
    elif hs == "shag":
        _fringe(p, L, [(17.6, -10), (15, -16), (12, -12), (8, -19), (4, -13), (0, -20), (-4, -13), (-8, -19), (-12, -12), (-15, -16), (-17.6, -10)])
        bx, by = -11, -21
        for k in range(5):
            a = k / 5 * 2 * math.pi
            p.dot(bx + math.cos(a) * 3.2, by + math.sin(a) * 3.2, 2.2, (255, 244, 240))
        p.dot(bx, by, 1.9, L["acc"])


def _build(idx):
    L = LOOKS[idx % len(LOOKS)]
    p = Pen(W, H, OX, OY, seed=100 + idx)
    p.soft_shadow(0, 45, 26, 6, 70)
    _back_hair(p, L)
    _body(p, L)
    _head(p, L)
    _face(p, L)
    _front_hair(p, L)
    return p.s


_big = {}
_scaled = {}


_hd = {}


def _build_hd(idx, ss=6):
    """Same drawing at a higher supersample, for the big story portrait."""
    import kitchen
    old = kitchen.S
    kitchen.S = ss
    try:
        return _build(idx).convert_alpha()
    finally:
        kitchen.S = old


def draw_player(surf, x, y, idx, s=1.0):
    """Draw avatar `idx` with its anchor at (x, y), scaled by s."""
    idx = idx % len(LOOKS)
    if s > 2.5:                                   # big portraits: draw crisp, not stretched
        if idx not in _hd:
            _hd[idx] = _build_hd(idx)
        key = ("hd", idx, int(round(s * 20)))
        spr = _scaled.get(key)
        if spr is None:
            spr = pygame.transform.smoothscale(_hd[idx], (max(1, int(W * s)), max(1, int(H * s))))
            _scaled[key] = spr
        surf.blit(spr, (int(x + OX * s), int(y + OY * s)))
        return
    if idx not in _big:
        _big[idx] = _build(idx).convert_alpha()
    key = (idx, int(round(s * 20)))
    spr = _scaled.get(key)
    if spr is None:
        spr = pygame.transform.smoothscale(_big[idx], (max(1, int(W * s)), max(1, int(H * s))))
        _scaled[key] = spr
    surf.blit(spr, (int(x + OX * s), int(y + OY * s)))
