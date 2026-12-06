"""Visual-novel style story scene shown at the start of every day."""
import math
import random
import pygame
import ui_borders

# ---------------------------------------------------------------- script
DAY_LINES = {
    1: [
        "Deep breath, {name}. The sign says Little Whisk, and it is really mine.",
        "One stove, a few tables and a bell above the door. That is all a cozy cafe needs.",
        "And here comes the very first guest. Time to cook with love!",
    ],
    2: [
        "Yesterday felt like a dream, but the coins in the jar are real.",
        "I heard the neighbours whispering about my pancakes. No pressure... right?",
    ],
    3: [
        "A few familiar faces peeked in this morning. Regulars already!",
        "Remember their favorites, and they will remember me.",
    ],
    4: [
        "The bunnies keep telling all their friends about the cafe.",
        "More guests means more orders. I will keep my whisk close.",
    ],
    5: [
        "Five days in, and this place is starting to feel like home.",
        "Maybe it is time for a little more cozy: a plant, a lamp, a rug...",
    ],
    6: [
        "The cats have decided I am worth the wait. High praise from a cat!",
        "Let's not keep them waiting too long, though.",
    ],
    7: [
        "A full week! The bell above the door never stops ringing.",
        "Tired feet, happy heart. One more big push!",
    ],
    8: [
        "Even the bears are lining up now. That is a lot of fluffy customers.",
        "Good thing the tables are sturdy.",
    ],
    9: [
        "People are calling Little Whisk their favorite cafe in town.",
        "I cannot let that go to my head. Back to the stove!",
    ],
    10: [
        "Ten days. Ten whole days of Little Whisk.",
        "Whatever happens today, I am proud of this little cafe.",
    ],
    11: [
        "Tomorrow could be the biggest day yet, but today comes first.",
        "One dish at a time, {name}. One dish at a time.",
    ],
    12: [
        "The last day of my first season. It went by so fast.",
        "Let's make it count. Every dish today deserves to be perfect!",
    ],
}

ENDLESS_LINES = [
    ["Another sunrise, another day at Little Whisk.", "The line outside never ends, and I would not have it any other way."],
    ["The cafe hums like a happy kettle this morning.", "Let's see how long I can keep this up!"],
    ["Flour on my apron, a song in my head.", "Today is going to be a good one, {name}."],
    ["Somewhere in town, someone is craving pancakes.", "Lucky for them, I know just where to go."],
]

EVENT_LINES = {
    "rain": "Rain is tapping on the windows. Fewer guests today, but they will stay longer.",
    "rush": "Uh oh... I can hear a crowd outside. Rush hour is coming!",
    "critic": "A food critic is coming today. Everything has to be perfect!",
    "birthday": "Somebody is having a birthday today. Let's make it extra special!",
}

# (button label, reply line). Three are picked per day, purely for flavor.
CHOICES = [
    ("I'm ready!", "Apron on, whisk in hand. Let's go!"),
    ("A little nervous...", "That's okay. Even the best cakes start as a messy bowl."),
    ("Let's make today sweet!", "Sweet it is. Whisking first, worrying later."),
    ("Coffee first, then cafe.", "Just one quick sip... and then we open the door."),
    ("Bring on the customers!", "The bell is ringing. Open the door!"),
    ("One dish at a time.", "Slow and steady, just like a good simmer."),
]


def _day_lines(game):
    r = game.restaurant
    name = r.profile["name"]
    if r.day in DAY_LINES:
        base = list(DAY_LINES[r.day])
    else:
        base = list(random.Random(r.day * 31 + 5).choice(ENDLESS_LINES))
    lines = [(None, t.format(name=name)) for t in base]
    if game.event in EVENT_LINES:
        lines.append((None, EVENT_LINES[game.event]))
    lines.append(("Today's Goal", game.goal["text"] + f"  (+{game.goal['reward']} coins)"))
    return lines


def begin_story(game):
    """Called by start_day: switch to the story scene for the new day."""
    r = game.restaurant
    n = len(CHOICES)
    picks = [CHOICES[(r.day * 2 + i) % n] for i in range(3)]
    game.story = dict(
        lines=_day_lines(game),
        i=0,            # current line
        t=0.0,          # typewriter timer
        picks=picks,
        pick_at=len(_day_lines(game)) - 1,  # choices appear on the goal line
        sel=0,
        replied=False,
        fade=0.0,
    )
    game.state = "story"


# ---------------------------------------------------------------- helpers
def _wrap(font, text, width):
    out, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if font.size(t)[0] <= width or not cur:
            cur = t
        else:
            out.append(cur)
            cur = w
    out.append(cur)
    return out


