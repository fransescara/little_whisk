"""Generates the bakery border sprites used by ui_borders.py.

Run:  python tools/make_borders.py        (needs Pillow: pip install pillow)
Output: assets/borders/*.png  (already generated and shipped - only re-run if you
want to tweak the art below).

Everything is drawn 4x bigger and shrunk down, so edges come out smooth.
"""
import math
import os
from PIL import Image, ImageDraw

SS = 4  # supersample factor
U = 1.3  # overall size of the art (1.0 = small, 1.3 = chunky)
OUT = (132, 76, 80, 255)          # soft rose-brown outline
RED = (234, 86, 104, 255)
RED_HI = (252, 150, 158, 255)
RED_DK = (200, 62, 84, 255)
SEED = (255, 232, 150, 255)
LEAF = (138, 184, 116, 255)
LEAF_DK = (100, 146, 92, 255)
CREAM_W = (255, 252, 246, 255)
CREAM_SH = (246, 224, 226, 255)
PINK = (240, 140, 150, 255)
PINK_L = (252, 205, 212, 255)
BUTTER = (252, 232, 160, 255)
BUTTER_DK = (232, 192, 90, 255)
WOOD = (226, 178, 124, 255)
WOOD_DK = (190, 138, 90, 255)
STEEL = (214, 220, 230, 255)
STEEL_DK = (150, 160, 178, 255)
LAV = (200, 185, 225, 255)
SAGE = (156, 185, 140, 255)
MINT = (190, 226, 205, 255)
CHOC = (150, 100, 78, 255)

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(HERE, "..", "assets", "borders")


