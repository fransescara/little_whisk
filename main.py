"""Little Whisk: Day One - a cozy cafe cooking & restaurant sim.
Controls: WASD/Arrows move | E interact | T toss | R recipes | ESC pause | Mouse click
Run:  pip install pygame   then   python main.py
"""

import math
import os
import sys
from array import array
import pygame

from recipes import RECIPES, draw_dish_art
from characters import draw_avatar_art, draw_customer_art
from restaurant_data import RestaurantData
import ui_borders
import transitions
from screens import (
    draw_loading,
    draw_menu,
    draw_howto,
    draw_credits,
    draw_settings,
    draw_achievements,
    draw_setup,
    draw_intro,
    start_day as begin_day,
    draw_play,
    draw_cook,
    draw_recipes,
    draw_pause,
    draw_summary,
    draw_pantry_midday,
    draw_shop,
    draw_story,
)

W, H = 960, 640
CREAM = (255, 248, 232)
BUTTER = (252, 232, 160)
PINK = (240, 140, 150)
SAGE = (156, 185, 140)
BROWN = (92, 64, 51)
LAV = (200, 185, 225)
WHITE = (255, 255, 255)
RED = (214, 90, 90)
WOOD = (232, 200, 152)
DPINK = (214, 106, 122)
TILE = (214, 232, 220)

AVATARS = [
    ((90, 60, 50), PINK),
    ((240, 200, 100), SAGE),
    ((45, 45, 60), LAV),
    ((205, 95, 60), BUTTER),
]
TABLES = [(560, 250), (710, 250), (860, 250), (560, 440), (710, 440), (860, 440)]
STOVE = (115, 205)
DOOR = (480, 548)
RES = [(960, 640), (1200, 800), (800, 533)]

# ---- fonts -------------------------------------------------------------
# Ilagay ang .ttf (hal. Fredoka o Nunito) sa folder na "fonts" katabi ng main.py.
# Kung wala, babalik ito sa system font.
FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
FONT_SCALE = 1.0  # taasan/babaan kung masyadong malaki o maliit ang text ng bagong font
FALLBACK_FONTS = "trebuchetms,verdana,arial,dejavusans"


def find_fonts():
    """Hanapin ang regular at bold na font file sa fonts/. Returns (regular, bold)."""
    try:
        files = sorted(
            f for f in os.listdir(FONT_DIR) if f.lower().endswith((".ttf", ".otf"))
        )
    except OSError:
        return None, None
    plain = [f for f in files if "italic" not in f.lower()]
    if not plain:
        return None, None
    reg = next((f for f in plain if "regular" in f.lower()), plain[0])
    bolds = [f for f in plain if "bold" in f.lower() and "extra" not in f.lower()]
    bold = next((f for f in bolds if "semi" not in f.lower()), bolds[0] if bolds else None)
    return (
        os.path.join(FONT_DIR, reg),
        os.path.join(FONT_DIR, bold) if bold else None,
    )


def make_tone(freq, ms, vol=0.4, rate=22050):
    n = int(rate * ms / 1000)
    a = array("h")
    for i in range(n):
        env = min(1, i / 200) * (1 - i / n) ** 1.5
        a.append(int(32767 * vol * env * math.sin(2 * math.pi * freq * i / rate)))
    return a


def _lighten(col, amt):
    return tuple(min(255, v + amt) for v in col)


