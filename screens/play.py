import math
import random
import pygame
import achievements
from customers import create_customer, REGULARS
from recipes import RECIPES, ING_ORDER, ING_COL, GAME_HELP, DESC, STATION, draw_dish_art, get_unlocked_recipes
import kitchen
from .shop import _draw_pantry
from .story import begin_story, _wrap

EVENTS = {
    "rain": ("Rainy Day", "Fewer customers, but they are extra patient."),
    "rush": ("Rush Hour!", "A big wave of customers is coming!"),
    "critic": ("Food Critic Visit", "Impress the critic for a big bonus!"),
    "birthday": ("Birthday Party", "Serve the birthday guest for 2.5x pay!"),
}

DAY_STORY = {
    1: "Opening day. Nobody knows your name yet.",
    2: "Word is spreading around town.",
    3: "A few familiar faces are coming back.",
    4: "The bunnies keep telling their friends.",
    5: "Your cafe is starting to feel like home.",
    6: "The cats have decided you're worth the wait.",
    7: "A full week! The bell never stops ringing.",
    8: "Even the bears are lining up now.",
    9: "People are calling this place their favorite.",
    10: "Little Whisk is the talk of the town.",
    11: "Tomorrow could be the biggest day yet.",
    12: "Last day of your first season. Make it count!",
}


# ---------------------------------------------------------------- helpers
def _seat(game, c):
    x, y = game.TABLES[c["table"]]
    return (x, y - 62)


def _add_float(game, s, x, y, col=None):
    game.floaties.append((s, x, y, 1.6, col or game.BROWN))


