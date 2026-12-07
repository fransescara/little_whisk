import math
import os
import pygame
from restaurant_data import RestaurantData
from recipes import RECIPES
from animals import draw_animal


def _classic_loading(game, dt):
    game.bg()
    game.t += dt
    game.text("Little Whisk", 72, game.DPINK, (game.W / 2, 240), center=True, bold=True)
    game.text("Loading assets and saved data...", 22, game.BROWN, (game.W / 2, 310), center=True)
    pygame.draw.rect(game.canvas, (225, 210, 195), (330, 350, 300, 18), border_radius=9)
    pygame.draw.rect(
        game.canvas,
        game.SAGE,
        (330, 350, 300 * min(1, game.t / 1.4), 18),
        border_radius=9,
    )
    if game.t > 1.5:
        game.state = "menu"


def _lighten(col, amt=14):
    return tuple(min(255, v + amt) for v in col)


def _menu_flower_cluster(game, x, y, s, col):
    """Little flower with two leaves, used as menu decoration."""
    _leaf(game, x - 4, y + 4, math.pi + 0.5, int(16 * s))
    _leaf(game, x + 4, y + 4, -0.5, int(16 * s))
    _flower(game, x, y, int(14 * s), col)
    _flower(game, x + int(24 * s), y + int(14 * s), int(7 * s), game.BUTTER)
    _flower(game, x - int(22 * s), y + int(16 * s), int(6 * s), game.LAV)


