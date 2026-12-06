"""Paints the baking-table backgrounds used by the loading screen and main menu.

Outputs (960 x 640):  assets/ui/table.png          - table with bakery items
                      assets/ui/table_paper.png    - same, plus a sheet of baking paper
                                                     in the middle for the menu
Run:  python tools/make_menu_bg.py     (needs Pillow + numpy)
Everything is drawn at 2x and shrunk, so edges are smooth.
"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_borders as mb

mb.U = 1.0
OUTDIR = os.path.join(HERE, "..", "assets", "ui")
W, H, S = 960, 640, 2
rnd = random.Random(7)
np.random.seed(7)

OUT = (122, 76, 72, 255)
CREAM = (255, 250, 240, 255)
PINKC = (240, 150, 160, 255)
PINKL = (252, 205, 212, 255)
STEEL = (218, 224, 232, 255)
STEEL_D = (156, 166, 182, 255)
BUTTER_C = (255, 236, 150, 255)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def font(sz):
    try:
        return ImageFont.truetype(FONT, int(sz * S))
    except Exception:
        return ImageFont.load_default()


class Layer:
    def __init__(self):
        self.im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def P(self, pts):
        return [(x * S, y * S) for x, y in pts]

    def circle(self, cx, cy, r, fill=None, line=None, lw=2):
        self.d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=fill,
                       outline=line, width=int(lw * S) if line else 0)

    def ellipse(self, box, fill=None, line=None, lw=2):
        x0, y0, x1, y1 = box
        self.d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], fill=fill, outline=line, width=int(lw * S) if line else 0)

    def rrect(self, box, r, fill=None, line=None, lw=2):
        x0, y0, x1, y1 = box
        self.d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=fill,
                                 outline=line, width=int(lw * S) if line else 0)

    def poly(self, pts, fill=None, line=None, lw=2):
        P = self.P(pts)
        if fill:
            self.d.polygon(P, fill=fill)
        if line:
            self.d.line(P + [P[0]], fill=line, width=int(lw * S), joint="curve")

    def line(self, pts, fill, lw=2):
        self.d.line(self.P(pts), fill=fill, width=int(lw * S), joint="curve")

    def arc(self, box, a0, a1, fill, lw=2):
        x0, y0, x1, y1 = box
        self.d.arc([x0 * S, y0 * S, x1 * S, y1 * S], a0, a1, fill=fill, width=int(lw * S))

    def text(self, xy, s, sz, fill):
        f = font(sz)
        bb = self.d.textbbox((0, 0), s, font=f)
        self.d.text((xy[0] * S - (bb[2] - bb[0]) / 2, xy[1] * S - (bb[3] - bb[1]) / 2 - bb[1]), s, font=f, fill=fill)

    def sprite(self, img, cx, cy, deg=0, scale=1.0):
        w = max(1, int(img.width * S * scale)); h = max(1, int(img.height * S * scale))
        sp = img.resize((w, h), Image.LANCZOS)
        if deg:
            sp = sp.rotate(deg, resample=Image.BICUBIC, expand=True)
        self.im.alpha_composite(sp, (int(cx * S - sp.width / 2), int(cy * S - sp.height / 2)))


# ----------------------------------------------------------------- the table
def wood():
    img = np.zeros((H * S, W * S, 3), dtype=np.float32)
    base = np.array([208, 160, 108], dtype=np.float32)
    ph = 86 * S
    for i in range(0, H * S, ph):
        tint = np.array([rnd.uniform(-9, 9), rnd.uniform(-8, 8), rnd.uniform(-7, 7)], dtype=np.float32)
        img[i:i + ph] = base + tint
    # long streaky grain: noise stretched horizontally, at two scales
    for rows, cols, amp in ((H * S // 3, 14, 11), (H * S // 1, 40, 7), (H * S // 5, 6, 9)):
        n = np.random.rand(rows, cols).astype(np.float32)
        n = np.array(Image.fromarray((n * 255).astype(np.uint8)).resize((W * S, H * S), Image.BICUBIC), dtype=np.float32) / 255.0
        img += ((n - 0.5) * 2 * amp)[:, :, None]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    for i in range(ph, H * S, ph):                       # plank seams
        d.line([(0, i), (W * S, i)], fill=(150, 100, 70, 255), width=3 * S // 2)
        d.line([(0, i + 3 * S // 2), (W * S, i + 3 * S // 2)], fill=(236, 196, 150, 255), width=S)
    for row in range(0, H * S // ph + 1):               # end joints, staggered
        x = ((row * 331 + 170) % (W * S - 400 * S)) + 200 * S
        d.line([(x, row * ph), (x, row * ph + ph)], fill=(150, 100, 70, 255), width=3 * S // 2)
    for _ in range(9):                                   # knots
        x, y = rnd.randint(40, W - 40) * S, rnd.randint(30, H - 30) * S
        for k in range(4):
            r = (14 - k * 3) * S
            d.ellipse([x - r * 1.9, y - r * 0.8, x + r * 1.9, y + r * 0.8], outline=(176, 126, 90, 150), width=S)
    return im


def vignette(im):
    w, h = im.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    a = np.clip((d - 0.55) / 0.75, 0, 1) ** 1.6 * 120
    ov = Image.new("RGBA", im.size, (92, 56, 28, 0))
    ov.putalpha(Image.fromarray(a.astype(np.uint8)))
    im.alpha_composite(ov)


def drop(base, layer, rot=0, c=(0, 0), shadow=True, sh_off=(4, 7), sh_blur=5, sh_a=0.42):
    im = layer.im
    if rot:
        im = im.rotate(rot, center=(c[0] * S, c[1] * S), resample=Image.BICUBIC)
    if shadow:
        a = im.split()[3].filter(ImageFilter.GaussianBlur(sh_blur * S))
        a = a.point(lambda v: int(v * sh_a))
        a = ImageChops.offset(a, int(sh_off[0] * S), int(sh_off[1] * S))
        sh = Image.new("RGBA", im.size, (70, 40, 26, 0))
        sh.putalpha(a)
        base.alpha_composite(sh)
    base.alpha_composite(im)


def item(base, fn, rot=0, shadow=True, **kw):
    L = Layer()
    c = fn(L)
    drop(base, L, rot, c or (W / 2, H / 2), shadow, **kw)


# --------------------------------------------------------------------- items
def whisk_img(n=150):
    return mb.whisk(n)


def mixing_bowl(cx, cy, R, whisk_deg=-25):
    def f(L):
        L.circle(cx, cy, R, (248, 240, 242, 255), OUT, 3)
        L.circle(cx, cy, R - 5, PINKC)
        for i in range(20):                                       # polka dots on the rim
            a = i / 20 * math.tau
            L.circle(cx + math.cos(a) * (R - 11), cy + math.sin(a) * (R - 11), 2.6, CREAM)
        L.circle(cx, cy, R - 18, (250, 244, 244, 255), OUT, 2)
        L.circle(cx, cy, R - 25, (255, 224, 192, 255))             # batter
        L.circle(cx, cy, R - 25, None, (232, 190, 150, 255), 2)
        for k, rr in enumerate((0.62, 0.4, 0.2)):                  # whisk swirls in the batter
            R2 = (R - 25) * rr
            L.arc((cx - R2, cy - R2, cx + R2, cy + R2), 20 + k * 70, 250 + k * 70, (255, 244, 224, 255), 3)
        L.ellipse((cx - R * 0.55, cy - R * 0.62, cx - R * 0.15, cy - R * 0.42), (255, 255, 255, 120))
        L.sprite(whisk_img(), cx + R * 0.35, cy - R * 0.1, whisk_deg, 0.95)
        return (cx, cy)
    return f


def flour_bowl(cx, cy, R):
    def f(L):
        L.circle(cx, cy, R, (232, 240, 246, 255), OUT, 3)
        L.circle(cx, cy, R - 5, (170, 206, 232, 255))
        L.circle(cx, cy, R - 14, (238, 246, 252, 255), OUT, 2)
        L.circle(cx, cy, R - 20, (255, 253, 248, 255))              # flour
        for _ in range(26):                                        # texture
            a, r = rnd.uniform(0, math.tau), rnd.uniform(0, R - 24)
            L.circle(cx + math.cos(a) * r, cy + math.sin(a) * r, rnd.uniform(1, 2.6), (236, 230, 220, 255))
        L.ellipse((cx - R * 0.45, cy - R * 0.5, cx + R * 0.1, cy - R * 0.1), (255, 255, 255, 255))
        # scoop
        L.rrect((cx + R * 0.05, cy - R * 0.1, cx + R * 1.15, cy + R * 0.12), 5, (226, 178, 124, 255), OUT, 2)
        L.circle(cx + R * 0.1, cy, R * 0.34, (232, 186, 132, 255), OUT, 2)
        L.circle(cx + R * 0.1, cy, R * 0.24, (255, 253, 248, 255))
        return (cx, cy)
    return f


def sugar_bag(cx, cy):
    def f(L):
        w, h = 96, 128
        x0, y0 = cx - w / 2, cy - h / 2
        L.rrect((x0, y0, x0 + w, y0 + h), 6, (251, 247, 240, 255), OUT, 3)
        L.poly([(x0 + 3, y0 + 3), (x0 + w - 3, y0 + 3), (x0 + w - 3, y0 + 18), (x0 + 3, y0 + 18)], (244, 226, 216, 255))
        for i in range(10):                                         # crimped top
            L.line([(x0 + 6 + i * 9, y0 + 4), (x0 + 6 + i * 9, y0 + 17)], (226, 196, 184, 255), 2)
        L.rrect((x0 + 10, y0 + 40, x0 + w - 10, y0 + 90), 10, PINKL, PINKC, 2)
        L.text((cx, cy + 4), "SUGAR", 15, (150, 72, 88, 255))
        L.text((cx, cy + 22), "pure & sweet", 8, (190, 120, 130, 255))
        L.circle(cx - 30, cy - 36, 4, PINKC); L.circle(cx + 30, cy - 36, 4, PINKC)
        L.ellipse((x0 + 8, y0 + 24, x0 + 24, y0 + 36), (255, 255, 255, 140))
        return (cx, cy)
    return f


def cubes(cx, cy):
    def f(L):
        for dx, dy, a in ((0, 0, 0), (26, 8, 0), (12, 28, 0), (-14, 22, 0)):
            x, y = cx + dx, cy + dy
            L.rrect((x - 11, y - 11, x + 11, y + 11), 3, (255, 253, 250, 255), (206, 192, 184, 255), 2)
            L.line([(x - 7, y - 6), (x + 3, y - 6)], (255, 255, 255, 255), 2)
            for k in range(5):
                L.circle(x + rnd.uniform(-9, 9), y + rnd.uniform(-9, 9), 0.8, (226, 214, 206, 255))
        return (cx, cy)
    return f


def strawberries(cx, cy):
    def f(L):
        for dx, dy, sz, deg in ((-38, 8, 74, 20), (30, 18, 70, -25), (-4, -30, 66, 80), (50, -26, 56, -60)):
            L.sprite(mb.strawberry(sz), cx + dx, cy + dy, deg)
        L.sprite(mb.leaf(36), cx - 62, cy - 22, 140)
        L.sprite(mb.blossom(34), cx - 62, cy + 40, 0)
        return (cx, cy)
    return f


def strawberry_half(cx, cy, deg):
    def f(L):
        pts = []
        for i in range(72):
            t = i / 72 * math.tau
            yn = -math.cos(t)
            w = 30 * math.sin(t) * (1.0 - 0.34 * (yn + 1) / 2)
            pts.append((cx + w, cy + yn * 34))
        L.poly(pts, (232, 78, 98, 255), OUT, 2.5)
        inner = [(cx + (x - cx) * 0.74, cy + (y - cy) * 0.74 + 1) for x, y in pts]
        L.poly(inner, (252, 160, 170, 255))
        core = [(cx + (x - cx) * 0.34, cy + (y - cy) * 0.5 + 1) for x, y in pts]
        L.poly(core, (255, 232, 232, 255))
        for k in range(6):
            a = math.radians(-70 + k * 28)
            L.line([(cx + math.cos(a) * 8, cy + 4 + math.sin(a) * 8), (cx + math.cos(a) * 22, cy + 6 + math.sin(a) * 24)], (255, 214, 220, 255), 1.5)
        L.sprite(mb.leaf(24), cx, cy - 34, 110)
        return (cx, cy)
    return f


def eggs(cx, cy):
    def f(L):
        for dx, dy, deg in ((-34, 6, 10), (22, -14, -20), (26, 36, 35)):
            x, y = cx + dx, cy + dy
            L.ellipse((x - 20, y - 26, x + 20, y + 26), (246, 222, 186, 255), OUT, 3)
            L.ellipse((x - 12, y - 19, x - 3, y - 6), (255, 248, 232, 255))
            L.circle(x + 7, y + 10, 1.4, (214, 180, 140, 255)); L.circle(x - 4, y + 16, 1.2, (214, 180, 140, 255))
        return (cx, cy)
    return f


def cupcake_tin(cx, cy):
    def f(L):
        w, h = 168, 112
        L.rrect((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 12, STEEL, STEEL_D, 3)
        L.rrect((cx - w / 2 + 6, cy - h / 2 + 6, cx + w / 2 - 6, cy + h / 2 - 6), 8, None, (244, 248, 252, 255), 2)
        spots = [(cx - 52 + i * 52, cy - 27 + j * 54) for j in range(2) for i in range(3)]
        for n, (x, y) in enumerate(spots):
            L.circle(x, y, 24, STEEL_D)
            L.circle(x, y, 21, (206, 212, 224, 255))
            if n in (0, 4):                                          # paper-lined, frosted cupcakes
                L.circle(x, y, 21, (252, 226, 230, 255), OUT, 2)
                for k in range(12):
                    a = k / 12 * math.tau
                    L.line([(x + math.cos(a) * 14, y + math.sin(a) * 14), (x + math.cos(a) * 21, y + math.sin(a) * 21)], PINKC, 2)
                L.circle(x, y, 15, CREAM, OUT, 2)
                L.circle(x, y, 10, (255, 242, 244, 255), (226, 170, 182, 255), 1.5)
                L.circle(x, y, 5, CREAM, (226, 170, 182, 255), 1.5)
                L.circle(x + 1, y - 1, 3.4, (232, 70, 94, 255), OUT, 1)
            elif n == 2:
                L.circle(x, y, 21, (252, 226, 230, 255), PINKC, 2)
        return (cx, cy)
    return f


def butter(cx, cy):
    def f(L):
        L.rrect((cx - 46, cy - 24, cx + 46, cy + 24), 6, BUTTER_C, (214, 176, 80, 255), 3)
        L.rrect((cx - 46, cy - 24, cx - 10, cy + 24), 6, (240, 240, 244, 255), (176, 180, 194, 255), 3)   # foil
        L.line([(cx - 40, cy - 14), (cx - 16, cy - 14)], (255, 255, 255, 255), 2)
        L.rrect((cx + 4, cy - 17, cx + 40, cy - 8), 3, (255, 248, 190, 255))
        # knife
        L.rrect((cx - 20, cy + 34, cx + 56, cy + 46), 4, STEEL, STEEL_D, 2)
        L.rrect((cx + 56, cy + 33, cx + 96, cy + 47), 6, (226, 178, 124, 255), OUT, 2)
        return (cx, cy)
    return f


def measuring_cups(cx, cy):
    def f(L):
        for i, (r, col) in enumerate(((30, (248, 190, 200, 255)), (24, (198, 226, 214, 255)), (18, (252, 232, 160, 255)))):
            x = cx + i * 4 - 28 + i * 40
            y = cy + (2 - i) * 6
            L.rrect((x - 4, y + r - 4, x + 5, y + r + 40), 4, STEEL, STEEL_D, 2)
            L.circle(x, y, r, col, OUT, 3)
            L.circle(x, y, r - 5, tuple(min(255, v + 18) for v in col[:3]) + (255,), None)
            L.ellipse((x - r * 0.55, y - r * 0.6, x - r * 0.1, y - r * 0.25), (255, 255, 255, 150))
        return (cx, cy)
    return f


def heart_cutter(cx, cy):
    def f(L):
        pts = []
        for i in range(80):
            t = i / 80 * math.tau
            pts.append((cx + 16 * math.sin(t) ** 3 * 1.6, cy - (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * 1.6))
        L.poly(pts, None, (210, 170, 120, 255), 6)
        L.poly(pts, None, (240, 206, 150, 255), 3)
        return (cx, cy)
    return f


def gingham(cx, cy, size, deg):
    def f(L):
        sq = 20
        L.d.rectangle([(cx - size / 2) * S, (cy - size / 2) * S, (cx + size / 2) * S, (cy + size / 2) * S], fill=(255, 250, 244, 255))
        n = int(size // sq)
        for j in range(n + 1):
            for i in range(n + 1):
                x0, y0 = cx - size / 2 + i * sq, cy - size / 2 + j * sq
                if (i + j) % 2 == 0:
                    L.d.rectangle([x0 * S, y0 * S, (x0 + sq) * S, (y0 + sq) * S], fill=(250, 190, 198, 200))
                elif i % 2 == 0:
                    pass
        # clip to the square
        mask = Image.new("L", L.im.size, 0)
        ImageDraw.Draw(mask).rectangle([(cx - size / 2) * S, (cy - size / 2) * S, (cx + size / 2) * S, (cy + size / 2) * S], fill=255)
        L.im.putalpha(ImageChops.multiply(L.im.split()[3], mask))
        L.d = ImageDraw.Draw(L.im)
        L.d.rectangle([(cx - size / 2) * S, (cy - size / 2) * S, (cx + size / 2) * S, (cy + size / 2) * S], outline=(230, 160, 170, 255), width=3 * S)
        return (cx, cy)
    return f


def sprites(name, cx, cy, size):
    def f(L):
        img = getattr(mb, name)(size)
        L.sprite(img, cx, cy, 0)
        return (cx, cy)
    return f


def sprinkle_scatter(base, region, n):
    L = Layer()
    cols = [(240, 140, 150), (252, 224, 120), (190, 226, 205), (200, 185, 225), (255, 255, 255)]
    x0, y0, x1, y1 = region
    for _ in range(n):
        x, y, a = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(0, math.tau)
        c = rnd.choice(cols)
        dx, dy = math.cos(a) * 3.4, math.sin(a) * 3.4
        L.line([(x - dx, y - dy), (x + dx, y + dy)], c + (255,), 2.2)
    drop(base, L, shadow=True, sh_off=(1, 2), sh_blur=1, sh_a=0.4)


def flour_dust(base, cx, cy, r, n):
    L = Layer()
    for _ in range(n):
        a, d = rnd.uniform(0, math.tau), abs(rnd.gauss(0, r / 2))
        L.circle(cx + math.cos(a) * d, cy + math.sin(a) * d * 0.7, rnd.uniform(0.8, 3.4), (255, 252, 244, rnd.randint(90, 210)))
    base.alpha_composite(L.im.filter(ImageFilter.GaussianBlur(0.6 * S)))


# ------------------------------------------------------------ baking paper
def paper(base):
    x0, y0, x1, y1 = 262, 214, 698, 604
    L = Layer()
    L.rrect((x0, y0, x1, y1), 14, (255, 248, 230, 255), (214, 186, 150, 255), 3)
    L.rrect((x0 + 10, y0 + 10, x1 - 10, y1 - 10), 9, None, (238, 214, 178, 255), 2)
    # soft pink stitched inner line
    steps = 120
    for i in range(0, steps, 2):
        pass
    # faint recipe doodles
    for _ in range(26):
        x, y = rnd.uniform(x0 + 28, x1 - 28), rnd.uniform(y0 + 28, y1 - 28)
        k = rnd.choice("shw*s")
        c = (232, 208, 176, 255)
        if k == "h":
            L.poly([(x, y + 6), (x - 7, y - 2), (x - 3, y - 7), (x, y - 3), (x + 3, y - 7), (x + 7, y - 2)], None, c, 1.6)
        elif k == "s":
            L.poly([(x, y - 8), (x + 2.5, y - 2.5), (x + 8, y), (x + 2.5, y + 2.5), (x, y + 8), (x - 2.5, y + 2.5), (x - 8, y), (x - 2.5, y - 2.5)], None, c, 1.4)
        elif k == "w":
            L.line([(x, y + 8), (x, y - 8)], c, 1.6)
            for j in range(3):
                L.line([(x, y - 2 + j * 4), (x - 5, y - 6 + j * 4)], c, 1.4)
                L.line([(x, y - 2 + j * 4), (x + 5, y - 6 + j * 4)], c, 1.4)
        else:
            L.circle(x, y, 2, None, c, 1.4)
    drop(base, L, sh_off=(3, 6), sh_blur=4, sh_a=0.5)
    # curled corners (bottom-left and top-right) for a hand-laid look
    for (cx, cy, flip) in ((x0 + 20, y1 - 20, 0), (x1 - 20, y0 + 20, 1)):
        C = Layer()
        if flip == 0:
            C.poly([(cx - 20, cy + 20), (cx - 20, cy - 10), (cx + 10, cy + 20)], (240, 226, 196, 255), (214, 186, 150, 255), 2)
        else:
            C.poly([(cx + 20, cy - 20), (cx + 20, cy + 10), (cx - 10, cy - 20)], (240, 226, 196, 255), (214, 186, 150, 255), 2)
        drop(base, C, sh_off=(2, 3), sh_blur=2, sh_a=0.4)


def build(with_paper):
    base = wood()
    item(base, gingham(70, 40, 170, 0), rot=18, c=(70, 40), sh_blur=4) if False else None
    # gingham napkins tucked in two corners
    L = Layer(); gingham(930, 600, 190, 0)(L); drop(base, L, rot=-28, c=(930 * 1, 600 * 1), sh_off=(2, 4), sh_blur=3)
    L = Layer(); gingham(24, 24, 170, 0)(L); drop(base, L, rot=20, c=(24, 24), sh_off=(2, 4), sh_blur=3)
    vignette(base)
    if with_paper:
        paper(base)

    for reg, n in (((20, 190, 250, 620), 26), ((700, 180, 940, 620), 26), ((20, 20, 260, 230), 10), ((700, 20, 940, 190), 10)):
        sprinkle_scatter(base, reg, n)
    flour_dust(base, 852, 150, 54, 90)
    flour_dust(base, 100, 330, 40, 60)
    flour_dust(base, 740, 560, 34, 40)
    # LEFT side
    item(base, mixing_bowl(112, 128, 104, -32))
    item(base, sugar_bag(92, 338), rot=-12, **{})
    item(base, cubes(188, 292))
    item(base, strawberries(112, 520))
    item(base, strawberry_half(214, 470, 0), rot=25)
    item(base, measuring_cups(200, 592), rot=-8)
    item(base, sprites("rolling_pin", 62, 420, 190), rot=62)
    # RIGHT side
    item(base, flour_bowl(852, 112, 82))
    item(base, eggs(868, 292))
    item(base, cupcake_tin(836, 462), rot=-9)
    item(base, butter(758, 590), rot=-6)
    item(base, heart_cutter(766, 262))
    item(base, strawberry_half(918, 372, 0), rot=-30)
    item(base, sprites("piping_bag", 738, 70, 120), rot=48)
    item(base, sprites("spoon", 912, 520, 130), rot=30)
    vignette_soft = Image.new("RGBA", base.size, (0, 0, 0, 0))
    return base.resize((W, H), Image.LANCZOS).convert("RGB")


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    build(False).save(os.path.join(OUTDIR, "table.png"), optimize=True)
    build(True).save(os.path.join(OUTDIR, "table_paper.png"), optimize=True)
    print("saved")