# ------------------------------------------------------- effects + cozy background
def _heart(c, x, y, s, col):
    pygame.draw.circle(c, col, (x - s // 2, y), s // 2 + 1)
    pygame.draw.circle(c, col, (x + s // 2, y), s // 2 + 1)
    pygame.draw.polygon(c, col, [(x - s - 1, y + 1), (x + s + 1, y + 1), (x, y + s + 3)])


# ------------------------------------------------------- juice / effects
FACE_DY = -24  # ayusin kung hindi tama ang pwesto ng mukha


def _burst(game, x, y, kinds, n=12):
    for _ in range(n):
        a = random.uniform(-math.pi * 0.95, -math.pi * 0.05)  # pataas
        sp = random.uniform(90, 210)
        game.parts.append(dict(
            kind=random.choice(kinds), x=x, y=y,
            vx=math.cos(a) * sp, vy=math.sin(a) * sp,
            t=0.0, life=random.uniform(0.7, 1.1), s=random.randint(5, 9),
        ))


def _puff(game, x, y):
    for _ in range(8):
        game.parts.append(dict(
            kind="puff", x=x + random.uniform(-14, 14), y=y + random.uniform(-6, 6),
            vx=random.uniform(-45, 45), vy=random.uniform(-70, -20),
            t=0.0, life=random.uniform(0.6, 0.9), s=random.randint(8, 13),
        ))


def _update_parts(game, dt):
    for p in game.parts:
        p["t"] += dt
        p["x"] += p["vx"] * dt
        p["y"] += p["vy"] * dt
        if p["kind"] != "puff":
            p["vy"] += 320 * dt  # gravity
    game.parts = [p for p in game.parts if p["t"] < p["life"]]


def _star(cv, x, y, r, col):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + math.cos(ang) * rr, y + math.sin(ang) * rr))
    pygame.draw.polygon(cv, col, pts)
    pygame.draw.polygon(cv, (230, 190, 80), pts, 1)


def _draw_parts(game):
    cv = game.canvas
    for p in game.parts:
        k = 1 - p["t"] / p["life"]
        x, y = int(p["x"]), int(p["y"])
        if p["kind"] == "heart":
            _heart(cv, x, y, max(2, int(p["s"] * (0.5 + 0.5 * k))), game.DPINK)
        elif p["kind"] == "star":
            _star(cv, x, y, max(3, p["s"] * (0.6 + 0.6 * k)), game.BUTTER)
        else:  # puff
            r = int(p["s"] * (1 + (1 - k) * 1.2))
            s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (235, 228, 222, int(190 * k)), (r, r), r)
            cv.blit(s, (x - r, y - r))


def _draw_happy_face(game, c):
    cv = game.canvas
    x, y = int(c["pos"][0]), int(c["pos"][1]) + FACE_DY
    for ex in (-8, 8):  # ^ ^ na mata
        pygame.draw.arc(cv, game.BROWN, (x + ex - 4, y - 4, 8, 8), 0.3, math.pi - 0.3, 2)
    pygame.draw.arc(cv, game.BROWN, (x - 6, y + 1, 12, 9), math.pi + 0.4, 2 * math.pi - 0.4, 2)
    for bx in (-14, 14):  # blush
        pygame.draw.circle(cv, (255, 170, 180), (x + bx, y + 5), 3)


# ------------------------------------------------------- cozy background
def _shade(col, d):
    return tuple(max(0, min(255, v + d)) for v in col[:3])


def _build_bg(game):
    """Isang beses lang ginagawa ang buong background, tapos naka-cache na."""
    W, H = game.W, game.H
    rng = random.Random(42)
    s = pygame.Surface((W, H))
    wood = game.WOOD
    top, bot = 142, 570

    # --- sahig: planks na may magkakaibang kulay, seams, grain at buhol
    s.fill(wood)
    pw = 60
    for x in range(0, W, pw):
        y = top - rng.randint(0, 120)
        while y < bot:
            ph = rng.randint(110, 210)
            tone = rng.randint(-9, 7)
            y0 = max(y, top)
            y1 = min(y + ph, bot)
            if y1 > y0:
                rect = pygame.Rect(x, y0, pw, y1 - y0)
                pygame.draw.rect(s, _shade(wood, tone), rect)
                for _ in range(3):  # grain
                    gx = x + rng.randint(8, pw - 8)
                    gy = rect.y + rng.randint(0, max(0, rect.h - 40))
                    gl = rng.randint(14, 38)
                    pygame.draw.line(s, _shade(wood, tone - 12), (gx, gy),
                                     (gx + rng.randint(-2, 2), min(gy + gl, rect.bottom)), 1)
                if rng.random() < 0.18 and rect.h > 50:  # buhol
                    kx = x + rng.randint(14, pw - 14)
                    ky = rect.y + rng.randint(15, rect.h - 15)
                    pygame.draw.ellipse(s, _shade(wood, tone - 16), (kx - 5, ky - 3, 10, 7), 1)
                    pygame.draw.ellipse(s, _shade(wood, tone - 10), (kx - 2, ky - 1, 4, 3))
                pygame.draw.line(s, _shade(wood, -26), (x, rect.bottom - 1), (x + pw, rect.bottom - 1), 2)
                pygame.draw.line(s, _shade(wood, 12), (x, rect.bottom + 1), (x + pw, rect.bottom + 1), 1)
            y += ph
        pygame.draw.line(s, _shade(wood, -24), (x, top), (x, bot), 2)
        pygame.draw.line(s, _shade(wood, 12), (x + 2, top), (x + 2, bot), 1)

    # --- dingding: guhit-guhit na wallpaper, wainscot, chair rail at baseboard
    pygame.draw.rect(s, (255, 235, 225), (0, 66, W, 76))
    for x in range(0, W, 40):
        pygame.draw.rect(s, (255, 242, 234), (x, 66, 20, 52))
    for x in range(10, W, 40):
        for yy in range(78, 116, 20):
            pygame.draw.circle(s, (252, 226, 220), (x + (10 if (yy // 20) % 2 else 0), yy), 2)
    pygame.draw.rect(s, (250, 217, 212), (0, 122, W, 14))
    for x in range(0, W, 48):
        pygame.draw.rect(s, (243, 203, 200), (x + 6, 125, 36, 8), 1, border_radius=3)
    pygame.draw.rect(s, (255, 248, 240), (0, 118, W, 5))
    pygame.draw.rect(s, (255, 248, 240), (0, 134, W, 8))
    pygame.draw.line(s, game.PINK, (0, 142), (W, 142), 4)

    # malambot na anino sa ilalim ng dingding
    sh = pygame.Surface((W, 12), pygame.SRCALPHA)
    for i in range(12):
        pygame.draw.line(sh, (120, 80, 60, int(55 * (1 - i / 12) ** 2)), (0, i), (W, i))
    s.blit(sh, (0, 144))

    # skirting sa gilid
    for sx in (0, W - 8):
        pygame.draw.rect(s, _shade(wood, -32), (sx, 146, 8, bot - 146))
    # --- kusina: checkered tiles na may rounded corners
    pygame.draw.rect(s, _shade(wood, -30), (22, 156, 292, 268), border_radius=14)
    kt = pygame.Surface((292, 268), pygame.SRCALPHA)
    t1, t2 = (255, 246, 236), (250, 226, 224)
    for ty in range(7):
        for tx in range(8):
            pygame.draw.rect(kt, t1 if (tx + ty) % 2 == 0 else t2, (tx * 40, ty * 40, 40, 40))
    mask = pygame.Surface((292, 268), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, 292, 268), border_radius=14)
    kt.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    s.blit(kt, (20, 150))
    pygame.draw.rect(s, (232, 196, 186), (20, 150, 292, 268), 3, border_radius=14)

    # --- welcome runner mula sa pinto
    dx = int(game.DOOR[0])
    rr = pygame.Rect(dx - 38, 430, 76, 120)
    pygame.draw.rect(s, _shade(wood, -34), rr.move(3, 4), border_radius=10)
    for fx in range(rr.x + 6, rr.right - 4, 8):  # palawit
        pygame.draw.line(s, (255, 246, 236), (fx, rr.y - 6), (fx, rr.y), 2)
    pygame.draw.rect(s, (246, 196, 202), rr, border_radius=10)
    pygame.draw.rect(s, (255, 246, 236), rr.inflate(-14, -14), 3, border_radius=8)
    for yy in range(rr.y + 28, rr.bottom - 20, 26):
        pygame.draw.polygon(s, (255, 246, 236), [(dx, yy - 7), (dx + 7, yy), (dx, yy + 7), (dx - 7, yy)])
        pygame.draw.polygon(s, (236, 160, 170), [(dx, yy - 3), (dx + 3, yy), (dx, yy + 3), (dx - 3, yy)])

    # --- sinag ng araw na parang galing sa bintana
    sun = pygame.Surface((W, H), pygame.SRCALPHA)
    for k in range(3):
        x0 = 640 + k * 95
        pygame.draw.polygon(sun, (255, 243, 196, 34),
                            [(x0, 150), (x0 + 60, 150), (x0 - 150, 480), (x0 - 210, 480)])
    s.blit(sun, (0, 0))

    # --- mainit na glow sa gitna + vignette sa gilid
    sw, sh_ = 96, 64
    vg = pygame.Surface((sw, sh_), pygame.SRCALPHA)
    for yy in range(sh_):
        for xx in range(sw):
            nx = (xx / (sw - 1) - 0.5) * 2
            ny = (yy / (sh_ - 1) - 0.5) * 2
            d = math.hypot(nx * 0.9, ny)
            if d < 0.6:
                vg.set_at((xx, yy), (255, 232, 180, int(26 * (1 - d / 0.6))))
            else:
                a = int(78 * min(1.0, (d - 0.6) / 0.7) ** 1.5)
                vg.set_at((xx, yy), (110, 60, 50, a))
    s.blit(pygame.transform.smoothscale(vg, (W, H)), (0, 0))
    return s.convert()


def _draw_motes(game):
    """Maliliit na alikabok na kumikislap sa sinag ng araw."""
    if not hasattr(game, "_motes"):
        rng = random.Random(9)
        game._motes = [
            (rng.uniform(300, 920), rng.uniform(0, 400), rng.uniform(0, 6.28),
             rng.uniform(5, 12), rng.choice((2, 3)))
            for _ in range(16)
        ]
        game._mote_spr = {}
        for rad in (2, 3):
            sp = pygame.Surface((rad * 4, rad * 4), pygame.SRCALPHA)
            pygame.draw.circle(sp, (255, 248, 220, 70), (rad * 2, rad * 2), rad * 2)
            pygame.draw.circle(sp, (255, 255, 240, 230), (rad * 2, rad * 2), rad)
            game._mote_spr[rad] = sp
    t = pygame.time.get_ticks() / 1000
    for bx, by, ph, spd, rad in game._motes:
        x = bx + math.sin(t * 0.5 + ph) * 16
        y = 160 + (by - t * spd) % 380
        spr = game._mote_spr[rad]
        spr.set_alpha(int(110 + 90 * math.sin(t * 1.3 + ph)))
        game.canvas.blit(spr, (x - rad * 2, y - rad * 2))


def _announce(game, names):
    for n in names:
        game.ach_today.append(n)
        game.toast(f"Achievement unlocked: {n}!", 3.5)
        game.play("bell")


def _goal_for_day(day):
    rng = random.Random(day * 104729 + 7)
    if day == 1:
        kind = "perfect"
    else:
        kind = rng.choice(["perfect", "combo", "earn", "fast", "nolost"])
    if kind == "perfect":
        target = 1 if day == 1 else min(6, 2 + day // 3)
        text = f"Serve {target} perfect dish{'es' if target > 1 else ''}"
    elif kind == "combo":
        target = 3 if day < 6 else 4
        text = f"Reach a x{target} perfect combo"
    elif kind == "earn":
        target = min(150, 30 + 10 * day)
        text = f"Earn {target} coins today"
    elif kind == "fast":
        target = min(5, 2 + day // 4)
        text = f"Serve {target} guests while they are still happy"
    else:
        target = 0
        text = "Do not lose any customers"
    return dict(kind=kind, target=target, text=text, reward=min(35, 12 + day))


def _goal_value(game):
    st = game.stats
    k = game.goal["kind"]
    return {
        "perfect": st["perfect"],
        "combo": st["best_combo"],
        "earn": st["earned"],
        "fast": st["fast"],
        "nolost": st["lost"],
    }[k]


def _goal_done(game):
    g = game.goal
    if g["kind"] == "nolost":
        return game.stats["lost"] == 0 and game.stats["served"] >= 3
    return _goal_value(game) >= g["target"]


def start_day(game, story=True):
    r = game.restaurant
    r.snapshot()
    r.day_start_coins = r.coins
    rng = random.Random(r.day * 7919 + 13)
    lvl = r.rep_level()
    endless = r.day > 12

    ev = None
    if r.day > 1:
        pool = ["none"] * 7 + ["rain"] * 4 + ["rush"] * 4 + ["birthday"] * 2
        if r.day >= 3:
            pool += ["critic"] * 3
        ev = rng.choice(pool)
        ev = None if ev == "none" else ev
    game.event = ev

    if endless:
        total = min(14 + (r.day - 12), 22)
        base_pat = max(38, 45 - (r.day - 12))
        gap = max(5.5, 9 - 0.3 * (r.day - 12))
    else:
        total = min(min(4 + 2 * (r.day - 1), 12) + (lvl - 1) // 2, 14)
        base_pat = max(45, 80 - 8 * (r.day - 1))
        gap = 13 if r.day == 1 else 9
    if ev == "rain":
        total = max(3, total - 2)
        base_pat *= 1.3
        gap *= 1.3
    if ev == "rush":
        total += 2
    game.total = total
    game.maxpat = base_pat * r.cozy_patience()
    game.gap = gap

    # pantry safety net: a neighbour lends a little so you can never get stuck
    low = []
    for name in get_unlocked_recipes(r.owned):
        for ing in RECIPES[name]["ing"]:
            if r.stock.get(ing, 0) < 2:
                r.stock[ing] = 2
                low.append(ing)

    game.player = [250.0, 400.0]
    game.held = []
    game.sim = []
    game.customers = []
    game.floaties = []
    game.parts = []
    game.cid = 0
    game.selected = None
    game.spawned = 0
    game.spawn_t = 2.0
    game.critic_done = False
    game.ntables = r.table_count()
    game.goal = _goal_for_day(r.day)
    game.helper = dict(pos=[300.0, 190.0], t=0.0) if "helper" in r.owned else None
    game.ach_today = []
    game.stats = dict(
        earned=0, served=0, lost=0, stars=[], perfect=0,
        streak=0, best_combo=0, fast=0,
    )
    story = DAY_STORY.get(r.day, "")
    game.banner = (f"Day {r.day} - OPEN!", 2.6 if (ev or endless) else (3.0 if story else 2.0))
    if ev:
        game.banner_sub = EVENTS[ev][1]
    elif endless:
        game.banner_sub = "Endless Mode: how long can you keep up?"
    else:
        game.banner_sub = story
    game.closing = 0
    game.unlock_pop = None
    game.state = "play"
    r.pending_shop = False
    if story:
        begin_story(game)  # visual-novel scene first, then the day starts
    if low:
        game.toast("A neighbour lent you " + ", ".join(sorted(set(low))) + ". Restock in the shop!", 4)


def _spawn(game):
    r = game.restaurant
    used = {c["table"] for c in game.customers}
    free = [i for i in range(game.ntables) if i not in used]
    if not free:
        return False
    role = None
    if game.event == "birthday" and game.spawned == 1:
        role = "birthday"
    elif game.event == "critic" and not game.critic_done and game.spawned >= game.total // 2:
        role = "critic"
        game.critic_done = True
    regular = None
    if role is None and r.day >= 2 and random.random() < 0.3:
        here = {c["name"] for c in game.customers if c["name"]}
        cands = [x for x in REGULARS if x[0] not in here]
        if cands:
            regular = random.choice(cands)
    game.cid += 1
    cu = create_customer(
        cid=game.cid,
        table_idx=random.choice(free),
        door_pos=game.DOOR,
        maxpat=game.maxpat,
        day=r.day,
        spawned=game.spawned,
        unlocked_recipes=get_unlocked_recipes(r.owned),
        shirts=[game.PINK, game.SAGE, game.LAV, game.BUTTER],
        regular=regular,
        regs=r.regulars,
        role=role,
    )
    game.customers.append(cu)
    game.spawned += 1
    if role == "critic":
        game.toast("The Food Critic has arrived!", 3)
    elif role == "birthday":
        game.toast("It's their birthday! Make it special.", 3)
    return True


def _lose_customer(game, c):
    r = game.restaurant
    c["state"] = "leave"
    game.stats["lost"] += 1
    game.stats["stars"].append(0)
    game.stats["streak"] = 0
    r.totals["lost"] += 1
    r.add_rep(-2)
    _add_float(game, "Left unhappy...", c["pos"][0], c["pos"][1] - 50, game.RED)
    _puff(game, c["pos"][0], c["pos"][1] - 20)
    game.play("bad")


def _take_order(game, c, by_helper=False):
    c["state"] = "ordered"
    c["ot"] = pygame.time.get_ticks()
    game.selected = game.selected or c["id"]
    game.play("bell")
    if by_helper:
        _add_float(game, "Order taken!", c["pos"][0], c["pos"][1] - 60, game.SAGE)
    else:
        game.toast(f"Order: {c['order']}! Use the {STATION[c['order']]}.")


# ---------------------------------------------------------------- update
def _update_helper(game, dt):
    h = game.helper
    if not h:
        return
    cands = [c for c in game.customers if c["state"] == "wait" and c["think"] <= 0]
    home = (292.0, 318.0)
    tgt = home
    target_c = None
    if cands:
        target_c = max(cands, key=lambda c: c["w"])
        tx, ty = game.TABLES[target_c["table"]]
        tgt = (tx + 62, ty + 10)
    d = math.hypot(tgt[0] - h["pos"][0], tgt[1] - h["pos"][1])
    if d > 4:
        h["pos"][0] += (tgt[0] - h["pos"][0]) / d * 130 * dt
        h["pos"][1] += (tgt[1] - h["pos"][1]) / d * 130 * dt
    if target_c and d < 14:
        h["t"] += dt
        if h["t"] >= 1.0:
            h["t"] = 0
            _take_order(game, target_c, by_helper=True)
    else:
        h["t"] = 0


def _update_sim(game, dt):
    for s in game.sim:
        if s["t"] > 0:
            s["t"] -= dt
            if s["t"] <= 0:
                s["t"] = 0
                game.play("bell")
                game.toast(f"{s['recipe']} is ready on the counter!")
        else:
            s["burn"] -= dt
            if s["burn"] <= 0 and not s["burnt"]:
                s["burnt"] = True
                s["q"] = 1
                game.toast(f"Oh no, the {s['recipe']} overcooked!")
                game.play("bad")


def _update_play(game, dt):
    r = game.restaurant
    k = pygame.key.get_pressed()
    p = game.player
    dx = (k[pygame.K_d] or k[pygame.K_RIGHT]) - (k[pygame.K_a] or k[pygame.K_LEFT])
    dy = (k[pygame.K_s] or k[pygame.K_DOWN]) - (k[pygame.K_w] or k[pygame.K_UP])
    if dx or dy:
        n = math.hypot(dx, dy)
        p[0] += dx / n * 230 * dt
        p[1] += dy / n * 230 * dt
    p[0] = max(30, min(930, p[0]))
    p[1] = max(236, min(535, p[1]))
    if p[0] < 332 and 408 < p[1] < 488:  # the serving counter is solid
        opts = [(p[1] - 408, 1, 408), (488 - p[1], 1, 488), (332 - p[0], 0, 332)]
        _, axis, val = min(opts)
        p[axis] = val

    if game.banner[1] > 0:
        game.banner = (game.banner[0], game.banner[1] - dt)
    if game.unlock_pop:
        game.unlock_pop[1] -= dt
        if game.unlock_pop[1] <= 0:
            game.unlock_pop = None
    _update_parts(game, dt)
    if game.closing > 0:
        game.closing -= dt
        if game.closing <= 0:
            _end_day(game)
        return

    if game.spawned < game.total:
        game.spawn_t -= dt
        if game.spawn_t <= 0:
            if _spawn(game):
                late = game.spawned >= game.total // 2
                game.spawn_t = 4.0 if (game.event == "rush" and late) else game.gap
            else:
                game.spawn_t = 1.5

    _update_helper(game, dt)
    _update_sim(game, dt)

    for c in list(game.customers):
        tx, ty = _seat(game, c) if c["state"] != "leave" else game.DOOR
        if c["state"] in ("walk", "leave"):
            d = math.hypot(tx - c["pos"][0], ty - c["pos"][1])
            if d < 4:
                if c["state"] == "walk":
                    c["state"] = "wait"
                    c["arr"] = pygame.time.get_ticks()
                    game.play("bell")
                else:
                    game.customers.remove(c)
            else:
                sp = 150 * c["speed"]
                c["pos"][0] += (tx - c["pos"][0]) / d * sp * dt
                c["pos"][1] += (ty - c["pos"][1]) / d * sp * dt
        elif c["state"] in ("wait", "ordered"):
            c["pat"] -= dt
            if c["state"] == "wait":
                if c["think"] > 0:
                    c["think"] -= dt
                else:
                    c["w"] += dt
            if c["pat"] <= 0:
                _lose_customer(game, c)
        elif c["state"] == "eating":
            c["timer"] -= dt
            if c["timer"] <= 0:
                c["state"] = "leave"

    game.floaties = [
        (s, x, y - 30 * dt, t - dt, col)
        for s, x, y, t, col in game.floaties
        if t - dt > 0
    ]
    if game.spawned >= game.total and not game.customers and game.closing <= 0:
        game.closing = 1.8
        game.banner = ("CLOSED", 1.8)
        game.banner_sub = ""


# ---------------------------------------------------------------- actions
def _toss(game):
    if not game.held:
        game.toast("You are not carrying anything.")
        return
    d = game.held.pop()
    for c in game.customers:
        if c["id"] == d["cid"]:
            c["cooked"] = False
    game.toast(f"Tossed the {d['recipe']}. Cook again when ready!")


def _collect(game, s):
    game.sim.remove(s)
    game.held.append(dict(recipe=s["recipe"], q=s["q"], cid=s["cid"]))
    game.play("coin")
    game.toast(f"Picked up the {s['recipe']}! Serve it!")


def _interact_counter(game):
    """E at the serving counter: pick up what finished simmering."""
    ready = [q for q in game.sim if q["t"] <= 0]
    if ready:
        if len(game.held) < game.restaurant.max_hold():
            _collect(game, ready[0])
        else:
            game.toast("Hands full! Serve a dish first.")
    elif game.sim:
        game.toast("Still cooking... it will show up here when ready!")
    else:
        game.toast("Nothing on the counter yet.")


def _interact_station(game, st):
    """E at the stove / toaster / blender."""
    r = game.restaurant
    hold_max = r.max_hold()
    pend_all = [c for c in game.customers if c["state"] == "ordered" and not c["cooked"]]
    pend = [c for c in pend_all if STATION[c["order"]] == st]
    if not pend:
        if pend_all:
            o = pend_all[0]["order"]
            game.toast(f"{o} is made at the {STATION[o]}!")
        elif any(q["t"] <= 0 for q in game.sim):
            game.toast("A dish is ready - pick it up at the counter!")
        elif game.sim:
            game.toast("Still cooking... take another order meanwhile!")
        elif game.held:
            game.toast("Carry your dish to the customer. (T tosses it)")
        else:
            game.toast("No orders to cook yet - take an order first!")
        return
    if len(game.held) >= hold_max:
        game.toast("Hands full! Serve a dish first.")
        return
    ch = next((c for c in pend if c["id"] == game.selected), pend[0])
    _start_cook(game, ch)


def _interact(game):
    p = game.player
    r = game.restaurant
    if kitchen.near_counter(p):
        _interact_counter(game)
        return
    st = kitchen.station_at(p)
    if st:
        _interact_station(game, st)
        return

    best, bd = None, 100
    for c in game.customers:
        if c["state"] in ("wait", "ordered"):
            tx, ty = game.TABLES[c["table"]]
            d = math.hypot(p[0] - tx, p[1] - ty)
            if d < bd:
                best, bd = c, d
    if not best:
        game.toast("Nothing to interact with here.")
        return
    if best["state"] == "wait":
        if best["think"] > 0:
            game.toast("They are still reading the menu...")
            return
        _take_order(game, best)
    else:
        dish = next((d for d in game.held if d["recipe"] == best["order"] and d["cid"] == best["id"]), None)
        dish = dish or next((d for d in game.held if d["recipe"] == best["order"]), None)
        if dish:
            _serve(game, best, dish)
        elif game.held:
            best["pat"] = max(0.1, best["pat"] - 6)
            game.stats["streak"] = 0
            _add_float(game, "Wrong dish! -patience", best["pos"][0], best["pos"][1] - 60, game.RED)
            game.play("bad")
            game.toast(f"That's not their order! They want {best['order']}.")
        else:
            game.toast(f"They are waiting for {best['order']}.")


def _serve(game, c, dish):
    r = game.restaurant
    st = game.stats
    q = dish["q"]
    rec = RECIPES[c["order"]]
    frac = c["pat"] / c["maxpat"]
    stars = max(1, min(5, 1 + q + (1 if frac > 0.4 else 0)))
    tip = {3: 4, 2: 2, 1: 0}[q] + c["tip"]
    pay = rec["price"] + tip + r.cozy_coins()
    if game.event == "birthday":
        pay += 1
    if c["role"] == "birthday":
        pay = int(pay * 2.5)
    if c["name"] and c["friend"] and c["order"] == c["fav"]:
        pay += 5
        _add_float(game, "Favorite dish! +5", c["pos"][0] + 40, c["pos"][1] - 90, game.DPINK)

    if q == 3:
        st["streak"] += 1
        st["perfect"] += 1
        r.totals["perfect"] += 1
        if st["streak"] >= 3:
            combo = min(5, st["streak"] - 2)
            pay += combo
            _add_float(game, f"Combo x{st['streak']}! +{combo}", c["pos"][0] - 40, c["pos"][1] - 90, game.DPINK)
    else:
        st["streak"] = 0
    st["best_combo"] = max(st["best_combo"], st["streak"])
    r.flags["best_combo"] = max(r.flags.get("best_combo", 0), st["streak"])

    rep_gain = stars - 2
    if c["role"] == "critic":
        if stars >= 5:
            pay += 40
            rep_gain += 8
            r.flags["critic5"] = True
            _add_float(game, "The critic loved it! +40", c["pos"][0], c["pos"][1] - 100, game.DPINK)
        elif stars <= 2:
            rep_gain -= 5
            _add_float(game, "The critic frowned...", c["pos"][0], c["pos"][1] - 100, game.RED)

    r.coins += pay
    st["earned"] += pay
    st["served"] += 1
    st["stars"].append(stars)
    if frac > 0.5:
        st["fast"] += 1
    r.totals["served"] += 1

    # first time this dish is served -> it unlocks in the Recipe Book
    if c["order"] not in r.dishes:
        r.dishes.append(c["order"])
        game.unlock_pop = [c["order"], 4.0]
        game.recipe_sel = list(RECIPES).index(c["order"])

    if c["name"] and stars >= 3:
        rec_d = r.regulars.setdefault(c["name"], dict(happy=0, visits=0))
        rec_d["visits"] += 1
        rec_d["happy"] += 1
        if rec_d["happy"] == 3:
            _add_float(game, f"{c['name']} is now your friend!", c["pos"][0], c["pos"][1] - 110, game.DPINK)
            game.toast(f"{c['name']} is now your friend! They will order their favorite.", 3.5)

    if r.add_rep(rep_gain):
        game.toast(f"Reputation up! Lv {r.rep_level()}", 3)
    c["state"] = "eating"
    c["timer"] = 2.0
    game.held.remove(dish)
    _add_float(game, f"+{pay} coins", c["pos"][0], c["pos"][1] - 60, game.DPINK)
    game.play("coin")

    # hearts at stars kapag masaya ang customer
    sx, sy = c["pos"][0], c["pos"][1] - 40
    if stars >= 5:
        _burst(game, sx, sy, ["heart", "star"], 16)
    elif stars == 4:
        _burst(game, sx, sy, ["heart"], 10)

    if game.selected == c["id"]:
        game.selected = None
    _announce(game, achievements.check(game))


# ---------------------------------------------------------------- cooking
def _start_cook(game, c):
    r = game.restaurant
    rec = RECIPES[c["order"]]
    for ing in rec["ing"]:
        if r.stock.get(ing, 0) <= 0:
            game.toast(f"Out of {ing}! Press Shop (B) to restock.", 3)
            game.play("bad")
            return
    kind = rec["game"]
    width = rec.get("zw", 0.24) + (0.08 if r.day == 1 else 0) + (0.1 if "stove" in r.owned else 0)
    if kind == "hold":
        width = 0.2 + (0.08 if r.day == 1 else 0) + (0.1 if "stove" in r.owned else 0)
        z0 = random.uniform(0.4, 0.9 - width)
    else:
        z0 = random.uniform(0.2, 0.8 - width)
    game.ck = dict(
        c=c, step=0, mist=0, phase="ing", kind=kind,
        m=0.0, dir=1, t=0.0, zone=(z0, width),
        armed=False, started=False, last=None, used=[],
    )
    game.state = "cook"


def _cancel_cook(game):
    r = game.restaurant
    for ing in game.ck["used"]:
        r.stock[ing] = r.stock.get(ing, 0) + 1
    game.state = "play"


def _finish_cook(game, hit):
    ck = game.ck
    q = (3 if ck["mist"] == 0 else 2) if hit else 1
    c = ck["c"]
    c["cooked"] = True
    game.held.append(dict(recipe=c["order"], q=q, cid=c["id"]))
    game.toast(
        ["", "Rough one... lower tip.", "Tasty! Serve it!", "PERFECT! Serve it!"][q],
        3,
    )
    game.play("coin" if q > 1 else "bad")
    label, col = [("", None), ("Rough...", game.RED), ("Tasty!", game.SAGE), ("PERFECT!", game.DPINK)][q]
    _add_float(game, label, game.player[0], game.player[1] - 100, col)
    game.state = "play"


def _start_simmer(game):
    ck = game.ck
    r = game.restaurant
    c = ck["c"]
    rec = RECIPES[c["order"]]
    c["cooked"] = True
    game.sim.append(dict(
        recipe=c["order"], q=2 if ck["mist"] == 0 else 1, cid=c["id"],
        t=float(rec["cook"]), total=float(rec["cook"]), burn=8.0, burnt=False,
    ))
    if len(game.sim) >= 2:
        r.flags["multi"] = True
    game.toast("Simmering! Take other orders - collect it at the stove when ready.", 3.5)
    game.play("cook")
    game.state = "play"
    _announce(game, achievements.check(game))


# ---------------------------------------------------------------- drawing
def _hint(game):
    if game.restaurant.day != 1:
        return ""
    cs = game.customers
    if game.held:
        return "Carry the dish to the matching customer and press E to serve!"
    if any(q["state"] == "ordered" and not q["cooked"] for q in cs):
        o = next(q for q in cs if q["state"] == "ordered" and not q["cooked"])["order"]
        return f"Go to the {STATION[o]} (see the ! bubble) and press E to cook the order."
    if any(q["state"] == "wait" for q in cs):
        return "Walk up to the customer with the ! bubble and press E to take their order."
    return "Welcome! Your first customer is on the way..."


def _bottom_bar(game):
    pygame.draw.rect(game.canvas, game.CREAM, (0, 570, game.W, 70))
    pygame.draw.line(game.canvas, game.PINK, (0, 570), (game.W, 570), 3)
    if game.button((15, 580, 130, 50), "Recipes (R)", col=game.BUTTER, size=16):
        game.recipes_back = "play"
        game.state = "recipes"
    if game.button((155, 580, 110, 50), "Pause", col=game.LAV, size=18):
        game.confirm = False
        game.state = "pause"
    low = any(game.restaurant.stock.get(i, 0) <= 2 for i in ING_ORDER)
    if game.button((275, 580, 110, 50), "Shop (B)", col=game.SAGE if low else game.BUTTER, size=16):
        game.state = "pantry"
    h = _hint(game)
    if h:
        game.text(h, 15, game.BROWN, (400, 598))
    else:
        # key chips: [E] interact  [T] toss dish  [R] recipes  [Esc] pause
        kx = 400
        for key, label in (("E", "interact"), ("T", "toss dish"), ("R", "recipes"), ("Esc", "pause")):
            w = 38 if len(key) > 1 else 26
            game.rrect((kx, 583, w, 26), game.WHITE, 7, (200, 180, 165), shadow=True)
            game.text(key, 14, game.DPINK, (kx + w // 2, 596), center=True, bold=True)
            game.text(label, 15, game.BROWN, (kx + w + 7, 587))
            kx += w + 82
    mx = game.restaurant.max_hold()
    if mx > 1:
        game.text(f"Carrying {len(game.held)}/{mx}", 16, game.DPINK, (game.W - 20, 596), right=True, bold=True)


def _draw_rain(game):
    c = game.canvas
    if not hasattr(game, "_rain_ov"):
        game._rain_ov = pygame.Surface((game.W, game.H), pygame.SRCALPHA)
        game._rain_ov.fill((120, 140, 190, 38))
    c.blit(game._rain_ov, (0, 0))
    t = pygame.time.get_ticks() / 1000
    for i in range(55):
        x = (i * 97 + int(t * 40)) % game.W
        y = (i * 53 + int(t * 320)) % 480 + 80
        pygame.draw.line(c, (190, 210, 240), (x, y), (x - 4, y + 14), 2)


def _soft_shadow(game, y, h=10):
    if not hasattr(game, "_shadow_ov"):
        s = pygame.Surface((game.W, h), pygame.SRCALPHA)
        for i in range(h):
            pygame.draw.line(s, (120, 80, 60, int(55 * (1 - i / h) ** 2)), (0, i), (game.W, i))
        game._shadow_ov = s
    game.canvas.blit(game._shadow_ov, (0, y))


def _draw_stove_area(game):
    c = game.canvas
    r = game.restaurant
    pending = {STATION[q["order"]] for q in game.customers if q["state"] == "ordered" and not q["cooked"]}
    ready = {STATION[s["recipe"]] for s in game.sim if s["t"] <= 0}
    kitchen.draw(game, pending, set())
    kitchen.draw_slots(game)


def draw_play(game, dt=0.0):
    if dt > 0:
        if game.keyhit(pygame.K_ESCAPE):
            game.confirm = False
            game.state = "pause"
            return
        if game.keyhit(pygame.K_e):
            _interact(game)
        if game.keyhit(pygame.K_t):
            _toss(game)
        if game.keyhit(pygame.K_r):
            game.recipes_back = "play"
            game.state = "recipes"
        if game.keyhit(pygame.K_b):
            game.state = "pantry"
        if game.state != "play":
            return
        _update_play(game, dt)

    r = game.restaurant
    c = game.canvas
    if not hasattr(game, "_bg_cache"):
        game._bg_cache = _build_bg(game)
    c.blit(game._bg_cache, (0, 0))
    _draw_stove_area(game)
    _draw_motes(game)

    if "plant" in r.owned:
        pygame.draw.rect(c, (200, 120, 90), (895, 175, 30, 25))
        pygame.draw.circle(c, game.SAGE, (910, 165), 20)
    if "lamp" in r.owned:
        pygame.draw.rect(c, game.BROWN, (345, 180, 6, 40))
        pygame.draw.polygon(c, game.BUTTER, [(335, 180), (361, 180), (350, 155), (346, 155)])
    if "art" in r.owned:
        for ax, col in ((600, game.PINK), (660, game.SAGE), (720, game.LAV)):
            pygame.draw.rect(c, game.BROWN, (ax, 82, 44, 38), 3, border_radius=4)
            pygame.draw.circle(c, col, (ax + 22, 101), 9)
    if "lights" in r.owned:
        pts = [(x, 146 + int(7 * math.sin(x / 28))) for x in range(300, 590, 20)]
        pygame.draw.lines(c, game.BROWN, False, pts, 2)
        for i, (x, y) in enumerate(pts):
            col = (game.BUTTER, game.PINK, game.SAGE, game.LAV)[i % 4]
            pygame.draw.circle(c, col, (x, y + 6), 5)
    if "statue" in r.owned:
        pygame.draw.ellipse(c, (245, 220, 120), (835, 100, 42, 36))
        pygame.draw.polygon(c, (245, 220, 120), [(840, 108), (846, 90), (852, 108)])
        pygame.draw.polygon(c, (245, 220, 120), [(860, 108), (866, 90), (872, 108)])
        pygame.draw.circle(c, game.BROWN, (850, 116), 2)
        pygame.draw.circle(c, game.BROWN, (862, 116), 2)

    # door mat
    mat = pygame.Rect(game.DOOR[0] - 40, 546, 80, 24)
    game.rrect(mat, (170, 120, 90), 8, (140, 95, 70))
    for mx_ in range(mat.x + 10, mat.right - 6, 12):
        pygame.draw.line(c, (195, 150, 115), (mx_, mat.y + 5), (mx_, mat.bottom - 5), 2)
    game.text("WELCOME", 11, game.CREAM, mat.center, center=True, bold=True)

    # tables
    busy = {cu["table"]: cu["state"] for cu in game.customers if cu["state"] in ("wait", "ordered", "eating")}
    for i in range(game.ntables):
        x, y = game.TABLES[i]
        kitchen.draw_table(game, x, y, i == 5, i not in busy)
        # highlight when occupied
        if busy.get(i) == "wait":
            pygame.draw.ellipse(c, game.BUTTER, (x - 54, y - 36, 108, 68), 3)
        elif busy.get(i) == "ordered":
            pygame.draw.ellipse(c, game.SAGE, (x - 54, y - 36, 108, 68), 3)

    # Order tickets: a rail just above the Recipes / Pause / Shop bar
    ords = sorted([q for q in game.customers if q["state"] == "ordered"], key=lambda q: q["ot"])
    if not ords:
        game.text("ORDER TICKETS", 13, (196, 148, 128), (16, 508), bold=True)
        game.text("Orders will appear here once you take them.", 15, (176, 134, 116), (16, 530))
    now_s = pygame.time.get_ticks() / 1000
    for i, o in enumerate(ords[:7]):
        rect = pygame.Rect(14 + i * 132, 502, 124, 64)
        sel = o["id"] == game.selected
        fr = max(0, o["pat"]) / o["maxpat"]
        urgent = fr < 0.25 and int(now_s * 3) % 2 == 0
        border = game.RED if urgent else (game.DPINK if sel else (225, 210, 195))
        # drop shadow + card
        game.rrect(rect.move(0, 3), (235, 205, 200), 10)
        game.rrect(rect, game.WHITE, 10, border)
        pygame.draw.circle(c, (255, 235, 225), (rect.right - 22, rect.y + 22), 17)
        game.draw_dish(o["order"], rect.right - 22, rect.y + 22, 12)
        game.text(o["order"], 14, game.BROWN, (rect.x + 8, rect.y + 6), bold=True)
        cooking = any(s["cid"] == o["id"] for s in game.sim)
        label = "ready!" if (o["cooked"] and not cooking) else ("simmering" if cooking else "to cook")
        game.text(label, 13, game.SAGE if o["cooked"] else game.DPINK, (rect.x + 8, rect.y + 28))
        pygame.draw.rect(c, (225, 210, 195), (rect.x + 8, rect.y + 48, 108, 7), border_radius=4)
        pc = game.SAGE if fr > 0.5 else (game.BUTTER if fr > 0.25 else game.RED)
        pygame.draw.rect(c, pc, (rect.x + 8, rect.y + 48, max(2, 108 * fr), 7), border_radius=4)
        if game.click and rect.collidepoint(game.click):
            game.selected = o["id"]
            game.click = None

    for cu in sorted(game.customers, key=lambda q: q["pos"][1]):
        game.draw_customer(cu)
        if cu["state"] == "eating":
            _draw_happy_face(game, cu)
        if cu["state"] == "eating":
            tx, ty = game.TABLES[cu["table"]]
            game.draw_dish(cu["order"], int(tx), int(ty), 14)
    for cu in game.customers:
        if cu["state"] in ("wait", "ordered", "eating"):
            tx, ty = game.TABLES[cu["table"]]
            if cu["role"] == "critic":
                lab = "Food Critic"
            elif cu["role"] == "birthday":
                lab = "Birthday!"
            elif cu["name"]:
                lab = f"{cu['name']}: {cu['trait']}"
            else:
                lab = cu["trait"]
            rr = game.text(lab, 13, game.BROWN, (tx + (8 if cu["friend"] else 0), ty + 46), center=True, bold=bool(cu["name"]))
            if cu["friend"]:
                _heart(c, rr.left - 12, ty + 46, 5, game.DPINK)

    p = game.player
    if game.helper:
        hp = game.helper["pos"]
        game.draw_avatar(int(hp[0]), int(hp[1]), 1, 0.8)
        game.text("helper", 12, game.BROWN, (hp[0], hp[1] + 38), center=True)
    game.draw_avatar(int(p[0]), int(p[1]), r.profile["avatar"], 1.0)
    n = len(game.held)
    for i, d in enumerate(game.held):
        ox = (i - (n - 1) / 2) * 38
        game.draw_dish(d["recipe"], int(p[0] + ox), int(p[1]) - 58, 17)
        game.text("*" * d["q"], 18, game.DPINK, (p[0] + ox, p[1] - 80), center=True, bold=True)

    if game.event == "rain":
        _draw_rain(game)

    _draw_parts(game)

    for s, x, y, t, col in game.floaties:
        game.text(s, 22, col, (x, y), center=True, bold=True)

    # Top bar
    pygame.draw.rect(c, game.CREAM, (0, 0, game.W, 66))
    pygame.draw.line(c, game.PINK, (0, 66), (game.W, 66), 3)
    game.text(f"Day {r.day}", 30, game.DPINK, (20, 14), bold=True)

    # row 1: customers pill, coins pill, combo, open/closed
    served_n = min(game.stats["served"] + game.stats["lost"], game.total)
    game.rrect((165, 8, 150, 26), game.WHITE, 12, (225, 210, 195))
    game.text(f"Customers {served_n}/{game.total}", 16, game.BROWN, (240, 21), center=True, bold=True)

    game.rrect((335, 8, 150, 26), game.WHITE, 12, (230, 190, 80))
    pygame.draw.circle(c, game.BUTTER, (353, 21), 9)
    pygame.draw.circle(c, (230, 190, 80), (353, 21), 9, 2)
    game.text(f"{r.coins} coins", 17, game.BROWN, (372, 12), bold=True)

    if game.stats["streak"] >= 2:
        game.rrect((505, 8, 120, 26), game.DPINK, 12, game.WHITE)
        game.text(f"Combo x{game.stats['streak']}", 16, game.WHITE, (565, 21), center=True, bold=True)

    is_open = game.closing <= 0
    op_col = game.SAGE if is_open else game.RED
    game.rrect((game.W - 100, 8, 84, 26), op_col, 12, game.WHITE)
    game.text("OPEN" if is_open else "CLOSED", 16, game.WHITE, (game.W - 58, 21), center=True, bold=True)

    # row 2: goal (left), event tag + rep (right)
    g = game.goal
    gv = _goal_value(game)
    done = _goal_done(game)
    if g["kind"] == "nolost":
        gt = f"Goal: {g['text']} ({gv} lost)"
    else:
        gt = f"Goal: {g['text']} ({min(gv, g['target'])}/{g['target']})"
    gdone = done and g["kind"] != "nolost"
    game.text(gt + (" - done!" if gdone else ""), 14,
              game.SAGE if gdone else game.BROWN, (165, 42), bold=gdone)

    tag = EVENTS[game.event][0] if game.event else ("Endless Mode" if r.day > 12 else "")
    if tag:
        game.rrect((game.W - 290, 40, 170, 22), (255, 225, 230), 10, game.DPINK)
        game.text(tag, 13, game.DPINK, (game.W - 205, 51), center=True, bold=True)
    game.rrect((game.W - 100, 40, 84, 22), game.WHITE, 10, (225, 210, 195))
    game.text(f"Rep Lv {r.rep_level()}", 13, game.BROWN, (game.W - 58, 51), center=True, bold=True)

    if game.banner[1] > 0:
        sub = game.banner_sub
        rect = pygame.Rect(0, 0, 520, 130 if sub else 90)
        rect.center = (game.W / 2, 300)
        game.rrect(rect, game.WHITE, 24, game.DPINK)
        if sub:
            game.text(game.banner[0], 40, game.DPINK, (rect.centerx, rect.y + 42), center=True, bold=True)
            if game.event:
                game.text(EVENTS[game.event][0], 22, game.BROWN, (rect.centerx, rect.y + 80), center=True, bold=True)
            game.text(sub, 17, game.BROWN, (rect.centerx, rect.y + 106), center=True)
        else:
            game.text(game.banner[0], 40, game.DPINK, rect.center, center=True, bold=True)

    _draw_unlock_pop(game)

    if dt > 0:
        _bottom_bar(game)


def _draw_ing_icon(game, name, cx, cy):
    """Simple cartoon icon for each ingredient, drawn with pygame shapes."""
    c = game.canvas
    line = (150, 120, 100)
    n = name.lower()
    # white plate behind the icon so it pops on any button color
    pygame.draw.circle(c, game.WHITE, (cx, cy), 20)
    pygame.draw.circle(c, (235, 225, 215), (cx, cy), 20, 2)

    if n == "flour":
        pygame.draw.rect(c, (245, 238, 222), (cx - 12, cy - 6, 24, 22), border_radius=6)
        pygame.draw.rect(c, line, (cx - 12, cy - 6, 24, 22), 2, border_radius=6)
        top = [(cx - 8, cy - 6), (cx + 8, cy - 6), (cx + 5, cy - 13), (cx - 5, cy - 13)]
        pygame.draw.polygon(c, (245, 238, 222), top)
        pygame.draw.polygon(c, line, top, 2)
        pygame.draw.line(c, game.PINK, (cx - 8, cy - 6), (cx + 8, cy - 6), 3)
        pygame.draw.rect(c, game.PINK, (cx - 6, cy + 3, 12, 7), border_radius=3)
    elif n == "egg":
        pygame.draw.ellipse(c, (255, 252, 244), (cx - 16, cy - 10, 32, 24))
        pygame.draw.ellipse(c, line, (cx - 16, cy - 10, 32, 24), 2)
        pygame.draw.circle(c, (250, 196, 60), (cx - 1, cy + 2), 7)
        pygame.draw.circle(c, (255, 225, 130), (cx - 3, cy), 2)
    elif n == "milk":
        body = (cx - 9, cy - 5, 18, 21)
        pygame.draw.rect(c, game.WHITE, body)
        pygame.draw.rect(c, (150, 190, 235), (cx - 9, cy + 3, 18, 8))
        roof = [(cx - 9, cy - 5), (cx + 9, cy - 5), (cx + 6, cy - 13), (cx - 6, cy - 13)]
        pygame.draw.polygon(c, game.WHITE, roof)
        pygame.draw.polygon(c, line, roof, 2)
        pygame.draw.rect(c, line, body, 2)
    elif n == "bread":
        pygame.draw.circle(c, (222, 170, 100), (cx - 8, cy - 4), 8)
        pygame.draw.circle(c, (222, 170, 100), (cx + 8, cy - 4), 8)
        pygame.draw.rect(c, (222, 170, 100), (cx - 15, cy - 4, 30, 18), border_radius=6)
        pygame.draw.rect(c, (240, 205, 140), (cx - 10, cy + 1, 20, 9), border_radius=4)
        pygame.draw.rect(c, (160, 110, 60), (cx - 15, cy - 4, 30, 18), 2, border_radius=6)
    elif n == "cream":
        for ex, ey, ew, eh in ((-13, 4, 26, 10), (-10, -3, 20, 9), (-6, -10, 12, 8)):
            pygame.draw.ellipse(c, (255, 245, 248), (cx + ex, cy + ey, ew, eh))
            pygame.draw.ellipse(c, (225, 190, 200), (cx + ex, cy + ey, ew, eh), 2)
        pygame.draw.circle(c, (214, 70, 90), (cx + 1, cy - 12), 3)
    elif n == "strawberry":
        pygame.draw.circle(c, (225, 70, 90), (cx, cy - 1), 12)
        pygame.draw.polygon(c, (225, 70, 90), [(cx - 12, cy), (cx + 12, cy), (cx, cy + 17)])
        for sx, sy in ((-5, -3), (4, -4), (0, 3), (-4, 6), (5, 3)):
            pygame.draw.circle(c, (255, 220, 120), (cx + sx, cy + sy), 1)
        pygame.draw.polygon(c, (110, 170, 100), [(cx - 9, cy - 9), (cx, cy - 15), (cx + 9, cy - 9), (cx, cy - 6)])
    elif n == "lemon":
        pygame.draw.polygon(c, (252, 232, 80), [(cx - 15, cy + 1), (cx - 19, cy - 1), (cx - 14, cy - 4)])
        pygame.draw.polygon(c, (252, 232, 80), [(cx + 15, cy + 1), (cx + 19, cy - 1), (cx + 14, cy - 4)])
        pygame.draw.ellipse(c, (252, 232, 80), (cx - 15, cy - 9, 30, 20))
        pygame.draw.ellipse(c, (200, 170, 40), (cx - 15, cy - 9, 30, 20), 2)
        pygame.draw.circle(c, (255, 250, 200), (cx - 5, cy - 3), 3)
    elif n == "water":
        pygame.draw.circle(c, (110, 180, 235), (cx, cy + 5), 11)
        pygame.draw.polygon(c, (110, 180, 235), [(cx - 10, cy + 2), (cx + 10, cy + 2), (cx, cy - 14)])
        pygame.draw.circle(c, (200, 230, 250), (cx - 4, cy + 4), 3)
    elif n == "butter":
        pygame.draw.polygon(c, (200, 160, 70), [(cx - 14, cy - 2), (cx - 6, cy - 10), (cx + 14, cy - 10), (cx + 14, cy + 8), (cx - 14, cy + 8)])
        pygame.draw.rect(c, (252, 230, 140), (cx - 14, cy - 2, 24, 14), border_radius=2)
        pygame.draw.polygon(c, (255, 242, 180), [(cx - 14, cy - 2), (cx - 6, cy - 10), (cx + 14, cy - 10), (cx + 6, cy - 2)])
        pygame.draw.polygon(c, (255, 242, 180), [(cx + 10, cy - 2), (cx + 14, cy - 10), (cx + 14, cy + 8), (cx + 10, cy + 12)])
        pygame.draw.rect(c, (200, 160, 70), (cx - 14, cy - 2, 24, 14), 2, border_radius=2)
        pygame.draw.line(c, (255, 252, 220), (cx - 10, cy + 3), (cx - 3, cy + 3), 2)
    elif n == "noodles":
        pygame.draw.ellipse(c, (245, 220, 160), (cx - 14, cy - 8, 28, 20))
        for off in (-8, -3, 2, 7):
            pygame.draw.arc(c, (210, 175, 100), (cx + off - 8, cy - 8, 16, 18), 3.5, 6.0, 2)
        pygame.draw.ellipse(c, (200, 160, 90), (cx - 14, cy - 8, 28, 20), 2)
        pygame.draw.rect(c, (240, 130, 130), (cx - 14, cy + 6, 28, 8), border_radius=4)
        pygame.draw.rect(c, (200, 90, 100), (cx - 14, cy + 6, 28, 8), 2, border_radius=4)
    elif n == "tomato":
        pygame.draw.circle(c, (235, 80, 70), (cx, cy + 2), 13)
        pygame.draw.circle(c, (180, 50, 50), (cx, cy + 2), 13, 2)
        pygame.draw.circle(c, (255, 170, 160), (cx - 5, cy - 2), 3)
        pygame.draw.polygon(c, (100, 170, 90), [(cx - 9, cy - 7), (cx - 2, cy - 10), (cx, cy - 15), (cx + 2, cy - 10), (cx + 9, cy - 7), (cx + 3, cy - 5), (cx, cy - 8), (cx - 3, cy - 5)])
    elif n == "sugar":
        for dx, dy in ((-9, 5), (5, 5), (-2, -7)):
            cube = (cx + dx - 7, cy + dy - 7, 14, 14)
            pygame.draw.rect(c, game.WHITE, cube, border_radius=3)
            pygame.draw.rect(c, (200, 195, 210), cube, 2, border_radius=3)
            pygame.draw.circle(c, (225, 220, 235), (cx + dx - 2, cy + dy - 2), 2)
    else:
        pygame.draw.circle(c, ING_COL.get(name, (220, 220, 220)), (cx, cy), 13)
        pygame.draw.circle(c, line, (cx, cy), 13, 2)


def _draw_bowl(game, ck, cx, cy, steam=False):
    """Little mixing bowl that fills up as ingredients are picked."""
    c = game.canvas
    pop = ck.get("pop", 0.0)
    if pop > 0:
        cx += int(math.sin(pop * 40) * 3)
    pygame.draw.ellipse(c, (220, 200, 180), (cx - 46, cy + 24, 92, 14))
    pygame.draw.ellipse(c, (255, 252, 246), (cx - 40, cy - 10, 80, 44))
    pygame.draw.ellipse(c, (235, 222, 210), (cx - 34, cy - 12, 68, 20))
    for i, ing in enumerate(ck["used"]):
        px = cx - 20 + (i * 14) % 41
        py = cy - 6 - (i // 3) * 5
        pygame.draw.circle(c, ING_COL.get(ing, (220, 220, 220)), (px, py), 8)
        pygame.draw.circle(c, (255, 255, 255), (px - 2, py - 3), 2)
    pygame.draw.ellipse(c, (225, 205, 190), (cx - 40, cy - 10, 80, 44), 2)
    if steam:
        now = pygame.time.get_ticks() / 1000
        for k in range(3):
            ph = (now * 0.8 + k * 0.33) % 1
            sx = cx - 14 + k * 14 + math.sin(ph * 6 + k) * 4
            sy = cy - 18 - ph * 34
            pygame.draw.circle(c, (235, 225, 215), (int(sx), int(sy)), int(3 + ph * 3))


def draw_cook(game, dt):
    draw_play(game, 0.0)
    ck = game.ck
    r = game.restaurant
    rec = RECIPES[ck["c"]["order"]]
    kind = ck["kind"]
    if game.keyhit(pygame.K_ESCAPE):
        _cancel_cook(game)
        return

    ck["age"] = ck.get("age", 0.0) + dt
    if ck.get("pop", 0.0) > 0:
        ck["pop"] -= dt

    # fade-in overlay
    ov = pygame.Surface((game.W, game.H), pygame.SRCALPHA)
    ov.fill((60, 40, 40, int(120 * min(1.0, ck["age"] / 0.2))))
    game.canvas.blit(ov, (0, 0))

    CARD = (50, 22, 860, 540)
    # slide-in: empty card drops down first, then the contents appear
    if ck["age"] < 0.22:
        k = ck["age"] / 0.22
        off = -int((1 - (1 - (1 - k) ** 3)) * 70)
        game.card((CARD[0], CARD[1] + off, CARD[2], CARD[3]), f"Cooking: {ck['c']['order']}")
        return

    game.card(CARD, f"Cooking: {ck['c']['order']}")
    game.text(rec["steps"], 18, game.BROWN, (game.W / 2, 96), center=True)

    for i, ing in enumerate(rec["ing"]):
        rr = pygame.Rect(game.W // 2 - 225 + i * 150, 116, 140, 38)
        done = i < ck["step"]
        game.rrect(rr, game.SAGE if done else game.WHITE, 12, game.PINK)
        if done:
            pygame.draw.circle(game.canvas, ING_COL.get(ing, (220, 220, 220)), (rr.x + 16, rr.centery), 7)
            pygame.draw.circle(game.canvas, game.WHITE, (rr.x + 16, rr.centery), 7, 2)
        game.text(("v " if done else f"{i + 1}. ") + ing, 18, game.BROWN, (rr.centerx + (8 if done else 0), rr.centery), center=True, bold=True)

    # big preview of the dish being made (left side)
    kitchen.draw_vessel(
        game, STATION[ck["c"]["order"]], VCX, VCY, ck["used"], ING_COL,
        lambda ing: _big_icon(game, ing), pop=ck.get("pop", 0.0), steam=(ck["phase"] != "ing"),
    )

    if ck["phase"] == "ing":
        game.text("Pick the ingredients in order!", 22, game.DPINK, (PCX, 176), center=True, bold=True)
        unlocked = get_unlocked_recipes(r.owned)
        ings = [i for i in ING_ORDER if any(i in RECIPES[n]["ing"] for n in unlocked)]
        for i, ing in enumerate(ings):
            rr = pygame.Rect(PX + (i % 3) * 130, 202 + (i // 3) * 68, 120, 62)
            stock = r.stock.get(ing, 0)
            hov = stock > 0 and rr.collidepoint(game.mouse)
            dy = (3 if pygame.mouse.get_pressed()[0] else -2) if hov else 0
            pressed = game.button(rr, "", enabled=stock > 0, col=ING_COL[ing])
            _draw_ing_icon(game, ing, rr.centerx, rr.y + 22 + dy)
            game.text(ing, 14, game.BROWN, (rr.centerx, rr.bottom - 13 + dy), center=True, bold=True)
            game.text(f"x{stock}", 12, game.RED if stock <= 2 else game.BROWN, (rr.right - 6, rr.y + 3 + dy), right=True)
            if pressed:
                if ing == rec["ing"][ck["step"]]:
                    ck["step"] += 1
                    r.stock[ing] -= 1
                    ck["used"].append(ing)
                    ck["pop"] = 0.25
                    game.play("cook")
                    if ck["step"] >= len(rec["ing"]):
                        ck["phase"] = "time"
                else:
                    ck["mist"] += 1
                    game.toast("Oops, wrong ingredient!", 1.2)
                    game.play("bad")
        if ck["mist"]:
            game.text(f"Mistakes: {ck['mist']}", 18, game.RED, (VCX + 90, 520))
    else:
        _draw_minigame(game, ck, rec, kind, dt)

    if game.button((VCX - 65, 510, 130, 40), "Cancel", col=game.BUTTER, size=16):
        _cancel_cook(game)


# cooking screen layout: big preview on the left, controls on the right
VCX, VCY = 270, 340          # centre of the big preview
PX, PW = 495, 380            # right panel left edge / width
PCX = PX + PW // 2

_ICON_CACHE = {}


def _big_icon(game, ing, scale=1.75):
    """Ingredient icon scaled up for the big preview (cached)."""
    if ing not in _ICON_CACHE:
        tmp = pygame.Surface((48, 48), pygame.SRCALPHA)
        old = game.canvas
        game.canvas = tmp
        try:
            _draw_ing_icon(game, ing, 24, 26)
        finally:
            game.canvas = old
        _ICON_CACHE[ing] = pygame.transform.smoothscale(tmp, (int(48 * scale), int(48 * scale)))
    return _ICON_CACHE[ing]


def _draw_minigame(game, ck, rec, kind, dt):
    r = game.restaurant
    c = game.canvas
    hf = game.f(19, True)
    for li, line in enumerate(_wrap(hf, GAME_HELP[kind], PW)):
        game.text(line, 19, game.DPINK, (PCX, 190 + li * 26), center=True, bold=True)
    bar = pygame.Rect(PX, 300, PW, 40)
    game.rrect(bar, (225, 210, 195), 16)
    for i in range(1, 10):
        tx = bar.x + bar.w * i / 10
        pygame.draw.line(c, (205, 190, 175), (tx, bar.bottom - 9), (tx, bar.bottom - 3), 2)
    keys = pygame.key.get_pressed()

    if kind in ("bar", "hold"):
        z0, zw = ck["zone"]
        zr = pygame.Rect(int(bar.x + z0 * bar.w), bar.y, int(zw * bar.w), bar.h)
        pygame.draw.rect(c, game.SAGE, zr, border_radius=10)
        pygame.draw.rect(c, (190, 215, 175), zr.inflate(-10, -22), border_radius=6)
        pygame.draw.rect(c, game.WHITE, zr, 2, border_radius=10)
        game.text("sweet spot", 12, game.WHITE, (zr.centerx, zr.bottom + 10), center=True, bold=True)
        if kind == "bar":
            ck["m"] += ck["dir"] * rec.get("spd", 0.85) * dt
            if ck["m"] > 1:
                ck["m"], ck["dir"] = 1, -1
            if ck["m"] < 0:
                ck["m"], ck["dir"] = 0, 1
            if game.button((PCX - 100, 390, 200, 56), "Stop!") or game.keyhit(pygame.K_SPACE):
                _finish_cook(game, z0 <= ck["m"] <= z0 + zw)
                return
        else:
            hb = pygame.Rect(PCX - 100, 390, 200, 56)
            holding = bool(keys[pygame.K_SPACE]) or (
                pygame.mouse.get_pressed()[0] and hb.collidepoint(game.mouse)
            )
            game.rrect(hb, game.DPINK if holding else game.PINK, 16, game.WHITE, shadow=True)
            game.text("Hold to heat!", 22, game.BROWN, hb.center, center=True, bold=True)
            if not ck["armed"]:
                if not holding:
                    ck["armed"] = True
            elif holding:
                ck["started"] = True
                ck["m"] = min(1.0, ck["m"] + 0.55 * dt)
            if ck["started"] and (not holding or ck["m"] >= 1.0):
                _finish_cook(game, z0 <= ck["m"] <= z0 + zw)
                return
        mx = int(bar.x + ck["m"] * bar.w)
        inside = z0 <= ck["m"] <= z0 + zw
        mcol = game.SAGE if inside else game.DPINK
        pygame.draw.rect(c, mcol, (mx - 5, bar.y - 8, 10, bar.h + 16), border_radius=5)
        pygame.draw.rect(c, game.WHITE, (mx - 5, bar.y - 8, 10, bar.h + 16), 2, border_radius=5)
        pygame.draw.polygon(c, mcol, [(mx - 9, bar.y - 20), (mx + 9, bar.y - 20), (mx, bar.y - 8)])
    else:
        limit = 6.0 if kind == "stir" else 5.0
        ck["t"] += dt
        ck["m"] = max(0.0, ck["m"] - (0.22 if kind == "stir" else 0.28) * dt)
        gain = 0.0
        if kind == "mash":
            if game.button((PCX - 100, 390, 200, 56), "Whisk!") or game.keyhit(pygame.K_SPACE):
                gain = 0.075
        else:
            left = game.keyhit(pygame.K_LEFT, pygame.K_a)
            right = game.keyhit(pygame.K_RIGHT, pygame.K_d)
            for side, hit in (("L", left), ("R", right)):
                if hit and ck["last"] != side:
                    gain += 0.1
                    ck["last"] = side
            if game.button((PCX - 100, 390, 200, 56), "Stir!"):
                gain += 0.06
        ck["m"] = min(1.0, ck["m"] + gain)
        if ck["m"] > 0.02:
            pygame.draw.rect(c, game.SAGE, (bar.x, bar.y, max(16, ck["m"] * bar.w), bar.h), border_radius=12)
        fr = max(0.0, 1 - ck["t"] / limit)
        pygame.draw.rect(c, (225, 210, 195), (bar.x, bar.y + 52, bar.w, 8), border_radius=4)
        pygame.draw.rect(c, game.DPINK if fr > 0.3 else game.RED, (bar.x, bar.y + 52, bar.w * fr, 8), border_radius=4)
        if ck["m"] >= 1.0:
            _finish_cook(game, True)
            return
        if ck["t"] >= limit:
            _finish_cook(game, False)
            return

    pygame.draw.rect(c, (200, 180, 165), bar, 3, border_radius=16)

    if r.sim_slots() and len(game.sim) < r.sim_slots():
        if game.button((PCX - 85, 456, 170, 44), "Simmer (auto)", col=game.LAV, size=17):
            _start_simmer(game)
    elif r.sim_slots():
        game.text("Burners full", 14, game.BROWN, (PCX, 470), center=True)


def _draw_unlock_pop(game):
    """Little card that slides down from the top when a new dish is unlocked."""
    pop = getattr(game, "unlock_pop", None)
    if not pop:
        return
    name, t = pop
    age = 4.0 - t
    k = max(0.0, min(age / 0.3, t / 0.3, 1.0))
    ease = 1 - (1 - k) ** 3
    y = 150 - (1 - ease) * 70
    rect = pygame.Rect(0, 0, 400, 68)
    rect.midtop = (game.W / 2, y)
    game.panel(rect, game.WHITE, 20, game.PINK, style="mini")
    game.draw_dish(name, rect.x + 38, rect.centery, 22)
    game.text("New recipe unlocked!", 14, game.DPINK, (rect.x + 74, rect.y + 8), bold=True)
    game.text(name, 24, game.BROWN, (rect.x + 74, rect.y + 24), bold=True)
    game.text("Added to your Recipe Book (R)", 12, game.BROWN, (rect.x + 74, rect.y + 50))


_SIL_CACHE = {}


def _dish_silhouette(name, r):
    """Gray cut-out of the food (no plate) for dishes that are still locked."""
    key = (name, r)
    if key not in _SIL_CACHE:
        s = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
        if not draw_dish_art(s, name, r + 2, r + 2, r):
            pygame.draw.circle(s, (255, 255, 255, 255), (r + 2, r + 2), int(r * 0.65))
        mask = pygame.mask.from_surface(s)
        _SIL_CACHE[key] = mask.to_surface(setcolor=(196, 184, 174, 255), unsetcolor=(0, 0, 0, 0))
    return _SIL_CACHE[key]


def _draw_dish_slot(game, name, x, y, r, unlocked):
    if unlocked:
        game.draw_dish(name, x, y, r)
    else:
        sil = _dish_silhouette(name, r)
        game.canvas.blit(sil, (x - r - 2, y - r - 2))
        game.text("?", int(r * 0.8), game.WHITE, (x, y), center=True, bold=True)


def draw_recipes(game, dt):
    """Open recipe book: dish grid on the left page, details on the right page.
    A dish stays a gray '?' until it has been served to a customer once."""
    r = game.restaurant
    if game.recipes_back == "play":
        draw_play(game, 0.0)
    else:
        game.bg()
    ov = pygame.Surface((game.W, game.H), pygame.SRCALPHA)
    ov.fill((60, 40, 40, 120))
    game.canvas.blit(ov, (0, 0))

    names = list(RECIPES)
    total = len(names)
    got = sum(1 for n in names if n in r.dishes)
    per, cols = 12, 4
    pages = max(1, (total + per - 1) // per)

    # keyboard: arrows move the selection
    sel = max(0, min(getattr(game, "recipe_sel", 0), total - 1))
    for e in game.keys:
        if e.key == pygame.K_LEFT:
            sel = max(0, sel - 1)
        elif e.key == pygame.K_RIGHT:
            sel = min(total - 1, sel + 1)
        elif e.key == pygame.K_UP:
            sel = max(0, sel - cols)
        elif e.key == pygame.K_DOWN:
            sel = min(total - 1, sel + cols)
    game.recipe_sel = sel
    pg = max(0, min(game.recipe_page, pages - 1))
    if not (pg * per <= sel < (pg + 1) * per):
        pg = sel // per
    game.recipe_page = pg

    # ---- book cover + two pages
    BOOK = (50, 36, 860, 570)
    game.panel(BOOK, game.PINK, 30, game.WHITE, art=False)
    left = pygame.Rect(72, 66, 404, 516)
    right = pygame.Rect(484, 66, 404, 516)
    game.rrect(left, game.CREAM, 20, (214, 106, 122))
    game.rrect(right, (255, 243, 222), 20, (214, 106, 122))
    for pr in (left, right):  # faint notebook grid
        for gx in range(pr.x + 20, pr.right - 10, 30):
            pygame.draw.line(game.canvas, (244, 230, 210), (gx, pr.y + 18), (gx, pr.bottom - 18), 1)
        for gy in range(pr.y + 20, pr.bottom - 10, 30):
            pygame.draw.line(game.canvas, (244, 230, 210), (pr.x + 18, gy), (pr.right - 18, gy), 1)

    # counter tab, like "12/56"
    tab = pygame.Rect(0, 0, 150, 40)
    tab.center = (left.centerx, 50)
    game.rrect(tab, game.BUTTER, 12, (230, 190, 80))
    game.text(f"{got}/{total}", 26, game.BROWN, tab.center, center=True, bold=True)
    game.text("Recipe Book", 15, game.WHITE, (right.centerx, 49), center=True, bold=True)

    # ---- left page: dish grid
    page_names = names[pg * per:(pg + 1) * per]
    for slot in range(per):
        cx = left.x + 64 + (slot % cols) * 92
        cy = left.y + 70 + (slot // cols) * 108
        if slot >= len(page_names):
            pygame.draw.circle(game.canvas, (236, 224, 206), (cx, cy), 30, 2)
            continue
        n = page_names[slot]
        idx = pg * per + slot
        hit = pygame.Rect(cx - 42, cy - 42, 84, 84)
        if idx == sel:
            pygame.draw.circle(game.canvas, (214, 106, 122), (cx, cy), 42, 4)
        elif hit.collidepoint(game.mouse):
            pygame.draw.circle(game.canvas, (240, 170, 178), (cx, cy), 41, 3)
        _draw_dish_slot(game, n, cx, cy, 32, n in r.dishes)
        if game.click and hit.collidepoint(game.click):
            game.recipe_sel = idx
            game.click = None
            game.play("click")

    # page arrows (only useful once there are more than 12 dishes)
    py = left.bottom - 34
    if game.button((left.x + 90, py - 18, 56, 36), "<", enabled=pg > 0, size=20, col=game.LAV):
        game.recipe_page -= 1
        game.recipe_sel = game.recipe_page * per
    game.text(f"{pg + 1}/{pages}", 18, game.BROWN, (left.centerx, py), center=True, bold=True)
    if game.button((left.right - 146, py - 18, 56, 36), ">", enabled=pg < pages - 1, size=20, col=game.LAV):
        game.recipe_page += 1
        game.recipe_sel = game.recipe_page * per

    # ---- right page: details of the selected dish
    n = names[game.recipe_sel]
    rec = RECIPES[n]
    unlocked = n in r.dishes
    cx = right.centerx
    pygame.draw.ellipse(game.canvas, (244, 200, 196), (cx - 120, 100, 240, 130))  # soft blob behind plate
    _draw_dish_slot(game, n, cx, 160, 66, unlocked)
    if unlocked:
        game.text(n, 32, (92, 78, 140), (cx, 262), center=True, bold=True)
        # ingredients
        ing = rec["ing"]
        gap = 86
        x0 = cx - gap * (len(ing) - 1) / 2
        for i, ig in enumerate(ing):
            ix = int(x0 + i * gap)
            _draw_ing_icon(game, ig, ix, 322)
            game.text(ig, 14, game.BROWN, (ix, 354), center=True)
        # description
        font = game.f(17)
        for i, ln in enumerate(_wrap(font, DESC.get(n, ""), right.w - 70)[:3]):
            game.text(ln, 17, game.BROWN, (cx, 394 + i * 24), center=True)
        # steps + price
        game.text("Steps", 14, game.DPINK, (cx, 474), center=True, bold=True)
        for i, ln in enumerate(_wrap(game.f(14), rec["steps"], right.w - 60)[:2]):
            game.text(ln, 14, game.BROWN, (cx, 494 + i * 18), center=True)
        mini = {"bar": "timing", "hold": "hold & release", "stir": "stir", "mash": "whisk"}[rec["game"]]
        game.text(f"{rec['price']} coins  -  {mini}", 14, game.DPINK, (cx, 540), center=True, bold=True)
    else:
        game.text("???", 32, (150, 140, 130), (cx, 262), center=True, bold=True)
        for i in range(len(rec["ing"])):
            ix = int(cx - 86 * (len(rec["ing"]) - 1) / 2 + i * 86)
            pygame.draw.circle(game.canvas, (225, 214, 200), (ix, 322), 20)
            game.text("?", 22, game.WHITE, (ix, 322), center=True, bold=True)
        game.text("Serve this dish to a customer", 17, game.BROWN, (cx, 400), center=True)
        game.text("to unlock its recipe!", 17, game.BROWN, (cx, 424), center=True)
        known = n in get_unlocked_recipes(r.owned)
        if not known:
            game.text("You haven't learned it yet - check the shop.", 14, game.DPINK, (cx, 470), center=True, bold=True)

    # bakery art on top of the pages (top-right is left free for the close button)
    game.panel_art(BOOK, 30, skip=("tr",))

    # close
    if game.button((right.right - 6, 30, 40, 40), "X", size=20, col=game.RED) or game.keyhit(pygame.K_ESCAPE, pygame.K_r):
        game.state = game.recipes_back


def draw_pause(game, dt):
    draw_play(game, 0.0)
    ov = pygame.Surface((game.W, game.H), pygame.SRCALPHA)
    ov.fill((60, 40, 40, 140))
    game.canvas.blit(ov, (0, 0))
    game.card((300, 130, 360, 390), "Paused")
    r = game.restaurant

    if game.button((330, 190, 300, 54), "Resume") or game.keyhit(pygame.K_ESCAPE):
        game.state = "play"
    if game.button((330, 255, 300, 54), "Settings", col=game.LAV):
        game.settings_back = "pause"
        game.state = "settings"
    if game.button(
        (330, 320, 300, 54),
        "Sure? Restart Day" if game.confirm else "Restart Day",
        col=game.BUTTER,
    ):
        if game.confirm:
            r.restore()
            start_day(game, story=False)
        else:
            game.confirm = True
    if game.button((330, 385, 300, 54), "Save and Main Menu", col=game.SAGE, size=20):
        r.restore()
        r.save_game()
        game.state = "menu"


def _end_day(game):
    r = game.restaurant
    st = game.stats
    stars = st["stars"]
    avg = sum(stars) / len(stars) if stars else 0
    goal_ok = _goal_done(game)
    reward = game.goal["reward"] if goal_ok else 0
    if goal_ok:
        r.coins += reward
        r.totals["goals"] += 1
    if game.event == "rush" and st["lost"] == 0:
        r.flags["rush_clean"] = True
    pend = r.pending_shop
    day = r.day
    r.day += 1
    r.pending_shop = True
    names = achievements.check(game)
    game.ach_today.extend(names)
    game.summary = dict(
        day=day,
        earned=st["earned"],
        served=st["served"],
        lost=st["lost"],
        perfect=st["perfect"],
        combo=st["best_combo"],
        rating=avg,
        goal_text=game.goal["text"],
        goal_ok=goal_ok,
        reward=reward,
        ach=list(game.ach_today),
        endless_new=(day == 12),
    )
    r.save_game()
    game.state = "summary"


def draw_summary(game, dt):
    game.bg()
    s = game.summary
    r = game.restaurant
    game.card((200, 30, 560, 590), f"Day {s['day']} Summary")
    game.draw_avatar(game.W // 2, 125, r.profile["avatar"], 1.0)
    goal_val = ("Done! +%d" % s["reward"]) if s["goal_ok"] else "Missed"
    rows = [
        ("Coins earned", s["earned"]),
        ("Customers served", s["served"]),
        ("Customers lost", s["lost"]),
        ("Perfect dishes", s["perfect"]),
        ("Best combo", f"x{s['combo']}"),
        ("Daily goal", goal_val),
        ("Total coins", r.coins),
        (f"Reputation (Lv {r.rep_level()})", r.rep),
    ]
    for i, (a, b) in enumerate(rows):
        yy = 190 + i * 36
        game.text(a, 21, game.BROWN, (250, yy))
        col = game.DPINK
        if a == "Daily goal":
            col = game.SAGE if s["goal_ok"] else game.RED
        game.text(b, 21, col, (710, yy), right=True, bold=True)
    game.text(s["goal_text"], 13, game.BROWN, (250, 190 + 5 * 36 + 24))
    game.text("Happiness", 21, game.BROWN, (250, 190 + 8 * 36))
    full = int(round(s["rating"]))
    for i in range(5):
        col = game.BUTTER if i < full else (225, 210, 195)
        pygame.draw.circle(game.canvas, col, (560 + i * 28, 190 + 8 * 36 + 13), 11)
        pygame.draw.circle(game.canvas, (230, 190, 80), (560 + i * 28, 190 + 8 * 36 + 13), 11, 2)
    note_y = 190 + 8 * 36 + 40
    if s["ach"]:
        game.text("New achievement: " + ", ".join(s["ach"][:3]), 16, game.DPINK, (game.W / 2, note_y), center=True, bold=True)
        note_y += 24
    if s["endless_new"]:
        game.text("Day 12 complete! Endless Mode unlocked!", 16, game.SAGE, (game.W / 2, note_y), center=True, bold=True)
    if game.button((340, 552, 280, 54), "To the Shop!"):
        game.state = "shop"
    if game.button((20, 580, 170, 44), "Achievements", col=game.LAV, size=16):
        game.ach_back = "summary"
        game.state = "achievements"


def draw_pantry_midday(game, dt):
    """Quick restock from the bottom-bar Shop button. The cafe is paused while open."""
    draw_play(game, 0.0)
    ov = pygame.Surface((game.W, game.H), pygame.SRCALPHA)
    ov.fill((60, 40, 40, 120))
    game.canvas.blit(ov, (0, 0))
    r = game.restaurant
    game.card((70, 25, 820, 600), "Pantry")
    game.text(f"Coins: {r.coins}", 24, game.BROWN, (110, 72), bold=True)
    game.text("The cafe is paused while you shop.", 16, game.BROWN, (850, 78), right=True)
    _draw_pantry(game)
    if game.button((330, 548, 300, 54), "Back to the cafe") or game.keyhit(pygame.K_ESCAPE, pygame.K_b):
        game.state = "play"