def _classic_menu(game, dt):
    game.bg()
    game.menu_t = getattr(game, "menu_t", 0.0) + dt
    t = game.menu_t
    cx = game.W // 2

    # soft falling petals (behind everything)
    _petals(game, t)

    # decorations on the sides (kept away from the buttons)
    for x, y, s, col in (
        (100, 150, 1.2, game.PINK),
        (860, 150, 1.2, game.PINK),
        (70, 400, 0.9, game.LAV),
        (890, 400, 0.9, game.LAV),
    ):
        _menu_flower_cluster(game, x, y, s, col)

    # title with soft shadow + gentle bob
    ty = 95 + math.sin(t * 2.0) * 2
    game.text("Little Whisk", 78, (240, 190, 200), (cx + 3, ty + 4), center=True, bold=True)
    game.text("Little Whisk", 78, game.DPINK, (cx, ty), center=True, bold=True)
    game.text("Day One at Your Very Own Cafe", 26, game.BROWN, (cx, 155), center=True)

    # bigger character with idle bounce
    game.draw_avatar(cx, int(255 + math.sin(t * 3.0) * 3), 0, 1.6)

    labels = ["New Game", "Continue", "How to Play", "Achievements", "Settings", "Credits", "Exit"]
    cols = [
        game.PINK,
        game.SAGE,
        game.BUTTER,
        (176, 214, 232),   # Achievements: soft blue
        game.LAV,
        (255, 210, 170),   # Credits: peach
        (230, 200, 190),
    ]
    for i, label in enumerate(labels):
        if label == "Exit":
            r = (game.W / 2 - 160, 340 + 3 * 66, 320, 52)
        else:
            r = (game.W / 2 - 330 + (i % 2) * 340, 340 + (i // 2) * 66, 320, 52)
        enabled = label != "Continue" or game.restaurant.has_save()

        if game.button(r, label, enabled=enabled, col=cols[i]):
            if label == "New Game":
                game.setup_name = ""
                game.setup_gender = 3
                game.setup_avatar = 0
                game.state = "setup"
            elif label == "Continue":
                game.load_game()
            elif label == "How to Play":
                game.howto_page = 0
                game.state = "howto"
            elif label == "Achievements":
                game.ach_back = "menu"
                game.state = "achievements"
            elif label == "Settings":
                game.settings_back = "menu"
                game.state = "settings"
            elif label == "Credits":
                game.credits_t = 0.0
                game.state = "credits"
            elif label == "Exit":
                pygame.quit()
                raise SystemExit

    game.text("Made with love by Escara, Gonzaga & Hebres", 14, (170, 140, 125), (cx, 615), center=True)


def draw_howto(game, dt):
    game.bg()
    game.card((110, 40, 740, 560), "How to Play")
    page = getattr(game, "howto_page", 0)
    pages = [
        [
            "WASD / Arrow Keys - walk around the cafe",
            "E - interact (take order, cook at stove/toaster/blender, serve)",
            "T - toss the dish you are carrying",
            "Click - choose ingredients and buttons",
            "R - recipe book     ESC - pause",
            "",
            "1. Walk to a customer with a ! bubble and press E to take the order.",
            "2. Go to the station with the ! bubble (stove, toaster or blender) and press E.",
            "3. Pick the ingredients in order, then beat the cooking mini-game.",
            "4. Carry the dish to the matching customer and press E to serve.",
            "5. Close the day, then spend coins on upgrades!",
        ],
        [
            "Every animal is different: cats love sweets, bears tip big but",
            "  take their time, bunnies are in a hurry.",
            "Regulars (named guests) become friends after 3 happy visits.",
            "Each recipe has its own cooking game: timing, hold, stir or whisk.",
            "Second Burner: choose Simmer (auto) and take other orders meanwhile.",
            "Serving Tray: carry two dishes. Helper: takes orders for you.",
            "Perfect dishes in a row build a COMBO for bonus coins.",
            "Watch the top bar for today's GOAL for a coin reward.",
            "Random events: rain, rush hour, food critic, birthday party.",
            "Keep the Pantry stocked in the shop. No flour, no pancakes!",
            "Reputation unlocks new recipes. After Day 12: Endless Mode.",
        ],
    ]
    for i, line in enumerate(pages[page]):
        game.text(line, 19, game.BROWN, (150, 105 + i * 36))
    game.text(f"Page {page + 1}/2", 16, game.BROWN, (game.W / 2, 510), center=True)
    if page == 0:
        if game.button((600, 525, 200, 50), "More tips >", col=game.LAV):
            game.howto_page = 1
    else:
        if game.button((160, 525, 200, 50), "< Basics", col=game.LAV):
            game.howto_page = 0
    if game.button((380, 525, 200, 50), "Back"):
        game.state = "menu"


def draw_achievements(game, dt):
    from achievements import ACH
    game.bg()
    r = game.restaurant
    game.card((100, 25, 760, 600), "Achievements")
    game.text(f"{len([a for a in ACH if a[0] in r.ach])}/{len(ACH)} unlocked", 18, game.BROWN, (game.W / 2, 94), center=True)
    per = 16
    pages = max(1, (len(ACH) + per - 1) // per)
    game.ach_page = max(0, min(getattr(game, "ach_page", 0), pages - 1))
    start = game.ach_page * per
    for i, (aid, name, desc, _t) in enumerate(ACH[start:start + per]):
        x = 130 + (i // 8) * 360
        y = 112 + (i % 8) * 50
        got = aid in r.ach
        game.rrect((x, y, 340, 44), game.WHITE if got else (240, 232, 224), 12, game.SAGE if got else (225, 210, 195))
        pygame.draw.circle(game.canvas, game.BUTTER if got else (220, 212, 205), (x + 22, y + 22), 12)
        pygame.draw.circle(game.canvas, (230, 190, 80) if got else (200, 192, 185), (x + 22, y + 22), 12, 2)
        game.text(name, 16, game.BROWN if got else (150, 140, 130), (x + 44, y + 4), bold=True)
        game.text(desc, 12, game.BROWN if got else (160, 150, 140), (x + 44, y + 25))
    if pages > 1:
        if game.button((130, 540, 110, 48), "< Prev", enabled=game.ach_page > 0, size=16, col=game.LAV):
            game.ach_page -= 1
        if game.button((720, 540, 110, 48), "Next >", enabled=game.ach_page < pages - 1, size=16, col=game.LAV):
            game.ach_page += 1
        game.text(f"{game.ach_page + 1}/{pages}", 16, game.BROWN, (game.W / 2 + 140, 556), center=True)
    if game.button((380, 540, 200, 48), "Back"):
        game.state = getattr(game, "ach_back", "menu")


# ---- Rolling credits (cottagecore edition) ----
# kind, text, size, color-key
CREDITS = [
    ("gap", 40),
    ("title", "Little Whisk"),
    ("sub", "Day One at Your Very Own Cafe"),
    ("dishes",),
    ("gap", 30),
    ("head", "a cozy cafe game by"),
    ("name", "Francis Justine Escara"),
    ("name", "Kazandra Zhantel Gonzaga"),
    ("name", "Christian Hebres"),
    ("gap", 50),
    ("dishes",),
    ("head", "Game Design & Concept"),
    ("line", "All three of us, gathered around one little table"),
    ("gap", 40),
    ("head", "Programming"),
    ("line", "Baked from scratch in Python with pygame"),
    ("gap", 40),
    ("head", "Art & Animal Friends"),
    ("line", "Every teacup, tablecloth and tiny customer"),
    ("line", "was drawn by hand, in code"),
    ("friends", 0),
    ("gap", 40),
    ("head", "Music & Sound"),
    ("line", "Soft little chimes and melodies"),
    ("line", "synthesized note by note"),
    ("gap", 40),
    ("head", "Gameplay Testing"),
    ("line", "Everyone who burned a pancake"),
    ("line", "and bravely tried again"),
    ("gap", 50),
    ("dishes",),
    ("head", "Special Thanks"),
    ("line", "Our families and friends"),
    ("line", "Everyone who played and shared feedback"),
    ("line", "Every cup of tea that got us through the late nights"),
    ("gap", 40),
    ("friends", 1),
    ("gap", 24),
    ("dishes",),
    ("final", "Thank you for visiting"),
    ("finalsub", "Come back soon!"),
    ("small", "(c) 2026 Escara, Gonzaga & Hebres"),
]
CREDIT_SPEED = 48


def _ribbon(game, text, cx, cy):
    """Pink ribbon banner behind a credits heading."""
    c = game.canvas
    w = game.f(22, True).size(text)[0] + 56
    h = 32
    x0, y0 = cx - w // 2, cy - h // 2
    dark, mid, lite = (214, 106, 122), (246, 160, 178), (252, 196, 208)
    for sx in (-1, 1):                       # folded tails
        bx = cx + sx * (w // 2 + 4)
        tail = [(bx - sx * 18, y0 + 8), (bx + sx * 12, y0 + 8), (bx + sx * 2, cy + 8), (bx + sx * 12, y0 + h + 8), (bx - sx * 18, y0 + h + 8)]
        pygame.draw.polygon(c, dark, tail)
        pygame.draw.polygon(c, (170, 76, 96), tail, 2)
        fold = [(bx - sx * 18, y0 + h), (bx - sx * 18, y0 + h + 8), (bx - sx * 8, y0 + h)]
        pygame.draw.polygon(c, (150, 60, 82), fold)
    pygame.draw.rect(c, mid, (x0, y0, w, h), border_radius=5)
    pygame.draw.rect(c, lite, (x0 + 3, y0 + 3, w - 6, 6), border_radius=3)
    pygame.draw.rect(c, (170, 76, 96), (x0, y0, w, h), 2, border_radius=5)
    for dx in (x0 + 8, x0 + w - 8):
        pygame.draw.circle(c, (255, 244, 230), (dx, cy), 2)
    game.text(text, 22, game.WHITE, (cx, cy), center=True, bold=True)


def _dish_row(game, cx, cy, t):
    """A little parade of the new pencil-drawn dishes."""
    names = list(RECIPES)[:5]
    for i, n in enumerate(names):
        x = cx + (i - 2) * 58
        bob = int(math.sin(t * 2.2 + i * 0.9) * 3)
        game.draw_dish(n, x, cy + bob, 20)


_FRIEND_SETS = (
    (("cat", (242, 160, 176)), ("bear", (160, 196, 232)), ("bunny", (250, 214, 130))),
    (("bunny", (176, 214, 160)), ("cat", (200, 180, 232)), ("bear", (246, 170, 150))),
)


def _friends(game, cx, base_y, t, which):
    """Cat, bear and bunny wave from the bottom of the credits."""
    for i, (kind, shirt) in enumerate(_FRIEND_SETS[which % 2]):
        cu = dict(type=(kind, shirt), shirt=shirt, state="eating", pat=1.0, maxpat=1.0)
        x = cx + (i - 1) * 120
        hop = abs(math.sin(t * 3.0 + i * 1.7)) * 6
        draw_animal(game.canvas, cu, x, base_y - hop)


def _flower(game, x, y, r=7, col=None):
    c = game.canvas
    col = col or game.PINK
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2
        pygame.draw.circle(c, col, (int(x + math.cos(a) * r), int(y + math.sin(a) * r)), max(2, int(r * 0.7)))
    pygame.draw.circle(c, game.BUTTER, (int(x), int(y)), max(2, int(r * 0.55)))


def _leaf(game, x, y, ang, size=10):
    pts = []
    for t in range(0, 11):
        u = t / 10
        w = math.sin(u * math.pi) * size * 0.45
        px, py = u * size * 2, w
        pts.append((x + px * math.cos(ang) - py * math.sin(ang), y + px * math.sin(ang) + py * math.cos(ang)))
    for t in range(10, -1, -1):
        u = t / 10
        w = -math.sin(u * math.pi) * size * 0.45
        px, py = u * size * 2, w
        pts.append((x + px * math.cos(ang) - py * math.sin(ang), y + px * math.sin(ang) + py * math.cos(ang)))
    pygame.draw.polygon(game.canvas, game.SAGE, pts)


def _vine(game, x0, y0, x1, y1, n):
    """A wavy leafy vine between two points with little flowers."""
    c = game.canvas
    pts = []
    for i in range(n * 6 + 1):
        u = i / (n * 6)
        px = x0 + (x1 - x0) * u
        py = y0 + (y1 - y0) * u
        wob = math.sin(u * n * math.pi * 2) * 4
        if abs(x1 - x0) > abs(y1 - y0):
            py += wob
        else:
            px += wob
        pts.append((px, py))
    pygame.draw.lines(c, (130, 160, 115), False, pts, 3)
    for i in range(n):
        px, py = pts[i * 6 + 3]
        side = 1 if i % 2 else -1
        horiz = abs(x1 - x0) > abs(y1 - y0)
        ang = (side * 0.9) if horiz else (math.pi / 2 + side * 0.9)
        _leaf(game, px, py, ang, 9)
        if i % 3 == 1:
            cols = (game.PINK, game.LAV, game.BUTTER)
            _flower(game, px, py + (side * 10 if horiz else 0), 5, cols[(i // 3) % 3])


def _petals(game, t):
    c = game.canvas
    cols = (game.PINK, game.LAV, game.BUTTER, (255, 215, 220), game.SAGE)
    for i in range(26):
        x = (i * 83 + math.sin(t * 0.8 + i) * 36) % game.W
        y = (t * (22 + (i % 5) * 6) + i * 47) % (game.H + 30) - 15
        col = cols[i % len(cols)]
        a = t * 1.2 + i
        w, h = 9 + (i % 3) * 2, 5 + (i % 2) * 2
        surf = pygame.Surface((w * 2, h * 2), pygame.SRCALPHA)
        pygame.draw.ellipse(surf, (*col, 170), (0, 0, w * 2, h * 2))
        surf = pygame.transform.rotate(surf, math.degrees(a))
        c.blit(surf, surf.get_rect(center=(x, y)))


def _fade(game, name, flip):
    if not hasattr(game, name):
        s = pygame.Surface((820, 60), pygame.SRCALPHA)
        for y in range(60):
            a = int(255 * (1 - y / 60) ** 1.4)
            pygame.draw.line(s, (255, 248, 232, a), (0, y), (820, y))
        setattr(game, name, pygame.transform.flip(s, False, True) if flip else s)
    return getattr(game, name)


def draw_credits(game, dt):
    game.bg()
    game.credits_t = getattr(game, "credits_t", 0.0)
    fast = pygame.key.get_pressed()[pygame.K_SPACE]
    game.credits_t += dt * (3.5 if fast else 1.0)
    t = game.credits_t

    panel = pygame.Rect(60, 25, 840, 545)
    game.panel(panel, game.CREAM, 28, game.PINK)
    clip = pygame.Rect(70, 35, 820, 525)

    # layout: find each row's height and the position of the final block
    rows, y = [], 0
    for item in CREDITS:
        k = item[0]
        h = {"gap": item[1] if k == "gap" else 0, "title": 138, "sub": 44, "flower": 46, "dishes": 56, "friends": 138,
             "head": 50, "name": 44, "line": 30, "final": 62, "finalsub": 44, "small": 34}[k]
        rows.append((item, y, h))
        y += h
    final_y = next(r[1] for r in rows if r[0][0] == "final")
    start_y = clip.bottom
    max_off = start_y + final_y - 250  # stop with the thank-you in the middle
    off = min(t * CREDIT_SPEED, max_off)

    _petals(game, game.t + t)
    game.canvas.set_clip(clip)
    cx = game.W // 2
    for item, ry, h in rows:
        yy = start_y + ry - off
        if yy < clip.top - 90 or yy > clip.bottom + 10:
            continue
        k = item[0]
        if k == "title":
            lg = _logo(game, 0.6)
            if lg:
                game.canvas.blit(lg, (cx - lg.get_width() // 2, yy + 4))
            else:
                game.text(item[1], 68, game.DPINK, (cx, yy + 56), center=True, bold=True)
        elif k == "sub":
            game.text(item[1], 22, game.BROWN, (cx, yy + 14), center=True)
        elif k == "flower":
            pygame.draw.line(game.canvas, (225, 210, 195), (cx - 150, yy + 22), (cx - 28, yy + 22), 2)
            pygame.draw.line(game.canvas, (225, 210, 195), (cx + 28, yy + 22), (cx + 150, yy + 22), 2)
            _flower(game, cx, yy + 22, 8, game.PINK)
            _leaf(game, cx - 12, yy + 24, math.pi + 0.3, 6)
            _leaf(game, cx + 12, yy + 24, -0.3, 6)
        elif k == "dishes":
            _dish_row(game, cx, yy + 26, t)
        elif k == "friends":
            _friends(game, cx, yy + 100, t, item[1])
        elif k == "head":
            _ribbon(game, item[1], cx, yy + 22)
        elif k == "name":
            game.text(item[1], 32, game.BROWN, (cx, yy + 20), center=True, bold=True)
        elif k == "line":
            game.text(item[1], 18, game.BROWN, (cx, yy + 12), center=True)
        elif k == "final":
            game.text(item[1], 40, game.DPINK, (cx, yy + 28), center=True, bold=True)
        elif k == "finalsub":
            game.text(item[1], 26, game.BROWN, (cx, yy + 20), center=True)
            for fx, col in ((cx - 130, game.PINK), (cx + 130, game.LAV), (cx - 170, game.BUTTER), (cx + 170, game.PINK)):
                _flower(game, fx, yy + 20, 6, col)
        elif k == "small":
            game.text(item[1], 14, (160, 140, 125), (cx, yy + 14), center=True)
    game.canvas.blit(_fade(game, "_fade_top", False), (clip.x, clip.y))
    game.canvas.blit(_fade(game, "_fade_bot", True), (clip.x, clip.bottom - 60))
    game.canvas.set_clip(None)

    game.text("Hold SPACE to speed up", 15, game.BROWN, (70, 590))
    if game.button((790, 582, 140, 44), "Back", size=20) or game.keyhit(pygame.K_ESCAPE):
        game.state = "menu"


def draw_settings(game, dt):
    game.bg()
    game.card((180, 50, 600, 540), "Settings")
    game.slider((300, 150, 300, 14), "master", "Master Volume")
    game.slider((300, 215, 300, 14), "music", "Music Volume")
    game.slider((300, 280, 300, 14), "sfx", "SFX Volume")
    fs = game.settings["fullscreen"]
    if game.button(
        (300, 330, 360, 46),
        f"Screen Mode: {'Fullscreen' if fs else 'Windowed'}",
        col=game.SAGE,
        size=20,
    ):
        game.settings["fullscreen"] = not fs
        game.apply_display()
    w, h = game.RES[game.settings["res"]]
    if game.button((300, 385, 360, 46), f"Resolution: {w}x{h}", col=game.SAGE, size=20):
        game.settings["res"] = (game.settings["res"] + 1) % len(game.RES)
        if not game.settings["fullscreen"]:
            game.apply_display()
    game.text("Controls: WASD move | E interact | Click select | ESC pause", 16, game.BROWN, (game.W / 2, 455), center=True)
    if game.button((380, 500, 200, 50), "Back"):
        if isinstance(game.restaurant, RestaurantData):
            game.restaurant.save_settings_only()
        game.state = game.settings_back


# ------------------------------------------------------------------ premium look
# Baking-table menu + loading screen.  Art lives in assets/ui (made by
# tools/make_logo.py and tools/make_menu_bg.py).  If the art is missing the old
# screens above are used, so the game never breaks.
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_INK = (122, 58, 70)
_CREAM = (255, 249, 236)


def _ui(game, name, alpha=False, folder="ui"):
    cache = game.__dict__.setdefault("_ui_cache", {})
    key = (folder, name)
    if key not in cache:
        try:
            img = pygame.image.load(os.path.join(_ROOT, "assets", folder, name))
            cache[key] = img.convert_alpha() if alpha else img.convert()
        except Exception:
            cache[key] = None
    return cache[key]


def _logo(game, scale):
    cache = game.__dict__.setdefault("_logo_cache", {})
    if scale not in cache:
        img = _ui(game, "logo.png", True)
        if img is None:
            cache[scale] = None
        else:
            w, h = img.get_size()
            cache[scale] = pygame.transform.smoothscale(img, (int(w * scale), int(h * scale)))
    return cache[scale]


def _shadow_text(game, s, size, col, pos, center=True, bold=True, sh=(92, 52, 40)):
    game.text(s, size, sh, (pos[0] + 2, pos[1] + 2), center=center, bold=bold)
    return game.text(s, size, col, pos, center=center, bold=bold)


def _motes(game, t):
    """Slow floating flour dust."""
    c = game.canvas
    cache = game.__dict__.setdefault("_mote_cache", {})
    for r in (2, 3, 4):
        if r not in cache:
            sf = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(sf, (255, 252, 244, 120), (r + 1, r + 1), r)
            cache[r] = sf
    for i in range(18):
        x = (i * 97 + math.sin(t * 0.5 + i * 1.7) * 28) % game.W
        y = (game.H - ((t * (10 + (i % 4) * 4) + i * 61) % (game.H + 20))) % game.H
        c.blit(cache[2 + i % 3], (x, y))


def _twinkle(game, x, y, r, t, phase):
    k = 0.5 + 0.5 * math.sin(t * 3.0 + phase)
    col = (int(255), int(214 + 30 * k), int(130 + 110 * k))
    rr = max(1, int(r * (0.5 + 0.7 * k)))
    c = game.canvas
    pygame.draw.polygon(c, col, [(x, y - rr * 2), (x + 1, y - 1), (x + rr * 2, y), (x + 1, y + 1),
                                 (x, y + rr * 2), (x - 1, y + 1), (x - rr * 2, y), (x - 1, y - 1)])


def draw_loading(game, dt):
    bg = _ui(game, "table.png")
    logo = _logo(game, 0.95)
    if bg is None or logo is None:
        return _classic_loading(game, dt)
    game.t += dt
    t = game.t
    c = game.canvas
    c.blit(bg, (0, 0))
    soft = pygame.Surface((game.W, game.H), pygame.SRCALPHA)
    soft.fill((70, 38, 24, 70))
    c.blit(soft, (0, 0))
    _motes(game, t)

    cx = game.W // 2
    lg = logo.get_rect(center=(cx, 238 + math.sin(t * 2.2) * 3))
    c.blit(logo, lg)
    for x, y, r, ph in ((lg.x + 70, lg.y + 20, 2, 0.0), (lg.right - 90, lg.y + 12, 3, 1.7), (lg.x + 20, lg.bottom - 60, 2, 3.1)):
        _twinkle(game, x, y, r, t, ph)

    prog = min(1.0, t / 1.7)
    msgs = ["Sifting the flour...", "Whisking the batter...", "Preheating the oven...", "Almost ready!"]
    msg = msgs[min(len(msgs) - 1, int(prog * len(msgs)))]
    _shadow_text(game, msg, 24, _CREAM, (cx, 358), bold=False)

    # bar: wooden tray with strawberry icing that fills up
    bar = pygame.Rect(0, 0, 380, 30)
    bar.center = (cx, 404)
    pygame.draw.rect(c, (84, 50, 40), bar.move(0, 4), border_radius=16)
    pygame.draw.rect(c, (255, 244, 226), bar, border_radius=16)
    pygame.draw.rect(c, _INK, bar, 3, border_radius=16)
    fw = max(0, int((bar.w - 10) * prog))
    if fw > 6:
        fill = pygame.Rect(bar.x + 5, bar.y + 5, fw, bar.h - 10)
        pygame.draw.rect(c, game.PINK, fill, border_radius=10)
        pygame.draw.rect(c, (252, 190, 198), (fill.x + 6, fill.y + 3, max(0, fill.w - 12), 4), border_radius=2)
        for k in range(0, fw - 8, 18):          # little sprinkles in the icing
            pygame.draw.circle(c, (255, 255, 255), (fill.x + 10 + k, fill.centery + (3 if (k // 18) % 2 else -2)), 2)
    berry = _ui(game, "mini_strawberry.png", True, "borders")
    if berry is not None:
        hx = bar.x + 8 + int((bar.w - 16) * prog)
        c.blit(berry, berry.get_rect(center=(hx, bar.centery - 2 + math.sin(t * 9) * 2)))
    _shadow_text(game, f"{int(prog * 100)}%", 16, _CREAM, (cx, 440), bold=True)

    fade = max(0.0, 1.0 - t / 0.35)             # soft fade-in from dark
    if fade > 0:
        ov = pygame.Surface((game.W, game.H))
        ov.fill((40, 22, 18))
        ov.set_alpha(int(255 * fade))
        c.blit(ov, (0, 0))
    if t > 1.9:
        game.state = "menu"


def _menu_item(game, label, cx, cy, enabled, t, idx):
    """Plain text entry on the baking paper. Hover = strawberry pointer + pink text."""
    rect = pygame.Rect(0, 0, 320, 40)
    rect.center = (cx, cy)
    hov = enabled and rect.collidepoint(game.mouse)
    size = 31
    if not enabled:
        col = (196, 178, 160)
    elif hov:
        col = game.DPINK
    else:
        col = game.BROWN
    wob = math.sin(t * 5 + idx) * 1.5 if hov else 0
    r = game.text(label, size, col, (cx, cy + wob), center=True, bold=True)
    if hov:
        berry = _ui(game, "mini_strawberry.png", True, "borders")
        if berry is not None:
            game.canvas.blit(berry, berry.get_rect(center=(r.x - 26, cy + wob)))
            game.canvas.blit(berry, berry.get_rect(center=(r.right + 26, cy + wob)))
        y = r.bottom + 1
        for x in range(r.x, r.right, 10):       # stitched underline
            pygame.draw.line(game.canvas, (244, 170, 180), (x, y), (min(x + 5, r.right), y), 2)
    if enabled and game.click and rect.collidepoint(game.click):
        game.click = None
        game.play("click")
        return True
    return False


def draw_menu(game, dt):
    bg = _ui(game, "table_paper.png")
    logo = _logo(game, 0.82)
    if bg is None or logo is None:
        return _classic_menu(game, dt)
    game.menu_t = getattr(game, "menu_t", 0.0) + dt
    t = game.menu_t
    c = game.canvas
    cx = game.W // 2
    c.blit(bg, (0, 0))
    _motes(game, t)

    # logo with whisk, gently floating
    lg = logo.get_rect(center=(cx + 18, 112 + math.sin(t * 2.0) * 3))
    c.blit(logo, lg)
    for x, y, r, ph in ((lg.x + 86, lg.y + 14, 2, 0.0), (lg.centerx + 40, lg.y + 10, 3, 1.4),
                        (lg.right - 80, lg.y + 40, 2, 2.6), (lg.x + 26, lg.centery, 2, 4.0)):
        _twinkle(game, x, y, r, t, ph)

    # tagline on the paper
    game.text("Day One at Your Very Own Cafe", 19, (150, 108, 98), (cx, 242), center=True)
    for dx in (-1, 1):
        pygame.draw.line(c, (232, 208, 176), (cx + dx * 120, 262), (cx + dx * 200, 262), 2)
    pygame.draw.circle(c, game.PINK, (cx, 262), 4)
    pygame.draw.circle(c, game.BUTTER, (cx, 262), 2)

    labels = ["New Game", "Continue", "How to Play", "Achievements", "Settings", "Credits", "Exit"]
    for i, label in enumerate(labels):
        enabled = label != "Continue" or game.restaurant.has_save()
        if _menu_item(game, label, cx, 296 + i * 44, enabled, t, i):
            if label == "New Game":
                game.setup_name = ""
                game.setup_gender = 3
                game.setup_avatar = 0
                game.state = "setup"
            elif label == "Continue":
                game.load_game()
            elif label == "How to Play":
                game.howto_page = 0
                game.state = "howto"
            elif label == "Achievements":
                game.ach_back = "menu"
                game.state = "achievements"
            elif label == "Settings":
                game.settings_back = "menu"
                game.state = "settings"
            elif label == "Credits":
                game.credits_t = 0.0
                game.state = "credits"
            elif label == "Exit":
                pygame.quit()
                raise SystemExit

    _shadow_text(game, "Made with love by Escara, Gonzaga & Hebres", 14, _CREAM, (cx, 620), bold=False)