def _poly(game, col, pts, alpha=255):
    if alpha >= 255:
        pygame.draw.polygon(game.canvas, col, pts)
        return
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0, y0 = min(xs), min(ys)
    s = pygame.Surface((max(xs) - x0 + 1, max(ys) - y0 + 1), pygame.SRCALPHA)
    pygame.draw.polygon(s, (*col, alpha), [(x - x0, y - y0) for x, y in pts])
    game.canvas.blit(s, (x0, y0))


def _bg_surface(game, day, event):
    """Dusky cafe-front scene, cached per (day, event)."""
    key = (day, event)
    cache = getattr(game, "_story_bg", None)
    if cache and cache[0] == key:
        return cache[1]
    W, H = game.W, game.H
    s = pygame.Surface((W, H))
    top, bot = ((196, 205, 225), (240, 200, 190)) if event == "rain" else ((250, 214, 180), (236, 160, 150))
    for y in range(H):
        k = y / H
        s.fill(tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)), (0, y, W, 1))
    # cafe front
    pygame.draw.rect(s, (214, 150, 140), (150, 170, 520, 470))
    pygame.draw.rect(s, (190, 120, 115), (150, 170, 520, 470), 6)
    pygame.draw.rect(s, (255, 248, 232), (150, 150, 520, 36), border_radius=8)
    for i in range(13):  # striped awning
        col = (240, 140, 150) if i % 2 == 0 else (255, 248, 232)
        pygame.draw.rect(s, col, (150 + i * 40, 186, 40, 34))
        pygame.draw.circle(s, col, (170 + i * 40, 220), 20)
    pygame.draw.rect(s, (120, 80, 70), (352, 260, 116, 380), border_top_left_radius=58, border_top_right_radius=58)
    pygame.draw.rect(s, (92, 64, 51), (352, 260, 116, 380), 5, border_top_left_radius=58, border_top_right_radius=58)
    pygame.draw.circle(s, (252, 232, 160), (448, 470), 6)
    for wx in (190, 510):  # windows
        pygame.draw.rect(s, (255, 236, 190), (wx, 290, 120, 150), border_radius=10)
        pygame.draw.rect(s, (92, 64, 51), (wx, 290, 120, 150), 5, border_radius=10)
        pygame.draw.line(s, (92, 64, 51), (wx + 60, 290), (wx + 60, 440), 4)
    # soft glow lights
    glow = pygame.Surface((W, H), pygame.SRCALPHA)
    rng = random.Random(day)
    for i in range(16):
        x = 150 + i * 34
        y = 232 + int(math.sin(i * 0.9) * 8)
        pygame.draw.circle(glow, (255, 240, 170, 90), (x, y), 14)
        pygame.draw.circle(glow, (255, 250, 210, 220), (x, y), 5)
    for _ in range(14):
        pygame.draw.circle(glow, (255, 255, 255, 40), (rng.randint(0, W), rng.randint(0, 300)), rng.randint(10, 28))
    s.blit(glow, (0, 0))
    # dim, like a dialogue-scene backdrop
    dim = pygame.Surface((W, H), pygame.SRCALPHA)
    dim.fill((70, 40, 50, 70))
    s.blit(dim, (0, 0))
    game._story_bg = (key, s)
    return s


def _draw_portrait(game):
    """Big half-body portrait of the character the player chose, bottom-left."""
    clip = pygame.Rect(0, 250, 330, game.H - 250)
    old = game.canvas.get_clip()
    game.canvas.set_clip(clip)
    pygame.draw.ellipse(game.canvas, (60, 35, 45), (20, game.H - 70, 300, 90))  # soft base shadow
    bob = math.sin(pygame.time.get_ticks() / 600.0) * 3
    game.draw_avatar(170, 505 + bob, game.restaurant.profile["avatar"], 5.2)
    game.canvas.set_clip(old)


def _draw_choices(game, st, dt):
    """Reference-style choice list on the right; the selected one gets a pink slash."""
    base_y = 280
    for i, (label, _reply) in enumerate(st["picks"]):
        r = pygame.Rect(560, base_y + i * 52, 380, 44)
        hov = r.collidepoint(game.mouse)
        if hov:
            st["sel"] = i
        sel = st["sel"] == i
        if sel:
            _poly(game, (240, 140, 150), [(r.x - 20, r.y + 2), (r.right + 20, r.y - 4), (r.right + 10, r.bottom + 2), (r.x - 30, r.bottom - 2)])
            _poly(game, (255, 255, 255), [(r.x - 12, r.y + 7), (r.right + 12, r.y + 1), (r.right + 4, r.bottom - 5), (r.x - 22, r.bottom - 8)])
        else:
            _poly(game, (60, 40, 50), [(r.x, r.y + 4), (r.right, r.y), (r.right - 6, r.bottom - 4), (r.x - 8, r.bottom - 6)], 150)
        col = (92, 64, 51) if sel else (255, 248, 232)
        game.text(label, 20, col, (r.centerx, r.centery - 2), center=True, bold=sel)
        if game.click and r.collidepoint(game.click):
            game.click = None
            st["sel"] = i
            return i
    return None