class Art:
    """A transparent canvas where all coordinates are in final (1x) pixels."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (int(round(w * U * SS)), int(round(h * U * SS))), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def p(self, v):
        return int(round(v * SS * U))

    def pts(self, pts):
        return [(self.p(x), self.p(y)) for x, y in pts]

    def ellipse(self, box, fill, line=None, lw=1.2):
        x0, y0, x1, y1 = box
        self.d.ellipse([self.p(x0), self.p(y0), self.p(x1), self.p(y1)], fill=fill,
                       outline=line, width=self.p(lw) if line else 0)

    def circle(self, cx, cy, r, fill, line=None, lw=1.2):
        self.ellipse((cx - r, cy - r, cx + r, cy + r), fill, line, lw)

    def poly(self, pts, fill, line=None, lw=1.2):
        P = self.pts(pts)
        self.d.polygon(P, fill=fill)
        if line:
            self.d.line(P + [P[0]], fill=line, width=self.p(lw), joint="curve")

    def line(self, pts, fill, lw=1.2):
        self.d.line(self.pts(pts), fill=fill, width=self.p(lw), joint="curve")

    def rrect(self, box, r, fill, line=None, lw=1.2):
        x0, y0, x1, y1 = box
        self.d.rounded_rectangle([self.p(x0), self.p(y0), self.p(x1), self.p(y1)],
                                 radius=self.p(r), fill=fill,
                                 outline=line, width=self.p(lw) if line else 0)

    def done(self):
        return self.im.resize((int(round(self.w * U)), int(round(self.h * U))), Image.LANCZOS)


# ------------------------------------------------------------------ sprites
def strawberry(size=44):
    a = Art(size, size)
    cx, cy = size / 2, size / 2 + 2
    R = size * 0.40
    pts = []
    for i in range(72):
        t = i / 72 * 2 * math.pi
        yn = -math.cos(t)                       # -1 top ... +1 bottom
        w = R * math.sin(t) * (1.0 - 0.34 * (yn + 1) / 2) * (1.0 + 0.08 * (1 - abs(yn)))
        pts.append((cx + w, cy + yn * size * 0.40))
    a.poly(pts, RED, OUT, 1.5)
    # shading + shine
    a.ellipse((cx - R * 0.62, cy - size * 0.28, cx - R * 0.18, cy - size * 0.02), RED_HI)
    # seeds
    for sx, sy in [(-0.38, -0.05), (0.2, -0.12), (0.45, 0.0), (-0.12, 0.12), (0.12, 0.26), (-0.3, 0.26), (0.0, 0.42)]:
        x, y = cx + sx * R * 1.5, cy + sy * size * 0.9
        a.ellipse((x - 1.1, y - 1.6, x + 1.1, y + 1.6), SEED, (190, 120, 80, 255), 0.5)
    # leafy cap
    top = cy - size * 0.38
    for ang in (-62, -30, 0, 30, 62):
        r = math.radians(ang - 90)
        tipx, tipy = cx + math.cos(r) * size * 0.30, top + 2 + math.sin(r) * size * 0.30 * 0.55
        bx = math.cos(r + math.pi / 2) * 2.6
        by = math.sin(r + math.pi / 2) * 2.6
        a.poly([(cx - bx, top + 3 - by), (tipx, tipy), (cx + bx, top + 3 + by)], LEAF, OUT, 1.0)
    a.circle(cx, top + 2, 2.2, LEAF_DK, OUT, 0.8)
    a.line([(cx, top + 1), (cx + 1.5, top - 4)], OUT, 1.6)
    return a.done()


def cream(size=40, topper=False):
    """Piped whipped-cream swirl (optionally with a tiny strawberry on top)."""
    h = size + (10 if topper else 0)
    a = Art(size, h)
    cx = size / 2
    base = h - 2.5
    # three fat tiers, each a little narrower, then a curled tip
    spec = [(0.47, 0.34), (0.36, 0.30), (0.24, 0.26)]
    y = base
    for hw, th in spec:
        hw, th = size * hw, size * th
        a.rrect((cx - hw, y - th, cx + hw, y), th * 0.5, CREAM_W, OUT, 1.4)
        a.line([(cx - hw * 0.62, y - th * 0.62), (cx - hw * 0.12, y - th * 0.38)], PINK_L, 1.8)
        y -= th * 0.62
    tip = [(cx - size * 0.15, y + size * 0.12), (cx - size * 0.05, y - size * 0.02),
           (cx + size * 0.10, y - size * 0.20), (cx + size * 0.13, y + size * 0.12)]
    a.poly(tip, CREAM_W, OUT, 1.4)
    if topper:
        s = strawberry(20)
        s = s.resize((a.p(20), a.p(20)), Image.LANCZOS)
        a.im.alpha_composite(s, (a.p(cx - 10), a.p(y - 15)))
    return a.done()


def blossom(size=26, col=CREAM_W, center=BUTTER):
    a = Art(size, size)
    c = size / 2
    for i in range(5):
        ang = math.radians(i * 72 - 90)
        px, py = c + math.cos(ang) * size * 0.25, c + math.sin(ang) * size * 0.25
        a.circle(px, py, size * 0.20, col, OUT, 1.1)
    a.circle(c, c, size * 0.15, center, BUTTER_DK, 1.0)
    return a.done()


def leaf(size=26, col=LEAF):
    a = Art(size, size)
    pts = []
    for i in range(40):
        t = i / 40 * 2 * math.pi
        x = size * 0.5 + math.sin(t) * size * 0.17
        y = size * 0.5 - math.cos(t) * size * 0.40
        pts.append((x, y))
    # rotate 45deg
    ang = math.radians(45)
    c = size / 2
    rot = [((x - c) * math.cos(ang) - (y - c) * math.sin(ang) + c,
            (x - c) * math.sin(ang) + (y - c) * math.cos(ang) + c) for x, y in pts]
    a.poly(rot, col, OUT, 1.2)
    a.line([(c - size * 0.26, c + size * 0.26), (c + size * 0.24, c - size * 0.24)], LEAF_DK, 1.1)
    return a.done()


def whisk(size=60):
    a = Art(size, size)
    cx = size / 2
    # handle (top) and wire balloon (bottom), drawn vertical then rotated by caller
    a.rrect((cx - 3.6, 2, cx + 3.6, size * 0.40), 3.4, PINK, OUT, 1.3)
    a.rrect((cx - 3.6, size * 0.34, cx + 3.6, size * 0.40), 2, STEEL, OUT, 1.0)
    top, bot = size * 0.38, size - 3
    for k in (1.0, 0.62, 0.26):
        a.ellipse((cx - 10 * k - 0.0, top, cx + 10 * k, bot), None, STEEL_DK, 1.6)
    a.line([(cx, top), (cx, bot)], STEEL_DK, 1.4)
    a.line([(cx - 5, top + 3), (cx - 5, bot - 8)], (255, 255, 255, 140), 0.8)
    return a.done()


def spoon(size=60):
    a = Art(size, size)
    cx = size / 2
    a.rrect((cx - 2.6, size * 0.36, cx + 2.6, size - 2), 2.4, WOOD, OUT, 1.3)
    a.ellipse((cx - 8, 2, cx + 8, size * 0.46), WOOD, OUT, 1.4)
    a.ellipse((cx - 4.8, 6, cx + 4.8, size * 0.34), WOOD_DK)
    return a.done()


def rolling_pin(size=64):
    a = Art(size, size // 2)
    h = size // 2
    a.rrect((2, h / 2 - 2.4, size - 2, h / 2 + 2.4), 2, WOOD_DK, OUT, 1.2)
    a.rrect((size * 0.2, h / 2 - 7, size * 0.8, h / 2 + 7), 6, WOOD, OUT, 1.4)
    a.line([(size * 0.26, h / 2 - 3.5), (size * 0.74, h / 2 - 3.5)], (255, 240, 205, 255), 1.4)
    a.circle(3.5, h / 2, 3.4, WOOD, OUT, 1.2)
    a.circle(size - 3.5, h / 2, 3.4, WOOD, OUT, 1.2)
    return a.done()


def cupcake(size=44):
    a = Art(size, size)
    cx = size / 2
    # wrapper
    a.poly([(cx - 13, size * 0.52), (cx + 13, size * 0.52), (cx + 9.5, size - 3), (cx - 9.5, size - 3)], PINK, OUT, 1.4)
    for i in (-8, -2.6, 2.6, 8):
        a.line([(cx + i * 1.05, size * 0.56), (cx + i * 0.78, size - 5)], PINK_L, 1.3)
    # frosting
    a.ellipse((cx - 15, size * 0.34, cx + 15, size * 0.60), CREAM_W, OUT, 1.4)
    a.ellipse((cx - 11, size * 0.20, cx + 11, size * 0.46), CREAM_W, OUT, 1.4)
    a.ellipse((cx - 6.5, size * 0.07, cx + 6.5, size * 0.30), CREAM_W, OUT, 1.4)
    a.line([(cx - 9, size * 0.43), (cx - 3, size * 0.47)], CREAM_SH, 1.5)
    # cherry on top
    a.circle(cx + 1, size * 0.07, 3.6, RED, OUT, 1.1)
    a.line([(cx + 1, size * 0.04), (cx + 4, -0.4)], LEAF_DK, 1.0)
    return a.done()


def macaron(size=30):
    a = Art(size, size)
    cx = size / 2
    a.ellipse((3, size * 0.50, size - 3, size * 0.82), PINK, OUT, 1.3)
    a.rrect((5, size * 0.42, size - 5, size * 0.56), 3, CREAM_W, OUT, 1.1)
    a.ellipse((3, size * 0.18, size - 3, size * 0.52), (250, 170, 180, 255), OUT, 1.3)
    a.line([(7, size * 0.31), (size * 0.45, size * 0.27)], (255, 255, 255, 170), 1.2)
    return a.done()


def heart(size=20, col=PINK):
    a = Art(size, size)
    pts = []
    for i in range(60):
        t = i / 60 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((size / 2 + x * size / 40, size / 2 + 1 + y * size / 40))
    a.poly(pts, col, OUT, 1.2)
    a.ellipse((size * 0.22, size * 0.24, size * 0.38, size * 0.40), (255, 255, 255, 150))
    return a.done()


def piping_bag(size=56):
    a = Art(size, size)
    # bag points up-right to down-left; drawn upright then rotated by the caller
    cx = size / 2
    a.poly([(cx - 11, 4), (cx + 11, 4), (cx + 3, size * 0.72), (cx - 3, size * 0.72)], PINK_L, OUT, 1.4)
    a.line([(cx - 7, 10), (cx - 1.5, size * 0.60)], CREAM_W, 1.8)
    a.line([(cx + 3, 10), (cx + 1, size * 0.60)], PINK, 1.2)
    a.poly([(cx - 3, size * 0.70), (cx + 3, size * 0.70), (cx + 5, size * 0.84), (cx - 5, size * 0.84)], BUTTER, BUTTER_DK, 1.2)
    a.rrect((cx - 12, 2, cx + 12, 8), 3, PINK, OUT, 1.2)
    # swirl of cream
    a.poly([(cx - 6, size - 3), (cx, size * 0.82), (cx + 6, size - 3)], CREAM_W, OUT, 1.1)
    return a.done()


def bow(size=44):
    a = Art(size, size // 2 + 4)
    cx, cy = size / 2, (size // 2 + 4) / 2
    a.poly([(cx, cy), (cx - size * 0.44, cy - size * 0.2), (cx - size * 0.44, cy + size * 0.2)], PINK, OUT, 1.4)
    a.poly([(cx, cy), (cx + size * 0.44, cy - size * 0.2), (cx + size * 0.44, cy + size * 0.2)], PINK, OUT, 1.4)
    a.line([(cx - size * 0.32, cy - 3), (cx - size * 0.1, cy - 0.5)], PINK_L, 1.4)
    a.line([(cx + size * 0.32, cy - 3), (cx + size * 0.1, cy - 0.5)], PINK_L, 1.4)
    a.circle(cx, cy, 4.6, PINK_L, OUT, 1.3)
    return a.done()


def sprinkle(col, w=9, h=4):
    a = Art(w, h)
    a.rrect((0.6, 0.6, w - 0.6, h - 0.6), h / 2, col)
    return a.done()


def rotated(img, deg):
    return img.rotate(deg, resample=Image.BICUBIC, expand=True)


def paste(base, sprite, cx, cy, deg=0):
    cx, cy = cx * U, cy * U
    if deg:
        sprite = rotated(sprite, deg)
    base.alpha_composite(sprite, (int(round(cx - sprite.width / 2)), int(round(cy - sprite.height / 2))))


# ------------------------------------------------------------------ corners
# Corner canvases are N x N; the card's corner point sits at (K, K).
N, K = 92, 24


def corner_tl():
    im = Image.new("RGBA", (int(round(N * U)), int(round(N * U))), (0, 0, 0, 0))
    paste(im, leaf(30), 14, 40, 20)
    paste(im, leaf(30), 40, 14, -70)
    paste(im, strawberry(46), 37, 37, -8)
    paste(im, cream(30), 66, 22)
    paste(im, blossom(26), 24, 68)
    paste(im, sprinkle(PINK), 58, 46, 35)
    paste(im, sprinkle(BUTTER_DK), 48, 58, -20)
    paste(im, sprinkle(MINT), 74, 42, 70)
    return im


def corner_tr():
    im = Image.new("RGBA", (int(round(N * U)), int(round(N * U))), (0, 0, 0, 0))
    paste(im, spoon(60), 50, 44, -40)
    paste(im, whisk(60), 54, 44, 38)
    paste(im, strawberry(30), 20, 30, 10)
    paste(im, blossom(24), 28, 62)
    paste(im, heart(16), 34, 14, -12)
    paste(im, sprinkle(LAV), 24, 50, -40)
    paste(im, sprinkle(PINK), 76, 74, 25)
    return im


def corner_bl():
    im = Image.new("RGBA", (int(round(N * U)), int(round(N * U))), (0, 0, 0, 0))
    paste(im, rolling_pin(66), 52, 70, -12)
    paste(im, cupcake(46), 38, 52, 0)
    paste(im, leaf(26), 14, 52, 40)
    paste(im, macaron(26), 68, 30, 8)
    paste(im, sprinkle(PINK), 14, 28, 80)
    paste(im, sprinkle(BUTTER_DK), 22, 14, 30)
    return im


def corner_br():
    im = Image.new("RGBA", (int(round(N * U)), int(round(N * U))), (0, 0, 0, 0))
    paste(im, piping_bag(60), 50, 42, 48)
    paste(im, cream(30, topper=True), 24, 56)
    paste(im, strawberry(32), 56, 62, 12)
    paste(im, leaf(24), 70, 34, -40)
    paste(im, heart(14), 78, 76, 18)
    paste(im, sprinkle(MINT), 42, 74, -30)
    return im


# ------------------------------------------------------------------ extras
def topper():
    """Cake-topper for the top-centre of big windows."""
    im = Image.new("RGBA", (int(96 * U), int(46 * U)), (0, 0, 0, 0))
    paste(im, leaf(22), 26, 28, -25)
    paste(im, leaf(22), 70, 28, 205)
    paste(im, cream(30, topper=True), 48, 24)
    paste(im, blossom(18), 18, 38)
    paste(im, blossom(18), 78, 38)
    return im


def mid_left():
    im = Image.new("RGBA", (int(34 * U), int(44 * U)), (0, 0, 0, 0))
    paste(im, strawberry(26), 17, 14, -10)
    paste(im, sprinkle(PINK), 17, 36, 90)
    return im


def mid_right():
    im = Image.new("RGBA", (int(34 * U), int(44 * U)), (0, 0, 0, 0))
    paste(im, macaron(26), 17, 14, 0)
    paste(im, sprinkle(BUTTER_DK), 17, 36, 90)
    return im


def mini_strawberry():
    return strawberry(26)


def mini_blossom():
    return blossom(20)


def mini_cream():
    return cream(22)


def mini_cupcake():
    return cupcake(28)


def save(im, name):
    os.makedirs(OUTDIR, exist_ok=True)
    im.save(os.path.join(OUTDIR, name))


if __name__ == "__main__":
    save(corner_tl(), "corner_tl.png")
    save(corner_tr(), "corner_tr.png")
    save(corner_bl(), "corner_bl.png")
    save(corner_br(), "corner_br.png")
    save(topper(), "topper.png")
    save(bow(46), "bow.png")
    save(mid_left(), "mid_left.png")
    save(mid_right(), "mid_right.png")
    save(mini_strawberry(), "mini_strawberry.png")
    save(mini_blossom(), "mini_blossom.png")
    save(mini_cream(), "mini_cream.png")
    save(mini_cupcake(), "mini_cupcake.png")
    print("saved to", os.path.abspath(OUTDIR))
