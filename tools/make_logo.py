"""Makes assets/ui/logo.png - the 'Little Whisk' title with a baking whisk.

Style: calligraphic pixel lettering (inspired by the 'Little Bitsy' reference),
swirls and stars.  Run:  python tools/make_logo.py   (needs Pillow)
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_borders as mb  # reuse the whisk sprite

FONT_CANDIDATES = [
    os.path.join(HERE, "..", "fonts", "LittleBitsy.ttf"),   # if you ever add the real font, it is used
    "/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyrechorus-mediumitalic.otf",
    "C:/Windows/Fonts/seguisli.ttf",
    "C:/Windows/Fonts/georgiai.ttf",
]
OUTDIR = os.path.join(HERE, "..", "assets", "ui")

G = 2          # final px per grid px (the chunky pixel size)
GW, GH = 300, 92   # logo size in grid pixels  -> 600 x 184 on screen
CREAM = (255, 249, 236, 255)
INK = (122, 58, 70, 255)      # deep strawberry-brown outline
SHADE = (236, 176, 186, 255)  # pink shading inside letters
SHADOW = (92, 44, 56, 120)
GOLD = (246, 208, 120, 255)


def font(size):
    for f in FONT_CANDIDATES:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def pixel_text(text, size):
    """Text as a hard-edged (no anti-alias) mask on the pixel grid."""
    big = 4
    f = font(size * big)
    tmp = Image.new("L", (GW * big, GH * big), 0)
    d = ImageDraw.Draw(tmp)
    bb = d.textbbox((0, 0), text, font=f, stroke_width=big)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((GW * big - w) / 2 - bb[0] - 14 * big, (GH * big - h) / 2 - bb[1] + 2 * big), text, font=f, fill=255,
           stroke_width=int(big * 0.9), stroke_fill=255)
    small = tmp.resize((GW, GH), Image.BOX).point(lambda v: 255 if v > 118 else 0)
    return small


def outline(mask, r=1):
    grown = mask.filter(ImageFilter.MaxFilter(2 * r + 1))
    return grown


def swirl(draw_mask, pts, width=1):
    d = ImageDraw.Draw(draw_mask)
    d.line(pts, fill=255, width=width, joint="curve")


def bezier(p0, p1, p2, p3, n=60):
    out = []
    for i in range(n + 1):
        t = i / n
        a = (1 - t) ** 3; b = 3 * (1 - t) ** 2 * t; c = 3 * (1 - t) * t ** 2; d = t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def star(d, x, y, r, fill):
    d.polygon([(x, y - r), (x + 1, y - 1), (x + r, y), (x + 1, y + 1), (x, y + r), (x - 1, y + 1), (x - r, y), (x - 1, y - 1)], fill=fill)


def build():
    text = pixel_text("Little Whisk", 56)
    # flourishes (left swirl under L, right swirl over k) as masks
    sw = Image.new("L", (GW, GH), 0)
    swirl(sw, bezier((10, 66), (22, 84), (60, 90), (92, 80)), 2)
    swirl(sw, bezier((92, 80), (104, 76), (108, 70), (100, 69)), 1)
    swirl(sw, bezier((8, 24), (14, 8), (34, 6), (40, 14)), 2)
    swirl(sw, bezier((40, 14), (44, 20), (36, 24), (33, 19)), 1)
    swirl(sw, bezier((190, 82), (230, 90), (262, 84), (286, 70)), 2)
    swirl(sw, bezier((286, 70), (292, 64), (288, 58), (283, 62)), 1)
    sw = sw.point(lambda v: 255 if v > 90 else 0)

    body = ImageChops.lighter(text, sw)
    edge = outline(body, 1)
    edge2 = outline(body, 2)

    im = Image.new("RGBA", (GW, GH), (0, 0, 0, 0))
    # drop shadow (offset down-right)
    sh = Image.new("RGBA", (GW, GH), (0, 0, 0, 0))
    sh.paste(SHADOW, (2, 3), edge2)
    im.alpha_composite(sh)
    im.paste(INK, (0, 0), edge)
    im.paste(CREAM, (0, 0), body)
    # strawberry-pink shading on the lower third of the letters + a bright top edge
    low = Image.new("L", (GW, GH), 0)
    ImageDraw.Draw(low).rectangle([0, int(GH * 0.58), GW, GH], fill=255)
    shade = ImageChops.multiply(body, low)
    im.paste(SHADE, (0, 0), shade)
    d = ImageDraw.Draw(im)
    # stars + sparkles
    for (x, y, r) in [(48, 8, 3), (262, 10, 4), (282, 26, 2), (12, 46, 2), (150, 6, 2), (292, 80, 2)]:
        star(d, x, y, r, GOLD)
        star(d, x, y, max(1, r - 2), CREAM)
    return im


def whisk_sprite():
    """Big whisk, pixelated and outlined to match the lettering."""
    old_u = mb.U
    mb.U = 1.0
    w = mb.whisk(120)
    mb.U = old_u
    w = w.resize((84, 84), Image.LANCZOS).rotate(-34, resample=Image.BICUBIC, expand=True)
    a = w.split()[3].point(lambda v: 255 if v > 110 else 0)
    w.putalpha(a)
    pad = Image.new("RGBA", (w.width + 6, w.height + 6), (0, 0, 0, 0))
    pad.alpha_composite(w, (3, 3))
    a = pad.split()[3]
    edge = a.filter(ImageFilter.MaxFilter(3))
    out = Image.new("RGBA", pad.size, (0, 0, 0, 0))
    out.paste(INK, (0, 0), edge)
    out.alpha_composite(pad)
    return out


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    logo = build()
    wk = whisk_sprite()
    canvas = Image.new("RGBA", (GW + 60, GH + 6), (0, 0, 0, 0))
    canvas.alpha_composite(logo, (0, 6))
    canvas.alpha_composite(wk, (GW - 28, 0))
    d = ImageDraw.Draw(canvas)
    # cream puffs / flour dots falling from the whisk
    for (x, y, r) in [(GW + 6, 86, 3), (GW + 20, 92, 2), (GW + 34, 84, 3), (GW + 46, 90, 2)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=CREAM, outline=INK)
    canvas = canvas.resize((canvas.width * G, canvas.height * G), Image.NEAREST)
    canvas.save(os.path.join(OUTDIR, "logo.png"))
    print("logo", canvas.size)


if __name__ == "__main__":
    main()
