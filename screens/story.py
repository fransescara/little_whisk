"""Visual-novel style story scene shown at the start of every day."""
import math
import random
import pygame
import ui_borders
import story_art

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
    """Choice list on the right: pencil-drawn paper strips, the selected one pops out in pink."""
    base_y = 280
    rects = [pygame.Rect(560, base_y + i * 54, 380, 44) for i in range(len(st["picks"]))]
    for i, r in enumerate(rects):
        if r.collidepoint(game.mouse):
            st["sel"] = i
    order = [i for i in range(len(rects)) if i != st["sel"]] + [st["sel"]]      # selected on top
    now = pygame.time.get_ticks() / 1000.0
    for i in order:
        label = st["picks"][i][0]
        r = rects[i]
        sel = st["sel"] == i
        shift = -16 - int(math.sin(now * 5) * 2) if sel else 0
        spr, pad = story_art.strip(r.w, r.h, sel)
        game.canvas.blit(spr, (r.x + shift - pad, r.y - pad - (2 if sel else 0)))
        col = (92, 64, 51) if sel else (255, 248, 232)
        game.text(label, 20, col, (r.centerx + shift, r.centery - 2), center=True, bold=sel)
    for i, r in enumerate(rects):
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
    now_s = pygame.time.get_ticks() / 1000.0
    game.canvas.blit(story_art.scene(game.event), (0, 0))
    story_art.draw_fx(game.canvas, now_s, game.event)
    _poly(game, (60, 38, 52), [(698, 0), (W, 0), (W, H), (566, H)], 135)
    game.canvas.blit(story_art.panel_edge(), (0, 0))
    sway = int(math.sin(now_s * 1.4) * 2)
    game.canvas.blit(story_art.day_sign(), (W - 290, 2 + sway))
    dtxt = f"DAY {r.day}"
    game.text(dtxt, 44, (236, 170, 186), (W - 155 + 2, 49 + sway + 3), center=True, bold=True)
    game.text(dtxt, 44, (214, 96, 122), (W - 155, 49 + sway), center=True, bold=True)

    _draw_portrait(game)

    # ---- typewriter
    st["t"] += dt * 55
    shown = int(st["t"])
    done = shown >= len(text)

    # ---- dialogue box
    box = pygame.Rect(260, 470, 640, 140)
    bsp, bpad = story_art.box(box.w, box.h)
    game.canvas.blit(bsp, (box.x - bpad, box.y - bpad))
    ui_borders.draw_corner_charms(game.canvas, [(box.x + 10, box.y), (box.right + 10, box.y - 6), (box.right - 4, box.bottom), (box.x - 4, box.bottom - 4)])

    # name ribbon
    tag = speaker or r.profile["name"]
    tag_col = (156, 185, 140) if speaker else (214, 106, 122)
    tw = game.f(22, True).size(tag)[0] + 56
    tw = max(120, tw)
    tr = pygame.Rect(box.x + 6, box.y - 40, tw, 38)
    tsp, tpad = story_art.tag(tw, tag_col)
    game.canvas.blit(tsp, (tr.x - tpad, tr.y - tpad + 4))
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
        game.canvas.blit(story_art.arrow(), (box.right - 46, by - 12))

    # ---- skip button + hints
    skip = game.button((W - 130, 112, 110, 38), "Skip >>", col=game.BUTTER, size=16)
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