class Game:
    W, H = W, H
    CREAM, BUTTER, PINK, SAGE, BROWN, LAV = CREAM, BUTTER, PINK, SAGE, BROWN, LAV
    WHITE, RED, WOOD, DPINK, TILE = WHITE, RED, WOOD, DPINK, TILE
    TABLES, STOVE, DOOR, RES = TABLES, STOVE, DOOR, RES

    def __init__(self):
        try:
            pygame.mixer.pre_init(22050, -16, 1, 512)
        except Exception:
            pass
        pygame.init()
        pygame.display.set_caption("Little Whisk")

        self.restaurant = RestaurantData()
        self.settings = self.restaurant.settings

        self.canvas = pygame.Surface((W, H))
        self.apply_display()
        self.clock = pygame.time.Clock()
        self.fonts = {}
        self.text_cache = {}
        self.font_files = find_fonts()
        if not self.font_files[0]:
            print("Tip: ilagay ang .ttf (hal. Fredoka) sa folder na 'fonts' para sa mas magandang text.")
        self.state = "loading"
        self.t = 0.0
        self.click = None
        self.keys = []
        self.mouse = (0, 0)

        self.settings_back = "menu"
        self.confirm = False
        self.setup_name = ""
        self.setup_gender = 3
        self.setup_avatar = 0
        self.intro_page = 0
        self.recipes_back = "play"
        self.recipe_page = 0
        self.recipe_sel = 0
        self.ach_page = 0
        self.story = None
        self.unlock_pop = None
        self.howto_page = 0
        self.ach_back = "menu"
        self.shop_tab = 0
        self.shop_msg = None
        self.event = None
        self.banner_sub = ""
        self.summary = {}
        self.toast_msg = ""
        self.toast_t = 0.0
        self.toast_dur = 1.0

        self.trans = transitions.Transition(W, H)
        self.gingham = self.make_gingham()
        self.init_audio()

        self._screen_handlers = {
            "loading": draw_loading,
            "menu": draw_menu,
            "howto": draw_howto,
            "credits": draw_credits,
            "settings": draw_settings,
            "achievements": draw_achievements,
            "setup": draw_setup,
            "intro": draw_intro,
            "play": draw_play,
            "cook": draw_cook,
            "recipes": draw_recipes,
            "pause": draw_pause,
            "summary": draw_summary,
            "shop": draw_shop,
            "pantry": draw_pantry_midday,
            "story": draw_story,
        }

    def start_day(self):
        begin_day(self)

    def load_game(self):
        self.restaurant.apply_loaded_game()
        if self.restaurant.pending_shop:
            self.state = "shop"
        else:
            self.start_day()

    # ---------- infrastructure ----------
    def apply_display(self):
        flags = pygame.FULLSCREEN if self.settings["fullscreen"] else 0
        size = (0, 0) if self.settings["fullscreen"] else RES[self.settings["res"]]
        self.screen = pygame.display.set_mode(size, flags)

    def present(self):
        sw, sh = self.screen.get_size()
        s = min(sw / W, sh / H)
        self.scale = s
        self.off = ((sw - W * s) / 2, (sh - H * s) / 2)
        self.screen.fill((40, 30, 30))
        size = (int(W * s), int(H * s))
        if size == (W, H):
            self.screen.blit(self.canvas, self.off)  # walang scaling, mas mabilis
        else:
            self.screen.blit(pygame.transform.smoothscale(self.canvas, size), self.off)
        pygame.display.flip()

    def mpos(self, p):
        s = getattr(self, "scale", 1)
        o = getattr(self, "off", (0, 0))
        return ((p[0] - o[0]) / s, (p[1] - o[1]) / s)

    def init_audio(self):
        self.snd = {}
        self.music = None
        self.music_ch = None
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(22050, -16, 1, 512)
            mk = lambda notes, ms, vol=0.4: pygame.mixer.Sound(
                buffer=b"".join(make_tone(f, ms, vol).tobytes() for f in notes)
            )
            self.snd = {
                "click": mk([660], 70),
                "bell": mk([1046, 1318], 160),
                "coin": mk([988, 1319], 90),
                "cook": mk([440], 90),
                "bad": mk([220], 160),
            }
            self.music = mk([262, 330, 392, 440, 392, 330, 294, 262], 450, 0.25)
            self.music_ch = self.music.play(-1)
        except Exception:
            self.snd = {}
        self.apply_volume()

    def apply_volume(self):
        m = self.settings["master"]
        for s in self.snd.values():
            s.set_volume(m * self.settings["sfx"])
        if self.music:
            self.music.set_volume(m * self.settings["music"])

    def play(self, n):
        if n in self.snd:
            self.snd[n].play()

    def f(self, size, bold=False):
        k = (size, bold)
        if k not in self.fonts:
            reg, bld = self.font_files
            font = None
            path = bld if (bold and bld) else reg
            if path:
                try:
                    font = pygame.font.Font(path, max(6, int(round(size * FONT_SCALE))))
                    if bold and not bld:
                        font.set_bold(True)  # walang bold file, kaya peke na lang
                except Exception:
                    font = None
            if font is None:
                font = pygame.font.SysFont(FALLBACK_FONTS, size, bold)
            self.fonts[k] = font
        return self.fonts[k]

    def text(self, s, size, col, pos, center=False, bold=False, right=False):
        s = str(s)
        key = (s, size, bold, tuple(col))
        img = self.text_cache.get(key)
        if img is None:
            if len(self.text_cache) > 800:  # iwas lumobo ang memory
                self.text_cache.clear()
            img = self.f(size, bold).render(s, True, col)
            self.text_cache[key] = img
        r = img.get_rect()
        if center:
            r.center = pos
        elif right:
            r.topright = pos
        else:
            r.topleft = pos
        self.canvas.blit(img, r)
        return r

    def rrect(self, rect, col, r=14, border=None, shadow=False):
        rect = pygame.Rect(rect)
        if shadow:
            # soft two-layer shadow
            pygame.draw.rect(self.canvas, (228, 210, 192), rect.move(0, 6), border_radius=r)
            pygame.draw.rect(self.canvas, (205, 184, 164), rect.move(0, 3), border_radius=r)
        pygame.draw.rect(self.canvas, col, rect, border_radius=r)
        if border:
            pygame.draw.rect(self.canvas, border, rect, 3, border_radius=r)

    def button(self, rect, label, enabled=True, col=PINK, size=22):
        rect = pygame.Rect(rect)          # the real clickable area never changes
        hov = enabled and rect.collidepoint(self.mouse)
        down = hov and pygame.mouse.get_pressed()[0]

        c = col if enabled else (210, 205, 200)
        draw = rect
        sh = 4                            # shadow depth
        if down:                          # pressed: squish down, shadow almost gone
            draw = rect.move(0, 3)
            sh = 1
            c = _lighten(c, 6)
        elif hov:                         # hover: lift up, grow a little, brighter
            draw = rect.inflate(6, 2).move(0, -2)
            sh = 6
            c = _lighten(c, 18)

        # shadow, then body
        pygame.draw.rect(self.canvas, (228, 210, 192), draw.move(0, sh + 2), border_radius=16)
        pygame.draw.rect(self.canvas, (205, 184, 164), draw.move(0, sh), border_radius=16)
        self.rrect(draw, c, 16, WHITE if enabled else None)
        if enabled and draw.h >= 30:
            # little glossy highlight on top
            pygame.draw.rect(
                self.canvas, _lighten(c, 28),
                (draw.x + 14, draw.y + 5, draw.w - 28, 4), border_radius=2,
            )
        self.text(
            label,
            size,
            BROWN if enabled else (150, 145, 140),
            draw.center,
            center=True,
            bold=True,
        )
        if enabled and self.click and rect.collidepoint(self.click):
            self.click = None
            self.play("click")
            return True
        return False

    def slider(self, rect, key, label):
        rect = pygame.Rect(rect)
        self.text(label, 20, BROWN, (rect.x, rect.y - 28), bold=True)
        pygame.draw.rect(self.canvas, (225, 210, 195), rect, border_radius=8)
        v = self.settings[key]
        if pygame.mouse.get_pressed()[0] and rect.inflate(20, 30).collidepoint(self.mouse):
            v = max(0, min(1, (self.mouse[0] - rect.x) / rect.w))
            self.settings[key] = v
            self.apply_volume()
        pygame.draw.rect(self.canvas, PINK, (rect.x, rect.y, rect.w * v, rect.h), border_radius=8)
        pygame.draw.circle(self.canvas, WHITE, (int(rect.x + rect.w * v), rect.centery), 13)
        pygame.draw.circle(self.canvas, DPINK, (int(rect.x + rect.w * v), rect.centery), 13, 3)
        self.text(f"{int(v * 100)}%", 20, BROWN, (rect.right + 14, rect.y - 4))

    def make_gingham(self):
        s = pygame.Surface((W, H))
        s.fill(CREAM)
        ov = pygame.Surface((40, 40), pygame.SRCALPHA)
        for y in range(0, H, 40):
            for x in range(0, W, 40):
                if (x // 40 + y // 40) % 2 == 0:
                    ov.fill((240, 140, 150, 45))
                    s.blit(ov, (x, y))
        return s

    def toast(self, s, t=2.5):
        self.toast_msg = s
        self.toast_t = t
        self.toast_dur = max(0.01, t)

    def draw_toast(self, dt):
        """Rounded pill that slides up when it appears and slides down when it leaves."""
        if self.toast_t <= 0 or self.state not in ("play", "cook"):
            return
        self.toast_t -= dt
        age = self.toast_dur - self.toast_t
        k = max(0.0, min(age / 0.25, self.toast_t / 0.25, 1.0))
        ease = 1 - (1 - k) ** 3
        y = 535 + (1 - ease) * 50
        tw = self.f(22, True).size(str(self.toast_msg))[0]
        rect = pygame.Rect(0, 0, tw + 64, 40)
        rect.center = (W / 2, y)
        self.rrect(rect, WHITE, 20, PINK, shadow=True)
        pygame.draw.circle(self.canvas, DPINK, (rect.x + 22, rect.centery), 6)
        pygame.draw.circle(self.canvas, BUTTER, (rect.x + 22, rect.centery), 3)
        self.text(self.toast_msg, 22, BROWN, (rect.centerx + 10, rect.centery), center=True, bold=True)

    def panel(self, rect, col=CREAM, r=22, border=PINK, style="full", skip=(), art=True):
        """A pop-up window with the bakery border (scalloped cream edge, stitches
        and strawberry / cream / baking-tool art).  art=False skips the sprites so
        the caller can add them later with game.panel_art() once the page is drawn."""
        rect = pygame.Rect(rect)
        ui_borders.draw_under(self.canvas, rect, r, style)
        self.rrect(rect, col, r, border)
        if art:
            ui_borders.draw_over(self.canvas, rect, r, style, skip)

    def panel_art(self, rect, r=22, style="full", skip=()):
        ui_borders.draw_over(self.canvas, pygame.Rect(rect), r, style, skip)

    def card(self, rect, title=None):
        self.panel(rect, CREAM, 22, PINK)
        if title:
            self.text(title, 34, DPINK, (rect[0] + rect[2] / 2, rect[1] + 38), center=True, bold=True)

    def bg(self):
        self.canvas.blit(self.gingham, (0, 0))

    # ---------- drawing helpers ----------
    def draw_avatar(self, x, y, idx, s=1.0):
        hair, outfit = AVATARS[idx % len(AVATARS)]
        draw_avatar_art(self.canvas, x, y, hair, outfit, idx % len(AVATARS), s)

    def draw_dish(self, name, x, y, r=16):
        col = RECIPES[name]["col"]
        pygame.draw.circle(self.canvas, WHITE, (x, y), r)
        pygame.draw.circle(self.canvas, (225, 215, 205), (x, y), r, 2)
        if draw_dish_art(self.canvas, name, x, y, r):
            return
        pygame.draw.circle(self.canvas, col, (x, y), int(r * 0.65))
        pygame.draw.circle(
            self.canvas,
            tuple(min(255, v + 40) for v in col),
            (x - r * 0.2, y - r * 0.2),
            int(r * 0.2),
        )

    def draw_customer(self, cu):
        x, y = int(cu["pos"][0]), int(cu["pos"][1])
        c = self.canvas
        now = pygame.time.get_ticks()
        moving = cu["state"] in ("walk", "leave")
        bob = abs(math.sin(now / 90.0)) * 3 if moving else 0
        # little hop right after sitting down
        age = (now - cu.get("arr", -10000)) / 1000.0
        hop = abs(math.sin(age * math.pi * 3)) * 12 * (1 - age / 0.6) if age < 0.6 else 0
        draw_customer_art(c, cu, x, y - bob - hop)
        if cu["state"] in ("wait", "ordered"):
            frac = max(0, cu["pat"]) / cu["maxpat"]
            pygame.draw.rect(c, (225, 210, 195), (x - 22, y - 62, 44, 7), border_radius=4)
            pc = SAGE if frac > 0.5 else (BUTTER if frac > 0.25 else RED)
            pygame.draw.rect(c, pc, (x - 22, y - 62, 44 * frac, 7), border_radius=4)
            self.draw_mood(x - 37, y - 59, frac, now)
            bx, by = x + 26, y - 56
            pygame.draw.ellipse(c, WHITE, (bx - 4, by - 18, 44, 34))
            pygame.draw.ellipse(c, PINK, (bx - 4, by - 18, 44, 34), 2)
            if cu["state"] == "wait" and cu.get("think", 0) > 0:
                self.text("...", 24, BROWN, (bx + 18, by - 4), center=True, bold=True)
            elif cu["state"] == "wait":
                self.text("!", 26, DPINK, (bx + 18, by - 1), center=True, bold=True)
            else:
                self.draw_dish(cu["order"], bx + 18, by - 1, 13)
        elif cu["state"] == "eating":
            self.draw_mood(x, y - 64 - int(abs(math.sin(now / 250.0)) * 3), 1.0, now)

    def draw_mood(self, fx, fy, frac, now):
        """Small face that goes happy -> neutral -> angry as patience drops."""
        c = self.canvas
        if frac > 0.5:
            col, mood = (168, 208, 150), 2
        elif frac > 0.25:
            col, mood = BUTTER, 1
        else:
            col, mood = (236, 130, 125), 0
            fx += int(math.sin(now / 40.0) * 1.5)   # shaking
        r = 11
        pygame.draw.circle(c, WHITE, (fx, fy), r + 2)
        pygame.draw.circle(c, col, (fx, fy), r)
        pygame.draw.circle(c, BROWN, (fx - 4, fy - 3), 2)
        pygame.draw.circle(c, BROWN, (fx + 4, fy - 3), 2)
        if mood == 2:
            pygame.draw.arc(c, BROWN, (fx - 5, fy - 1, 10, 8), math.pi + 0.3, 2 * math.pi - 0.3, 2)
        elif mood == 1:
            pygame.draw.line(c, BROWN, (fx - 4, fy + 5), (fx + 4, fy + 5), 2)
        else:
            pygame.draw.arc(c, BROWN, (fx - 5, fy + 3, 10, 8), 0.4, math.pi - 0.4, 2)
            pygame.draw.line(c, BROWN, (fx - 7, fy - 8), (fx - 2, fy - 5), 2)
            pygame.draw.line(c, BROWN, (fx + 7, fy - 8), (fx + 2, fy - 5), 2)

    def keyhit(self, *ks):
        return any(e.key in ks for e in self.keys)

    # ---------- main loop ----------
    def run(self):
        while True:
            dt = min(self.clock.tick(60) / 1000, 0.05)
            self.click = None
            self.keys = []
            self.mouse = self.mpos(pygame.mouse.get_pos())
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    self.click = self.mpos(e.pos)
                if e.type == pygame.KEYDOWN:
                    self.keys.append(e)

            tr = self.trans
            if tr.input_blocked():             # no clicking things hidden under the cream
                self.click = None
                self.keys = []
            if tr.phase == "cover":
                self.canvas.blit(tr.snap, (0, 0))      # old screen stays frozen under the wave
            else:
                handler = self._screen_handlers.get(self.state)
                before = self.state
                if handler:
                    handler(self, dt)
                if not tr.active and transitions.wanted(before, self.state):
                    tr.start(self.canvas.copy())       # the old screen was just drawn: pour cream over it

            self.draw_toast(dt)
            tr.update(dt)
            tr.draw(self.canvas)
            self.present()


if __name__ == "__main__":
    Game().run()
