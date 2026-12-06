"""Kitchen stations (stove / toaster / blender) drawn in a soft "pencil" style.

Everything is drawn ONCE at 3x size with wobbly ink outlines + hatching, then
smooth-scaled down and cached, so it looks hand-drawn and slightly 3D
(top face + front face + shaded side face) instead of pixelated.
"""
import math
import random

import pygame

from recipes import STATION

S = 3                       # supersampling factor
INK = (112, 78, 62)         # pencil line colour
INK_SOFT = (160, 124, 104)  # lighter second stroke

OX, OY, KW, KH = 0, 0, 490, 490      # the scene is drawn straight in screen coordinates
SHIFT = 0
RUN_DY = 6        # the stove run + appliances sit against the wall (design y + 6 = screen y)
CTR_DY = 64       # the serving counter (design y + 64 = screen y)

# where the player stands to use each station (canvas coords)
STATIONS = {
    "stove": dict(stand=(86, 262), mark=(84, 128), label="stove"),
    "toaster": dict(stand=(188, 262), mark=(188, 98), label="toaster"),
    "blender": dict(stand=(270, 262), mark=(310, 124), label="blender"),
}
USE_RANGE = 62


# ----------------------------------------------------------------- pen
def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def rr_pts(x, y, w, h, r, n=5):
    pts = []
    for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0),
                       (x + r, y + h - r, 90), (x + r, y + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return pts


def ell_pts(cx, cy, rx, ry, n=40):
    return [(cx + math.cos(2 * math.pi * i / n) * rx,
             cy + math.sin(2 * math.pi * i / n) * ry) for i in range(n)]


def rot_pts(cx, cy, rx, ry, ang, n=14):
    ca, sa = math.cos(ang), math.sin(ang)
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = math.cos(t) * rx, math.sin(t) * ry
        out.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return out


class Pen:
    def __init__(self, w, h, ox=0, oy=0, seed=3):
        self.w, self.h, self.ox, self.oy = w, h, ox, oy
        self.s = pygame.Surface((w * S, h * S), pygame.SRCALPHA)
        self.rng = random.Random(seed)

    def P(self, pts):
        return [((x - self.ox) * S, (y - self.oy) * S) for x, y in pts]

    def done(self):
        return pygame.transform.smoothscale(self.s, (self.w, self.h))

    # --- strokes
    def _wobble(self, pts, closed, amp):
        out = []
        n = len(pts)
        for i in range(n if closed else n - 1):
            a, b = pts[i], pts[(i + 1) % n]
            d = math.hypot(b[0] - a[0], b[1] - a[1])
            k = max(1, int(d / (7 * S)))
            for j in range(k):
                t = j / k
                out.append((a[0] + (b[0] - a[0]) * t + self.rng.uniform(-amp, amp) * S,
                            a[1] + (b[1] - a[1]) * t + self.rng.uniform(-amp, amp) * S))
        out.append(pts[0] if closed else pts[-1])
        return out

    def stroke(self, pts, lw=1.5, col=INK, closed=False, double=True):
        pp = self.P(pts)
        if double:
            w2 = self._wobble(pp, closed, 0.7)
            pygame.draw.lines(self.s, INK_SOFT, closed, w2, max(1, int(lw * 0.8 * S)))
        w1 = self._wobble(pp, closed, 0.35)
        pygame.draw.lines(self.s, col, closed, w1, max(1, int(lw * S)))

    def _masked(self, pts, painter):
        pp = self.P(pts)
        xs = [p[0] for p in pp]
        ys = [p[1] for p in pp]
        x0, y0 = max(0, int(min(xs)) - 2), max(0, int(min(ys)) - 2)
        x1, y1 = min(self.s.get_width(), int(max(xs)) + 3), min(self.s.get_height(), int(max(ys)) + 3)
        if x1 <= x0 or y1 <= y0:
            return
        bw, bh = x1 - x0, y1 - y0
        layer = pygame.Surface((bw, bh), pygame.SRCALPHA)
        painter(layer, bw, bh)
        mask = pygame.Surface((bw, bh), pygame.SRCALPHA)
        pygame.draw.polygon(mask, (255, 255, 255, 255), [(x - x0, y - y0) for x, y in pp])
        layer.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        self.s.blit(layer, (x0, y0))

    def shape(self, pts, c1, c2=None, lw=1.5, ink=True, hatch=0, hatch_col=INK, hole=None):
        """Filled polygon with a top->bottom gradient, wobbly outline, optional hatching."""
        c2 = c2 or c1

        def grad(layer, bw, bh):
            for yy in range(bh):
                pygame.draw.line(layer, _mix(c1, c2, yy / max(1, bh - 1)) + (255,), (0, yy), (bw, yy))
        self._masked(pts, grad)
        if hatch:
            self.hatch(pts, hatch, hatch_col)
        if ink:
            self.stroke(pts, lw, closed=True)

    def hatch(self, pts, alpha=70, col=INK, gap=4.0, slant=1.0):
        def lines(layer, bw, bh):
            step = int(gap * S)
            for k in range(-bh, bw + bh, step):
                pygame.draw.line(layer, col + (alpha,), (k, bh), (k + int(bh * slant), 0), max(1, S // 2 + 1))
        self._masked(pts, lines)

    def line(self, a, b, lw=1.2, col=INK):
        self.stroke([a, b], lw, col, closed=False, double=False)

    def dot(self, x, y, r, col):
        pygame.draw.circle(self.s, col, (int((x - self.ox) * S), int((y - self.oy) * S)), max(1, int(r * S)))

    def ellipse(self, cx, cy, rx, ry, c1, c2=None, lw=1.4, hatch=0):
        self.shape(ell_pts(cx, cy, rx, ry), c1, c2, lw, hatch=hatch)

    def rrect(self, x, y, w, h, r, c1, c2=None, lw=1.5, hatch=0):
        self.shape(rr_pts(x, y, w, h, r), c1, c2, lw, hatch=hatch)

    def soft_shadow(self, cx, cy, rx, ry, alpha=60):
        sh = pygame.Surface((int(rx * 2 * S) + 4, int(ry * 2 * S) + 4), pygame.SRCALPHA)
        for i in range(6):
            k = 1 - i / 6
            pygame.draw.ellipse(sh, (110, 70, 55, int(alpha / 6 * 1.6)),
                                (int(rx * S * (1 - k)), int(ry * S * (1 - k)),
                                 int(rx * 2 * S * k) + 2, int(ry * 2 * S * k) + 2))
        self.s.blit(sh, (int((cx - self.ox - rx) * S), int((cy - self.oy - ry) * S)))

    def box(self, x, y, w, h, dx, dy, front, top, side, r=5, lw=1.5, hatch_side=80):
        """Chunky box with depth: front face, top face and shaded right face."""
        sidep = [(x + w, y + 2), (x + w + dx, y - dy + 2), (x + w + dx, y + h - dy - 2), (x + w, y + h - 2)]
        topp = [(x + 2, y), (x + w, y), (x + w + dx, y - dy), (x + dx + 2, y - dy)]
        self.shape(sidep, side[0], side[1], lw, hatch=hatch_side)
        self.shape(topp, top[0], top[1], lw)
        self.rrect(x, y, w, h, r, front[0], front[1], lw)
        return topp


    def fbox(self, x, y, w, h, depth, front, top, r=5, lw=1.5, inset=None):
        """Front-view box: the face toward the player + a shallow top face seen from a
        little above (no sideways slant), so it still looks 3D but squares up with the room."""
        ins = depth * 0.32 if inset is None else inset
        topp = [(x, y), (x + w, y), (x + w - ins, y - depth), (x + ins, y - depth)]
        self.shape(topp, top[0], top[1], lw)
        self.rrect(x, y, w, h, r, front[0], front[1], lw)
        return topp


# ----------------------------------------------------------------- scene
def _build_scene():
    p = Pen(KW, KH, OX, OY, seed=11)
    p.oy = -RUN_DY          # stove run + appliances: pushed up against the wall

    # floor shadows
    p.soft_shadow(170, 210, 150, 8, 70)

    # ---------------- back wall decor: utensil rack, dried herbs, plant shelf
    steel = ((190, 198, 208), (150, 158, 170))
    wood_ = ((232, 196, 150), (206, 168, 124))
    p.ox = -160                      # utensil rack: moved right so it does not hide behind the toaster
    p.rrect(158, 76, 66, 5, 2, wood_[0], wood_[1], 1.3)
    p.line((170, 81), (170, 98), 1.6, (140, 146, 158))
    p.ellipse(170, 102, 5, 4.2, steel[0], steel[1], 1.1)
    p.line((186, 81), (186, 95), 1.6, (140, 146, 158))
    p.rrect(181, 94, 10, 13, 2, steel[0], steel[1], 1.1)
    p.line((204, 81), (204, 92), 1.6, (140, 146, 158))
    p.stroke(ell_pts(204, 100, 4, 8, 12), 1.1, closed=True, double=False)
    p.line((204, 92), (204, 108), 1.0)
    p.ox = -64                       # dried herbs
    p.rrect(332, 76, 74, 4, 2, wood_[0], wood_[1], 1.2)
    for hx in (348, 370):
        p.line((hx, 80), (hx, 90), 1.2)
        for ox_, oy_, ang in ((-5, 98, 0.45), (5, 98, -0.45), (0, 103, 0.0), (-3, 92, 0.25), (3, 92, -0.25)):
            p.shape(rot_pts(hx + ox_, oy_, 3.2, 8, ang), (150, 184, 120), (110, 150, 92), 1.0)
        p.dot(hx, 90, 2.2, (240, 150, 160))
    p.line((394, 80), (394, 86), 1.0)
    p.rrect(387, 86, 15, 20, 2, (255, 246, 226), (240, 226, 196), 1.1)
    p.line((390, 92), (399, 92), 0.8)
    p.line((390, 96), (397, 96), 0.8)
    p.line((390, 100), (399, 100), 0.8)
    p.ox = -66                       # plant shelf
    p.rrect(414, 100, 66, 5, 2, wood_[0], wood_[1], 1.3)
    p.line((420, 105), (420, 111), 1.2)
    p.line((474, 105), (474, 111), 1.2)
    p.shape([(422, 88), (438, 88), (436, 100), (424, 100)], (226, 150, 118), (198, 118, 92), 1.2)
    for ang in (-0.7, -0.25, 0.2, 0.7):
        p.shape(rot_pts(430 + ang * 9, 82, 3, 8, ang), (130, 180, 120), (96, 150, 92), 1.0)
    p.shape([(446, 90), (462, 90), (460, 100), (448, 100)], (255, 252, 246), (236, 226, 220), 1.2)
    for dx_ in (-6, -2, 2, 6):
        p.shape([(454 + dx_ - 2, 90), (454 + dx_ * 1.6, 76), (454 + dx_ + 2, 90)], (120, 176, 126), (92, 148, 100), 0.9)

    p.ox = 0
    # ---------------- ONE continuous counter run, front view, flush against the wall
    DY, INS = 20, 6
    run_r, fy, fh = 312, 160, 48
    cxm = (26 + run_r) / 2.0

    def bx(x):                      # back edge is a touch narrower -> gentle perspective
        return x + (cxm - x) * INS / (cxm - 26)
    # hood + chimney on the wall above the stove
    p.rrect(68, 76, 28, 24, 4, (206, 220, 218), (176, 194, 194), 1.3)
    p.shape([(34, 114), (130, 114), (116, 96), (48, 96)], (210, 224, 222), (172, 190, 190), 1.5, hatch=40)
    p.line((38, 111), (126, 111), 1.0)
    p.dot(60, 105, 2, (255, 226, 160))
    p.dot(104, 105, 2, (255, 226, 160))
    # top face of the whole run, slate hob over the stove part
    p.shape([(26, fy), (run_r, fy), (bx(run_r), fy - DY), (bx(26), fy - DY)], (255, 247, 234), (247, 232, 210), 1.5)
    p.shape([(26, fy), (138, fy), (bx(138), fy - DY), (bx(26), fy - DY)], (150, 170, 168), (118, 138, 138), 1.5)
    # counter front + doors
    p.rrect(138, fy, run_r - 138, fh, 4, (252, 228, 218), (236, 202, 192), 1.5)
    for dx_ in (0, 52, 104):
        p.rrect(144 + dx_, 168, 50, 34, 5, (255, 238, 230), (244, 214, 206), 1.1)
        p.dot(188 + dx_, 185, 1.8, INK)
    p.hatch(rr_pts(138, fy, run_r - 138, fh, 4), 28, gap=5)
    # little toe-kick so the run looks like it stands on the floor
    p.rrect(30, fy + fh, run_r - 30, 5, 2, (214, 176, 166), (190, 150, 140), 1.0)
    # stove front
    p.rrect(26, fy, 112, fh, 5, (250, 243, 233), (228, 214, 206), 1.5)
    # burners (2 x 2) on the hob
    for bx_, by in ((55, 152), (107, 152), (57, 144), (109, 144)):
        p.ellipse(bx_, by, 12, 3.6, (72, 74, 84), (52, 54, 64), 1.0)
        p.ellipse(bx_, by, 6, 2, (255, 176, 130), (255, 140, 110), 0.7)
    # frying pan with a pancake stack
    p.shape([(66, 150), (88, 149), (88, 152.5), (66, 153)], (150, 110, 90), (130, 90, 74), 1.0)
    p.ellipse(55, 151.5, 16, 5.2, (60, 62, 74), (42, 44, 56), 1.2)
    p.ellipse(55, 150.5, 13.5, 4.2, (86, 88, 100), (66, 68, 80), 0.9)
    p.ellipse(55, 149.5, 9.5, 3.3, (238, 192, 118), (222, 168, 92), 0.9)
    p.ellipse(55, 147.2, 9.5, 3.3, (246, 206, 132), (230, 182, 104), 0.9)
    p.ellipse(55, 145, 9, 3.1, (250, 214, 142), (236, 188, 110), 0.9)
    p.ellipse(55, 144.4, 2.8, 1.1, (255, 240, 170), (250, 226, 130), 0.6)
    # knobs, oven door, window
    for kx in (44, 66, 88, 110):
        p.dot(kx, 168, 3.8, (232, 190, 196))
        p.stroke(ell_pts(kx, 168, 3.8, 3.8, 12), 0.9, closed=True, double=False)
        p.line((kx, 165.5), (kx, 168), 1.0)
    p.rrect(34, 175, 96, 28, 5, (238, 226, 220), (222, 206, 200), 1.3)
    p.rrect(42, 181, 80, 17, 4, (126, 104, 104), (92, 74, 78), 1.2)
    p.shape([(46, 183), (62, 183), (54, 196), (46, 196)], (170, 150, 150), (140, 118, 120), 0.6, ink=False)
    p.line((40, 178), (124, 178), 2.0)
    p.dot(110, 189, 2.6, (240, 130, 140))
    p.dot(114.4, 189, 2.6, (240, 130, 140))
    p.shape([(107.4, 190), (117, 190), (112.2, 195.5)], (240, 130, 140), None, 0.5, ink=False)
    p.hatch(rr_pts(26, fy, 112, fh, 5), 26, gap=5)

    # ---------------- toaster (on counter), front view
    p.soft_shadow(188, 156, 34, 5, 70)
    p.fbox(166, 126, 44, 28, 9, ((255, 208, 214), (244, 170, 186)),
           ((255, 232, 232), (250, 210, 214)), r=7)
    for sx in (172, 190):          # slots + toast slices
        p.shape([(sx, 119), (sx + 11, 119), (sx + 12, 123.5), (sx - 1, 123.5)], (96, 70, 66), (70, 50, 48), 0.9)
        p.shape(rr_pts(sx + 1, 108, 9, 14, 3), (240, 196, 130), (222, 168, 98), 1.1)
        p.shape([(sx + 3, 111), (sx + 8, 111), (sx + 8, 117), (sx + 3, 117)], (252, 222, 168), None, 0.5, ink=False)
    p.rrect(172, 138, 22, 10, 4, (252, 240, 236), (240, 222, 220), 1.0)    # chrome plate
    p.dot(200, 143, 2.6, (255, 244, 220))                                  # dial
    p.stroke(ell_pts(200, 143, 2.6, 2.6, 12), 0.9, closed=True, double=False)
    p.line((206, 132), (206, 148), 1.6)                                     # lever
    p.rrect(203.5, 135, 5, 5, 2, (255, 244, 220), None, 1.0)
    p.hatch(rr_pts(166, 126, 44, 28, 7), 30, gap=4)

    # ---------------- blender (on counter)
    p.soft_shadow(271, 156, 28, 5, 70)
    p.fbox(254, 136, 34, 18, 6, ((255, 214, 220), (240, 176, 190)),
           ((255, 236, 236), (250, 214, 218)), r=5)
    p.dot(262, 146, 2.2, (255, 244, 220))
    p.dot(270, 146, 2.2, (255, 244, 220))
    p.dot(278, 146, 2.2, (255, 244, 220))
    jug = [(256, 136), (286, 136), (290, 92), (252, 92)]
    p.shape(jug, (214, 238, 248), (190, 224, 238), 1.5)
    p.shape([(255, 118), (287, 118), (289, 136), (257, 136)], (252, 236, 120), (246, 214, 90), 1.0, ink=False)
    p.stroke([(256, 118), (270, 121), (287, 118)], 1.0, double=False)
    p.dot(264, 127, 5.4, (255, 248, 190))                  # lemon slice
    p.stroke(ell_pts(264, 127, 5.4, 5.4, 16), 0.9, closed=True, double=False)
    for a in range(0, 360, 60):
        p.line((264, 127), (264 + 5 * math.cos(math.radians(a)), 127 + 5 * math.sin(math.radians(a))), 0.6, (230, 190, 70))
    p.dot(276, 104, 4.5, (255, 255, 255))
    p.shape([(258, 98), (261, 98), (258, 128), (256, 128)], (255, 255, 255), None, 0.4, ink=False)  # glass glint
    p.stroke([(290, 98), (298, 100), (299, 120), (288, 126)], 2.2, double=False)               # handle
    p.rrect(249, 84, 42, 9, 4, (250, 170, 186), (236, 140, 160), 1.4)                           # lid
    p.rrect(263, 78, 14, 8, 4, (250, 170, 186), (236, 140, 160), 1.2)
    p.hatch(jug, 22, gap=6)

    # ---------------- serving counter: the food slots sit on top of it
    p.oy = -CTR_DY
    p.soft_shadow(176, 416, 150, 8, 60)
    cy0, ch = 372, 42
    p.fbox(28, cy0, 280, ch, 20, ((252, 228, 218), (236, 202, 192)), ((255, 247, 234), (247, 232, 210)),
           r=4, inset=9)
    for i in range(4):
        p.rrect(34 + i * 68, cy0 + 6, 62, 30, 5, (255, 238, 230), (244, 214, 206), 1.1)
        p.dot(88 + i * 68, cy0 + 21, 1.8, INK)
    p.hatch(rr_pts(28, cy0, 280, ch, 4), 28, gap=5)
    # a few cosy bits on the counter top (right side; plates are drawn live on the left)
    p.soft_shadow(244, 363, 16, 3, 60)
    p.ellipse(244, 357, 11, 8.5, (255, 214, 218), (244, 176, 190), 1.3)
    p.ellipse(244, 349.5, 5.5, 2.2, (250, 190, 200), (240, 160, 178), 1.0)
    p.dot(244, 347.5, 1.7, INK)
    p.stroke([(254, 356), (262, 350)], 2.1, double=False)
    p.stroke([(234, 353), (229, 357), (235, 361)], 1.9, double=False)
    p.ellipse(290, 365, 9, 2.8, (240, 190, 100), (214, 160, 80), 1.0)
    p.shape([(290 + 8 * math.cos(t), 364 - 10 * math.sin(t)) for t in [i * math.pi / 8 for i in range(9)]],
            (252, 222, 130), (236, 186, 86), 1.2)
    p.dot(290, 352, 1.9, (214, 160, 80))
    return p.done()


# ----------------------------------------------------------------- cache + public api
_scene = None


def _get_scene():
    global _scene
    if _scene is None:
        _scene = _build_scene().convert_alpha()
    return _scene


def station_at(pos):
    """Name of the station the player is standing at (or None)."""
    best, bd = None, USE_RANGE
    for name, st in STATIONS.items():
        d = math.hypot(pos[0] - st["stand"][0], pos[1] - st["stand"][1])
        if d < bd:
            best, bd = name, d
    return best


def _bubble(game, x, y, text, col, now, ready=False):
    c = game.canvas
    bob = math.sin(now * 5) * 3
    y = int(y + bob)
    pygame.draw.polygon(c, (255, 255, 255), [(x - 5, y + 11), (x + 5, y + 11), (x, y + 19)])
    pygame.draw.circle(c, (205, 184, 164), (x, y + 2), 15)
    pygame.draw.circle(c, (255, 255, 255), (x, y), 14)
    pygame.draw.circle(c, col, (x, y), 14, 3)
    if ready:
        pygame.draw.lines(c, col, False, [(x - 6, y), (x - 2, y + 5), (x + 7, y - 5)], 4)
    else:
        game.text(text, 24, col, (x, y - 1), center=True, bold=True)


def draw(game, pending, ready):
    """pending / ready: sets of station names that need attention."""
    c = game.canvas
    c.blit(_get_scene(), (OX, OY + SHIFT))
    now = pygame.time.get_ticks() / 1000

    near = station_at(game.player)
    if near:
        sx, sy = STATIONS[near]["stand"]
        glow = pygame.Surface((90, 30), pygame.SRCALPHA)
        pygame.draw.ellipse(glow, (255, 190, 200, 90), (0, 0, 90, 30))
        pygame.draw.ellipse(glow, (240, 140, 150, 160), (0, 0, 90, 30), 2)
        c.blit(glow, (sx - 45, sy - 8))

    # steam from stations that are busy simmering
    for s in game.sim:
        if s["t"] > 0:
            st = STATIONS.get(STATION.get(s["recipe"]))
            if st:
                mx, my = st["mark"]
                for k in range(3):
                    ph = (now * 0.7 + k * 0.33) % 1
                    pygame.draw.circle(c, (255, 255, 255), (int(mx - 10 + k * 10 + math.sin(ph * 6 + k) * 3), int(my + 20 - ph * 22)), int(3 + ph * 3), 0)

    for name in ready:
        x, y = STATIONS[name]["mark"]
        _bubble(game, x, y, "", game.SAGE, now, ready=True)
    for name in pending:
        if name in ready:
            continue
        x, y = STATIONS[name]["mark"]
        _bubble(game, x, y, "!", game.DPINK, now)


# ----------------------------------------------------------------- big cooking vessel
_vessels = {}
VR = 140            # outer radius of the big preview vessel
VSIZE = 400         # surface is VSIZE x VSIZE, centred


def vessel(kind):
    """Returns (base, overlay, inner_radius). kind: stove | toaster | blender"""
    if kind in _vessels:
        return _vessels[kind]
    p = Pen(VSIZE, VSIZE, 0, 0, seed=21)
    ov = Pen(VSIZE, VSIZE, 0, 0, seed=22)
    cx = cy = VSIZE // 2
    p.soft_shadow(cx + 4, cy + VR - 8, VR + 10, 26, 80)

    if kind == "stove":          # frying pan
        p.shape([(cx + VR - 20, cy - 16), (cx + VR + 56, cy - 12), (cx + VR + 60, cy + 12), (cx + VR - 20, cy + 16)],
                (236, 176, 160), (214, 146, 134), 2.0, hatch=60)
        p.dot(cx + VR + 48, cy, 4, (250, 232, 220))
        p.ellipse(cx, cy, VR, VR, (112, 120, 128), (72, 78, 90), 2.2, hatch=70)
        inner = 116
        p.ellipse(cx, cy, inner + 6, inner + 6, (88, 94, 106), (70, 76, 88), 1.6)
        p.ellipse(cx, cy, inner, inner, (252, 244, 228), (244, 230, 210), 1.8)
    elif kind == "toaster":      # plate
        p.ellipse(cx, cy, VR, VR, (255, 252, 246), (240, 226, 220), 2.2, hatch=40)
        for i in range(28):
            a = i / 28 * 2 * math.pi
            p.dot(cx + math.cos(a) * (VR - 10), cy + math.sin(a) * (VR - 10), 4, (246, 168, 182))
        inner = 108
        p.ellipse(cx, cy, inner + 4, inner + 4, (244, 228, 220), (236, 214, 206), 1.4)
        p.ellipse(cx, cy, inner, inner, (255, 250, 242), (248, 236, 226), 1.6)
    else:                        # blender jug seen from above
        p.shape([(cx - 34, cy - VR + 14), (cx + 34, cy - VR + 14), (cx + 2, cy - VR - 28), (cx - 2, cy - VR - 28)],
                (206, 232, 244), (184, 214, 232), 2.0, hatch=50)
        p.shape([(cx + VR - 22, cy - 18), (cx + VR + 50, cy - 14), (cx + VR + 54, cy + 14), (cx + VR - 22, cy + 18)],
                (250, 176, 192), (232, 146, 166), 2.0, hatch=60)
        p.ellipse(cx, cy, VR, VR, (208, 234, 246), (176, 210, 230), 2.2, hatch=60)
        inner = 116
        p.ellipse(cx, cy, inner, inner, (238, 249, 253), (220, 240, 248), 1.8)
        for a in range(45, 405, 90):            # blades at the bottom
            q = math.radians(a)
            p.shape([(cx, cy), (cx + math.cos(q - .3) * 40, cy + math.sin(q - .3) * 40),
                     (cx + math.cos(q + .3) * 40, cy + math.sin(q + .3) * 40)], (190, 198, 208), (160, 168, 180), 1.0)

    # overlay: inner lip shadow (hatch ring) + glossy highlight, drawn after contents
    ring = ell_pts(cx, cy, inner, inner, 48)
    hole = ell_pts(cx, cy, inner - 14, inner - 14, 48)
    ov.hatch(ring, 60, gap=4)
    # punch the hole out of the hatch so it stays only as a rim
    inv = pygame.Surface(ov.s.get_size(), pygame.SRCALPHA)
    inv.fill((255, 255, 255, 255))
    pygame.draw.polygon(inv, (255, 255, 255, 0), ov.P(hole))
    ov.s.blit(inv, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    ov.stroke(ring, 1.8, closed=True)
    ov.stroke([(cx + inner * 0.72 * math.cos(t), cy + inner * 0.72 * math.sin(t)) for t in
               [math.radians(a) for a in range(200, 250, 5)]], 3.0, (255, 255, 255), double=False)

    out = (p.done().convert_alpha(), ov.done().convert_alpha(), inner)
    _vessels[kind] = out
    return out


def draw_vessel(game, kind, cx, cy, used, ing_cols, icon_fn, pop=0.0, steam=False):
    """Big preview of what is being cooked: vessel + fill + ingredient stickers."""
    c = game.canvas
    base, overlay, inner = vessel(kind)
    if pop > 0:
        cx += int(math.sin(pop * 40) * 4)
    c.blit(base, (cx - VSIZE // 2, cy - VSIZE // 2))

    n = len(used)
    if n and kind != "toaster":
        cols = [ing_cols.get(i, (230, 230, 230)) for i in used]
        col = tuple(sum(cc[i] for cc in cols) // n for i in range(3))
        col = _mix(col, (255, 250, 240), 0.25)
        fr = int(inner * min(0.94, 0.40 + 0.2 * n))
        pygame.draw.circle(c, _mix(col, (120, 80, 60), 0.25), (cx, cy + 3), fr)
        pygame.draw.circle(c, col, (cx, cy), fr)
        pygame.draw.circle(c, _mix(col, (255, 255, 255), 0.4), (cx - fr // 4, cy - fr // 4), max(3, fr // 3))

    spots = [(-0.34, -0.16), (0.30, -0.28), (0.02, 0.34), (-0.30, 0.30)]
    for i, ing in enumerate(used):
        sx, sy = spots[i % len(spots)]
        icon = icon_fn(ing)
        k = 1.0 + (pop * 1.6 if i == n - 1 and pop > 0 else 0)
        if k != 1.0:
            icon = pygame.transform.smoothscale(icon, (int(icon.get_width() * k), int(icon.get_height() * k)))
        c.blit(icon, icon.get_rect(center=(cx + int(sx * inner), cy + int(sy * inner))))
    c.blit(overlay, (cx - VSIZE // 2, cy - VSIZE // 2))

    if steam:
        now = pygame.time.get_ticks() / 1000
        for k in range(4):
            ph = (now * 0.6 + k * 0.25) % 1
            sx = cx - 54 + k * 36 + math.sin(ph * 6 + k) * 8
            sy = cy - 40 - ph * 90
            pygame.draw.circle(c, (255, 252, 248), (int(sx), int(sy)), int(7 + ph * 9))


# ----------------------------------------------------------------- cafe tables
_tables = {}
TW, TH, TOX, TOY = 150, 150, -75, -95     # sprite size + origin (table centre)


def _build_table(lav, flower):
    p = Pen(TW, TH, TOX, TOY, seed=40 + int(lav))
    cloth = ((236, 214, 244), (214, 190, 232)) if lav else ((255, 196, 204), (240, 150, 166))
    wood = ((226, 186, 150), (198, 156, 122))
    chair = ((250, 226, 206), (232, 198, 172))
    cush = ((226, 206, 244), (206, 182, 230)) if lav else ((255, 214, 218), (244, 176, 190))

    p.soft_shadow(0, 36, 60, 17, 80)
    # chair behind the guest
    p.ellipse(0, -34, 31, 10, cush[0], cush[1], 1.3)
    p.rrect(-28, -70, 56, 36, 10, chair[0], chair[1], 1.5, hatch=26)
    p.rrect(-21, -64, 42, 24, 7, cush[0], cush[1], 1.1)
    # pedestal + foot
    p.ellipse(0, 40, 24, 7, wood[1], (170, 130, 100), 1.4, hatch=50)
    p.shape([(-5, 12), (5, 12), (7, 40), (-7, 40)], wood[0], wood[1], 1.4, hatch=60)
    # cloth: thick edge, then the top
    p.shape([(-50, -2), (50, -2), (50, 7), (-50, 7)], cloth[1], (200, 130, 150) if not lav else (190, 166, 214), 1.5, ink=False)
    p.ellipse(0, 6, 50, 30, cloth[1], (214, 140, 158) if not lav else (186, 162, 212), 1.5, hatch=70)
    for a in range(12, 170, 14):                       # scalloped hem
        q = math.radians(a)
        hx, hy = math.cos(q) * 50, 6 + math.sin(q) * 30
        p.dot(hx, hy + 1, 4.6, cloth[0])
        p.stroke(ell_pts(hx, hy + 1, 4.6, 4.6, 10), 0.9, closed=True, double=False)
    top = ell_pts(0, -2, 50, 30)
    p.shape(top, cloth[0], cloth[1], 1.6)
    p.hatch(top, 70, (255, 255, 255), gap=8, slant=1.0)      # gingham check
    p.hatch(top, 70, (255, 255, 255), gap=8, slant=-1.0)
    p.stroke(ell_pts(0, -2, 37, 21), 1.0, (255, 255, 255), closed=True, double=False)
    p.stroke([(-34, 10), (-10, 20)], 2.2, (255, 255, 255), double=False)   # glossy highlight
    if flower:
        p.soft_shadow(-16, -2, 9, 3, 60)
        p.shape([(-21, -6), (-12, -6), (-13, -17), (-20, -17)], (250, 244, 232), (232, 222, 208), 1.2)
        p.line((-16, -17), (-16, -26), 1.3)
        for a in range(0, 360, 72):
            q = math.radians(a)
            p.dot(-16 + math.cos(q) * 4, -29 + math.sin(q) * 4, 3.2, (255, 244, 170))
        p.dot(-16, -29, 2.6, (246, 168, 96))
        p.dot(14, -6, 2.8, (255, 255, 255))                      # tiny sugar bowl
        p.rrect(9, -9, 11, 8, 3, (255, 252, 246), (238, 226, 220), 1.1)
    return p.done().convert_alpha()


def draw_table(game, x, y, lav, flower):
    key = (bool(lav), bool(flower))
    if key not in _tables:
        _tables[key] = _build_table(*key)
    game.canvas.blit(_tables[key], (int(x) + TOX, int(y) + TOY))


# ----------------------------------------------------------------- food slots on the counter
SLOT_POS = [(112, 428), (192, 428)]
_plate = None


def _get_plate():
    global _plate
    if _plate is None:
        p = Pen(60, 30, -30, -15, seed=77)
        p.soft_shadow(1, 5, 25, 6, 70)
        p.ellipse(0, 0, 25, 9, (255, 252, 246), (238, 226, 220), 1.4)
        p.ellipse(0, -0.5, 16, 5.5, (250, 240, 232), (244, 230, 222), 1.0)
        _plate = p.done().convert_alpha()
    return _plate


def near_counter(pos):
    return pos[0] < 372 and pos[1] > 400


def draw_slots(game):
    """Plates on the counter: a dish shows up here while it simmers and when it is ready."""
    r = game.restaurant
    c = game.canvas
    now = pygame.time.get_ticks() / 1000
    for i in range(r.sim_slots()):
        x, y = SLOT_POS[i % len(SLOT_POS)]
        c.blit(_get_plate(), (x - 30, y - 15))
        if i >= len(game.sim):
            continue
        s = game.sim[i]
        game.draw_dish(s["recipe"], x, y - 9, 15)
        if s["t"] > 0:
            fr = 1 - s["t"] / s["total"]
            pygame.draw.rect(c, (225, 210, 195), (x - 21, y - 36, 42, 7), border_radius=3)
            pygame.draw.rect(c, game.SAGE, (x - 21, y - 36, max(2, 42 * fr), 7), border_radius=3)
            for k_ in range(2):
                ph = (now * 0.7 + k_ * 0.5) % 1
                pygame.draw.circle(c, (255, 255, 255), (int(x - 5 + k_ * 10 + math.sin(ph * 6) * 2), int(y - 24 - ph * 14)), int(2 + ph * 3))
        elif s["burnt"]:
            game.text("BURNT", 12, game.RED, (x, y - 36), center=True, bold=True)
        else:
            _bubble(game, x, y - 50, "", game.SAGE, now, ready=True)