def draw_story(game, dt):
    st = game.story
    r = game.restaurant
    W, H = game.W, game.H
    lines = st["lines"]
    speaker, text = lines[st["i"]]

    # ---- background + diagonal panel + big day number
    game.canvas.blit(_bg_surface(game, r.day, game.event), (0, 0))
    _poly(game, (60, 38, 52), [(690, 0), (W, 0), (W, H), (560, H)], 120)
    _poly(game, (240, 140, 150), [(682, 0), (700, 0), (570, H), (552, H)], 200)
    game.text(f"DAY {r.day}", 64, (255, 248, 232), (W - 40, 24), right=True, bold=True)

    _draw_portrait(game)

    # ---- typewriter
    st["t"] += dt * 55
    shown = int(st["t"])
    done = shown >= len(text)

    # ---- dialogue box
    box = pygame.Rect(260, 470, 640, 140)
    _poly(game, (205, 170, 160), [(box.x + 6, box.y + 10), (box.right + 6, box.y + 4), (box.right - 8, box.bottom + 8), (box.x - 8, box.bottom + 6)])
    _poly(game, (255, 248, 232), [(box.x + 10, box.y), (box.right + 10, box.y - 6), (box.right - 4, box.bottom), (box.x - 4, box.bottom - 4)])
    pygame.draw.lines(game.canvas, (240, 140, 150), True, [(box.x + 10, box.y), (box.right + 10, box.y - 6), (box.right - 4, box.bottom), (box.x - 4, box.bottom - 4)], 3)

    ui_borders.draw_corner_charms(game.canvas, [(box.x + 10, box.y), (box.right + 10, box.y - 6), (box.right - 4, box.bottom), (box.x - 4, box.bottom - 4)])

    # name tag
    tag = speaker or r.profile["name"]
    tag_col = (156, 185, 140) if speaker else (214, 106, 122)
    tw = game.f(22, True).size(tag)[0] + 56
    tr = pygame.Rect(box.x + 6, box.y - 40, max(120, tw), 38)
    _poly(game, tag_col, [(tr.x + 14, tr.y), (tr.right + 14, tr.y), (tr.right, tr.bottom), (tr.x, tr.bottom)])
    game.text(tag, 22, (255, 255, 255), (tr.centerx + 7, tr.centery), center=True, bold=True)

    # wrapped text, revealed letter by letter
    font = game.f(24)
    wrapped = _wrap(font, text, box.w - 70)
    left = shown
    for i, ln in enumerate(wrapped[:3]):
        part = ln[:max(0, left)]
        left -= len(ln) + 1
        if part:
            game.canvas.blit(font.render(part, True, game.BROWN), (box.x + 34, box.y + 24 + i * 34))

    # ---- choices on the goal line (once) / next arrow
    choice = None
    has_choices = (st["i"] == st["pick_at"]) and not st["replied"]
    if done and has_choices:
        choice = _draw_choices(game, st, dt)
        for e in game.keys:
            if e.key in (pygame.K_UP, pygame.K_w):
                st["sel"] = (st["sel"] - 1) % len(st["picks"])
            elif e.key in (pygame.K_DOWN, pygame.K_s):
                st["sel"] = (st["sel"] + 1) % len(st["picks"])
            elif e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                choice = st["sel"]
    elif done:
        by = box.bottom - 26 + int(abs(math.sin(pygame.time.get_ticks() / 280.0)) * 4)
        pygame.draw.polygon(game.canvas, (214, 106, 122), [(box.right - 36, by - 8), (box.right - 20, by - 8), (box.right - 28, by + 4)])

    # ---- skip button + hints
    skip = game.button((W - 130, 100, 110, 38), "Skip >>", col=game.BUTTER, size=16)
    game.text("SPACE / Click: next", 14, (255, 248, 232), (W - 24, H - 22), right=True)

    if skip or game.keyhit(pygame.K_ESCAPE):
        game.state = "play"
        return

    if choice is not None:
        reply = st["picks"][choice][1]
        st["replied"] = True
        lines.append((None, reply))
        st["i"] += 1
        st["t"] = 0.0
        return

    advance = bool(game.click) or game.keyhit(pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER)
    if advance and not (done and has_choices):
        game.click = None
        if not done:
            st["t"] = len(text)          # finish the line instantly
        elif st["i"] >= len(lines) - 1:
            game.state = "play"          # story over -> the day begins
        else:
            st["i"] += 1
            st["t"] = 0.0
            game.play("click")
