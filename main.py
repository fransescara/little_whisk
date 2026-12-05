"""Little Whisk: Day One - a cozy cafe cooking & restaurant sim.
Controls: WASD/Arrows move | E interact | T toss | R recipes | ESC pause
Run:  pip install pygame   then   python main.py
Controls: WASD/Arrows move | E interact | Mouse click | R recipes | ESC pause
"""

import math
import sys
from array import array
import pygame

from recipes import RECIPES
from restaurant_data import RestaurantData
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
    draw_shop,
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
TABLES = [(380, 250), (580, 250), (380, 420), (580, 420), (770, 335), (210, 455)]
STOVE = (115, 205)
DOOR = (480, 548)
RES = [(960, 640), (1200, 800), (800, 533)]


def make_tone(freq, ms, vol=0.4, rate=22050):
    n = int(rate * ms / 1000)
    a = array("h")
    for i in range(n):
        env = min(1, i / 200) * (1 - i / n) ** 1.5
        a.append(int(32767 * vol * env * math.sin(2 * math.pi * freq * i / rate)))
    return a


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
        self.howto_page = 0
        self.ach_back = "menu"
        self.shop_tab = 0
        self.shop_msg = None
        self.event = None
        self.banner_sub = ""
        self.summary = {}
        self.toast_msg = ""
        self.toast_t = 0.0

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
        self.screen.blit(
            pygame.transform.smoothscale(self.canvas, (int(W * s), int(H * s))),
            self.off,
        )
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
            self.fonts[k] = pygame.font.SysFont("trebuchetms,verdana,arial,dejavusans", size, bold)
        return self.fonts[k]

    def text(self, s, size, col, pos, center=False, bold=False, right=False):
        img = self.f(size, bold).render(str(s), True, col)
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
            pygame.draw.rect(self.canvas, (200, 180, 160), rect.move(0, 4), border_radius=r)
        pygame.draw.rect(self.canvas, col, rect, border_radius=r)
        if border:
            pygame.draw.rect(self.canvas, border, rect, 3, border_radius=r)

    def button(self, rect, label, enabled=True, col=PINK, size=22):
        rect = pygame.Rect(rect)
        hov = enabled and rect.collidepoint(self.mouse)
        c = col if enabled else (210, 205, 200)
        if hov:
            c = tuple(min(255, v + 18) for v in c)
        self.rrect(rect, c, 16, WHITE if enabled else None, shadow=True)
        self.text(
            label,
            size,
            BROWN if enabled else (150, 145, 140),
            rect.center,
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

    def card(self, rect, title=None):
        self.rrect(rect, CREAM, 22, PINK, shadow=True)
        if title:
            self.text(title, 34, DPINK, (rect[0] + rect[2] / 2, rect[1] + 38), center=True, bold=True)

    def bg(self):
        self.canvas.blit(self.gingham, (0, 0))

    # ---------- drawing helpers ----------
    def draw_avatar(self, x, y, idx, s=1.0):
        hair, outfit = AVATARS[idx % len(AVATARS)]
        c = self.canvas
        pygame.draw.ellipse(c, outfit, (x - 20 * s, y - 2 * s, 40 * s, 44 * s))
        pygame.draw.ellipse(c, WHITE, (x - 13 * s, y + 8 * s, 26 * s, 30 * s))
        pygame.draw.circle(c, hair, (x, y - 14 * s), 20 * s)
        pygame.draw.circle(c, (250, 220, 195), (x, y - 8 * s), 16 * s)
        pygame.draw.circle(
            c,
            hair,
            (x, y - 20 * s),
            13 * s,
            draw_top_left=True,
            draw_top_right=True,
        )
        for dx in (-6, 6):
            pygame.draw.circle(c, BROWN, (x + dx * s, y - 8 * s), 2.5 * s)
        pygame.draw.circle(c, (255, 170, 170), (x - 10 * s, y - 3 * s), 3 * s)
        pygame.draw.circle(c, (255, 170, 170), (x + 10 * s, y - 3 * s), 3 * s)

    def draw_dish(self, name, x, y, r=16):
        col = RECIPES[name]["col"]
        pygame.draw.circle(self.canvas, WHITE, (x, y), r)
        pygame.draw.circle(self.canvas, (225, 215, 205), (x, y), r, 2)
        pygame.draw.circle(self.canvas, col, (x, y), int(r * 0.65))
        pygame.draw.circle(
            self.canvas,
            tuple(min(255, v + 40) for v in col),
            (x - r * 0.2, y - r * 0.2),
            int(r * 0.2),
        )

    def draw_customer(self, cu):
        x, y = int(cu["pos"][0]), int(cu["pos"][1])
        kind, col = cu["type"]
        c = self.canvas
        pygame.draw.ellipse(c, cu["shirt"], (x - 18, y, 36, 40))
        if kind == "cat":
            for dx in (-1, 1):
                pygame.draw.polygon(
                    c,
                    col,
                    [(x + dx * 8, y - 26), (x + dx * 20, y - 40), (x + dx * 20, y - 18)],
                )
        elif kind == "bear":
            for dx in (-1, 1):
                pygame.draw.circle(c, col, (x + dx * 16, y - 24), 7)
        else:
            for dx in (-1, 1):
                pygame.draw.ellipse(c, col, (x + dx * 10 - 5, y - 52, 10, 30))
        pygame.draw.circle(c, col, (x, y - 8), 19)
        for dx in (-6, 6):
            pygame.draw.circle(c, BROWN, (x + dx, y - 10), 2.5)
        pygame.draw.circle(c, (255, 170, 170), (x - 11, y - 3), 3)
        pygame.draw.circle(c, (255, 170, 170), (x + 11, y - 3), 3)
        if cu.get("role") == "birthday":
            pygame.draw.polygon(c, PINK, [(x - 10, y - 24), (x + 10, y - 24), (x, y - 50)])
            pygame.draw.circle(c, BUTTER, (x, y - 51), 4)
        elif cu.get("role") == "critic":
            for dx in (-6, 6):
                pygame.draw.circle(c, BROWN, (x + dx, y - 10), 6, 2)
            pygame.draw.line(c, BROWN, (x - 1, y - 10), (x + 1, y - 10), 2)
            pygame.draw.rect(c, BROWN, (x - 12, y - 32, 24, 7), border_radius=3)
        if cu["state"] in ("wait", "ordered"):
            frac = max(0, cu["pat"]) / cu["maxpat"]
            pygame.draw.rect(c, (225, 210, 195), (x - 22, y - 62, 44, 7), border_radius=4)
            pc = SAGE if frac > 0.5 else (BUTTER if frac > 0.25 else RED)
            pygame.draw.rect(c, pc, (x - 22, y - 62, 44 * frac, 7), border_radius=4)
            bx, by = x + 26, y - 56
            pygame.draw.ellipse(c, WHITE, (bx - 4, by - 18, 44, 34))
            pygame.draw.ellipse(c, PINK, (bx - 4, by - 18, 44, 34), 2)
            if cu["state"] == "wait" and cu.get("think", 0) > 0:
                self.text("...", 24, BROWN, (bx + 18, by - 4), center=True, bold=True)
            elif cu["state"] == "wait":
                self.text("!", 26, DPINK, (bx + 18, by - 1), center=True, bold=True)
            else:
                self.draw_dish(cu["order"], bx + 18, by - 1, 13)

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

            handler = self._screen_handlers.get(self.state)
            if handler:
                handler(self, dt)

            if self.toast_t > 0 and self.state in ("play", "cook"):
                self.toast_t -= dt
                r = self.text(self.toast_msg, 22, BROWN, (W / 2, 535), center=True, bold=True)
                bg = r.inflate(30, 14)
                self.rrect(bg, WHITE, 16, PINK)
                self.text(self.toast_msg, 22, BROWN, (W / 2, 535), center=True, bold=True)

            self.present()


if __name__ == "__main__":
    Game().run()
