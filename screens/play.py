import math
import random
import pygame
import achievements
from customers import create_customer, REGULARS
from recipes import RECIPES, ING_ORDER, ING_COL, GAME_HELP, get_unlocked_recipes

EVENTS = {
    "rain": ("Rainy Day", "Fewer customers, but they are extra patient."),
    "rush": ("Rush Hour!", "A big wave of customers is coming!"),
    "critic": ("Food Critic Visit", "Impress the critic for a big bonus!"),
    "birthday": ("Birthday Party", "Serve the birthday guest for 2.5x pay!"),
}


# ---------------------------------------------------------------- helpers
def _seat(game, c):
    x, y = game.TABLES[c["table"]]
    return (x, y - 62)


def _add_float(game, s, x, y, col=None):
    game.floaties.append((s, x, y, 1.6, col or game.BROWN))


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


def start_day(game):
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
    game.banner = (f"Day {r.day} - OPEN!", 2.6 if (ev or endless) else 2.0)
    if ev:
        game.banner_sub = EVENTS[ev][1]
    elif endless:
        game.banner_sub = "Endless Mode: how long can you keep up?"
    else:
        game.banner_sub = ""
    game.closing = 0
    game.state = "play"
    r.pending_shop = False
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
    game.play("bad")


def _take_order(game, c, by_helper=False):
    c["state"] = "ordered"
    c["ot"] = pygame.time.get_ticks()
    game.selected = game.selected or c["id"]
    game.play("bell")
    if by_helper:
        _add_float(game, "Order taken!", c["pos"][0], c["pos"][1] - 60, game.SAGE)
    else:
        game.toast(f"Order: {c['order']}! Take it to the stove.")


# ---------------------------------------------------------------- update
def _update_helper(game, dt):
    h = game.helper
    if not h:
        return
    cands = [c for c in game.customers if c["state"] == "wait" and c["think"] <= 0]
    home = (300.0, 190.0)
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
                game.toast(f"{s['recipe']} is ready at the stove!")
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
    p[1] = max(170, min(535, p[1]))

    if game.banner[1] > 0:
        game.banner = (game.banner[0], game.banner[1] - dt)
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


def _interact(game):
    p = game.player
    r = game.restaurant
    if math.hypot(p[0] - game.STOVE[0], p[1] - game.STOVE[1]) < 115:
        hold_max = r.max_hold()
        ready = [s for s in game.sim if s["t"] <= 0]
        if ready:
            if len(game.held) < hold_max:
                _collect(game, ready[0])
            else:
                game.toast("Hands full! Serve a dish first.")
            return
        pend = [c for c in game.customers if c["state"] == "ordered" and not c["cooked"]]
        if not pend:
            if game.sim:
                game.toast("Still simmering... take another order meanwhile!")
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
    if game.selected == c["id"]:
        game.selected = None
    _announce(game, achievements.check(game))


# ---------------------------------------------------------------- cooking
def _start_cook(game, c):
    r = game.restaurant
    rec = RECIPES[c["order"]]
    for ing in rec["ing"]:
        if r.stock.get(ing, 0) <= 0:
            game.toast(f"Out of {ing}! Restock in the shop next time.", 3)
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
        return "Go to the stove (top left) and press E to cook the order."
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
    h = _hint(game)
    if h:
        game.text(h, 17, game.BROWN, (285, 596))
    else:
        game.text("E: interact   T: toss dish   R: recipes   ESC: pause", 17, game.BROWN, (285, 596))
    mx = game.restaurant.max_hold()
    if mx > 1:
        game.text(f"Carrying {len(game.held)}/{mx}", 16, game.DPINK, (game.W - 20, 596), right=True, bold=True)


def _heart(c, x, y, s, col):
    pygame.draw.circle(c, col, (x - s // 2, y), s // 2 + 1)
    pygame.draw.circle(c, col, (x + s // 2, y), s // 2 + 1)
    pygame.draw.polygon(c, col, [(x - s - 1, y + 1), (x + s + 1, y + 1), (x, y + s + 3)])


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


def _draw_stove_area(game):
    c = game.canvas
    r = game.restaurant
    game.rrect((45, 170, 140, 70), (120, 120, 130), 12, game.WHITE)
    for cx in (80, 150):
        pygame.draw.circle(c, (70, 70, 80), (cx, 205), 20)
        pygame.draw.circle(c, (255, 130, 90), (cx, 205), 8)
    game.text("STOVE (E)", 16, game.WHITE, (115, 255), center=True, bold=True)
    pygame.draw.rect(c, game.WHITE, (45, 280, 60, 60), border_radius=8)
    game.text("fridge", 14, game.BROWN, (75, 310), center=True)
    for i in range(r.sim_slots()):
        sx = 118 + i * 50
        game.rrect((sx, 283, 44, 58), (245, 240, 235), 10, (200, 190, 180))
        if i < len(game.sim):
            s = game.sim[i]
            game.draw_dish(s["recipe"], sx + 22, 305, 14)
            if s["t"] > 0:
                fr = 1 - s["t"] / s["total"]
                pygame.draw.rect(c, (225, 210, 195), (sx + 5, 328, 34, 6), border_radius=3)
                pygame.draw.rect(c, game.SAGE, (sx + 5, 328, 34 * fr, 6), border_radius=3)
            else:
                col = game.RED if s["burn"] < 3 else game.DPINK
                game.text("READY!" if not s["burnt"] else "BURNT", 11, col, (sx + 22, 330), center=True, bold=True)
        else:
            game.text("free", 12, (190, 180, 170), (sx + 22, 312), center=True)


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
        if game.state != "play":
            return
        _update_play(game, dt)

    r = game.restaurant
    c = game.canvas
    c.fill(game.WOOD)
    for x in range(0, game.W, 60):
        pygame.draw.line(c, (220, 186, 140), (x, 70), (x, 570), 2)
    pygame.draw.rect(c, (255, 235, 225), (0, 66, game.W, 76))
    pygame.draw.line(c, game.PINK, (0, 142), (game.W, 142), 4)
    pygame.draw.rect(c, game.TILE, (20, 150, 200, 200), border_radius=14)
    for i in range(0, 200, 40):
        pygame.draw.line(c, (190, 215, 200), (20 + i, 150), (20 + i, 350), 2)
        pygame.draw.line(c, (190, 215, 200), (20, 150 + i), (220, 150 + i), 2)
    _draw_stove_area(game)

    if "rug" in r.owned:
        pygame.draw.ellipse(c, game.LAV, (400, 310, 160, 80))
        pygame.draw.ellipse(c, game.WHITE, (400, 310, 160, 80), 3)
    if "plant" in r.owned:
        pygame.draw.rect(c, (200, 120, 90), (895, 175, 30, 25))
        pygame.draw.circle(c, game.SAGE, (910, 165), 20)
    if "lamp" in r.owned:
        pygame.draw.rect(c, game.BROWN, (265, 175, 6, 40))
        pygame.draw.polygon(c, game.BUTTER, [(255, 175), (281, 175), (270, 150), (266, 150)])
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

    pygame.draw.rect(c, (160, 110, 80), (game.DOOR[0] - 35, 548, 70, 22), border_radius=6)
    for i in range(game.ntables):
        x, y = game.TABLES[i]
        col = game.LAV if i == 5 else game.PINK
        pygame.draw.ellipse(c, col, (x - 50, y - 28, 100, 64))
        pygame.draw.ellipse(c, game.WHITE, (x - 50, y - 28, 100, 64), 3)
        for gx in range(-40, 41, 20):
            pygame.draw.line(c, (255, 200, 205) if i != 5 else (225, 215, 240), (x + gx, y - 20), (x + gx, y + 28), 2)

    for cu in sorted(game.customers, key=lambda q: q["pos"][1]):
        game.draw_customer(cu)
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

    for s, x, y, t, col in game.floaties:
        game.text(s, 22, col, (x, y), center=True, bold=True)

    # Top bar
    pygame.draw.rect(c, game.CREAM, (0, 0, game.W, 66))
    pygame.draw.line(c, game.PINK, (0, 66), (game.W, 66), 3)
    game.text(f"Day {r.day}", 28, game.DPINK, (20, 12), bold=True)
    game.text(
        f"Customers {min(game.stats['served'] + game.stats['lost'], game.total)}/{game.total}",
        20, game.BROWN, (170, 10),
    )
    pygame.draw.circle(c, game.BUTTER, (480, 22), 12)
    pygame.draw.circle(c, (230, 190, 80), (480, 22), 12, 3)
    game.text(f"{r.coins} coins", 22, game.BROWN, (500, 9), bold=True)
    is_open = game.closing <= 0
    game.text(
        "OPEN" if is_open else "CLOSED", 22,
        game.SAGE if is_open else game.RED,
        (game.W - 20, 10), right=True, bold=True,
    )
    if game.stats["streak"] >= 2:
        game.text(f"Combo x{game.stats['streak']}", 20, game.DPINK, (690, 10), bold=True)
    g = game.goal
    gv = _goal_value(game)
    done = _goal_done(game)
    if g["kind"] == "nolost":
        gt = f"Goal: {g['text']} ({gv} lost)"
    else:
        gt = f"Goal: {g['text']} ({min(gv, g['target'])}/{g['target']})"
    game.text(gt + (" - done!" if done and g["kind"] != "nolost" else ""), 14,
              game.SAGE if (done and g["kind"] != "nolost") else game.BROWN, (170, 41), bold=done)
    tag = EVENTS[game.event][0] if game.event else ("Endless Mode" if r.day > 12 else "")
    if tag:
        game.text(tag, 15, game.DPINK, (610, 42), bold=True)
    game.text(f"Rep Lv {r.rep_level()}", 15, game.BROWN, (game.W - 20, 42), right=True, bold=True)

    # Order tickets
    ords = sorted([q for q in game.customers if q["state"] == "ordered"], key=lambda q: q["ot"])
    for i, o in enumerate(ords[:7]):
        rect = pygame.Rect(14 + i * 132, 72, 124, 64)
        sel = o["id"] == game.selected
        game.rrect(rect, game.WHITE, 10, game.DPINK if sel else (225, 210, 195))
        game.text(o["order"], 16, game.BROWN, (rect.x + 8, rect.y + 6), bold=True)
        cooking = any(s["cid"] == o["id"] for s in game.sim)
        label = "ready!" if (o["cooked"] and not cooking) else ("simmering" if cooking else "to cook")
        game.text(
            label, 14,
            game.SAGE if o["cooked"] else game.DPINK,
            (rect.x + 8, rect.y + 28),
        )
        fr = max(0, o["pat"]) / o["maxpat"]
        pygame.draw.rect(c, (225, 210, 195), (rect.x + 8, rect.y + 48, 108, 7), border_radius=4)
        pc = game.SAGE if fr > 0.5 else (game.BUTTER if fr > 0.25 else game.RED)
        pygame.draw.rect(c, pc, (rect.x + 8, rect.y + 48, 108 * fr, 7), border_radius=4)
        if game.click and rect.collidepoint(game.click):
            game.selected = o["id"]
            game.click = None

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

    if dt > 0:
        _bottom_bar(game)


def draw_cook(game, dt):
    draw_play(game, 0.0)
    ck = game.ck
    r = game.restaurant
    rec = RECIPES[ck["c"]["order"]]
    kind = ck["kind"]
    if game.keyhit(pygame.K_ESCAPE):
        _cancel_cook(game)
        return
    ov = pygame.Surface((game.W, game.H), pygame.SRCALPHA)
    ov.fill((60, 40, 40, 120))
    game.canvas.blit(ov, (0, 0))
    game.card((160, 90, 640, 430), f"Cooking: {ck['c']['order']}")
    game.text(rec["steps"], 18, game.BROWN, (game.W / 2, 150), center=True)

    for i, ing in enumerate(rec["ing"]):
        rr = pygame.Rect(260 + i * 150, 178, 140, 38)
        done = i < ck["step"]
        game.rrect(rr, game.SAGE if done else game.WHITE, 12, game.PINK)
        game.text(("v " if done else f"{i + 1}. ") + ing, 18, game.BROWN, rr.center, center=True, bold=True)

    if ck["phase"] == "ing":
        game.text("Pick the ingredients in order!", 22, game.DPINK, (game.W / 2, 245), center=True, bold=True)
        unlocked = get_unlocked_recipes(r.owned)
        ings = [i for i in ING_ORDER if any(i in RECIPES[n]["ing"] for n in unlocked)]
        for i, ing in enumerate(ings):
            rr = pygame.Rect(205 + (i % 5) * 110, 275 + (i // 5) * 58, 100, 48)
            stock = r.stock.get(ing, 0)
            pressed = game.button(rr, ing, enabled=stock > 0, col=ING_COL[ing], size=16)
            game.text(f"x{stock}", 12, game.RED if stock <= 2 else game.BROWN, (rr.right - 6, rr.y + 3), right=True)
            if pressed:
                if ing == rec["ing"][ck["step"]]:
                    ck["step"] += 1
                    r.stock[ing] -= 1
                    ck["used"].append(ing)
                    game.play("cook")
                    if ck["step"] >= len(rec["ing"]):
                        ck["phase"] = "time"
                else:
                    ck["mist"] += 1
                    game.toast("Oops, wrong ingredient!", 1.2)
                    game.play("bad")
        if ck["mist"]:
            game.text(f"Mistakes: {ck['mist']}", 18, game.RED, (560, 478))
    else:
        _draw_minigame(game, ck, rec, kind, dt)

    if game.button((330, 465, 120, 40), "Cancel", col=game.BUTTER, size=16):
        _cancel_cook(game)


def _draw_minigame(game, ck, rec, kind, dt):
    r = game.restaurant
    c = game.canvas
    game.text(GAME_HELP[kind], 20, game.DPINK, (game.W / 2, 258), center=True, bold=True)
    bar = pygame.Rect(220, 310, 520, 40)
    game.rrect(bar, (225, 210, 195), 16)
    keys = pygame.key.get_pressed()

    if kind in ("bar", "hold"):
        z0, zw = ck["zone"]
        pygame.draw.rect(c, game.SAGE, (bar.x + z0 * bar.w, bar.y, zw * bar.w, bar.h), border_radius=10)
        if kind == "bar":
            ck["m"] += ck["dir"] * rec.get("spd", 0.85) * dt
            if ck["m"] > 1:
                ck["m"], ck["dir"] = 1, -1
            if ck["m"] < 0:
                ck["m"], ck["dir"] = 0, 1
            if game.button((380, 390, 200, 56), "Stop!") or game.keyhit(pygame.K_SPACE):
                _finish_cook(game, z0 <= ck["m"] <= z0 + zw)
                return
        else:
            hb = pygame.Rect(380, 390, 200, 56)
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
        mx = bar.x + ck["m"] * bar.w
        pygame.draw.rect(c, game.DPINK, (mx - 5, bar.y - 8, 10, bar.h + 16), border_radius=5)
    else:
        limit = 6.0 if kind == "stir" else 5.0
        ck["t"] += dt
        ck["m"] = max(0.0, ck["m"] - (0.22 if kind == "stir" else 0.28) * dt)
        gain = 0.0
        if kind == "mash":
            if game.button((380, 390, 200, 56), "Whisk!") or game.keyhit(pygame.K_SPACE):
                gain = 0.075
        else:
            left = game.keyhit(pygame.K_LEFT, pygame.K_a)
            right = game.keyhit(pygame.K_RIGHT, pygame.K_d)
            for side, hit in (("L", left), ("R", right)):
                if hit and ck["last"] != side:
                    gain += 0.1
                    ck["last"] = side
            if game.button((380, 390, 200, 56), "Stir!"):
                gain += 0.06
        ck["m"] = min(1.0, ck["m"] + gain)
        pygame.draw.rect(c, game.SAGE, (bar.x, bar.y, ck["m"] * bar.w, bar.h), border_radius=12)
        fr = max(0.0, 1 - ck["t"] / limit)
        pygame.draw.rect(c, (225, 210, 195), (bar.x, bar.y + 52, bar.w, 8), border_radius=4)
        pygame.draw.rect(c, game.DPINK if fr > 0.3 else game.RED, (bar.x, bar.y + 52, bar.w * fr, 8), border_radius=4)
        if ck["m"] >= 1.0:
            _finish_cook(game, True)
            return
        if ck["t"] >= limit:
            _finish_cook(game, False)
            return

    if r.sim_slots() and len(game.sim) < r.sim_slots():
        if game.button((600, 395, 170, 48), "Simmer (auto)", col=game.LAV, size=17):
            _start_simmer(game)
    elif r.sim_slots():
        game.text("Burners full", 14, game.BROWN, (685, 410), center=True)


def draw_recipes(game, dt):
    if game.recipes_back == "play":
        draw_play(game, 0.0)
    else:
        game.bg()
    game.card((150, 60, 660, 520), "Recipe Book")
    names = get_unlocked_recipes(game.restaurant.owned)
    per = 5
    pages = max(1, (len(names) + per - 1) // per)
    game.recipe_page = min(getattr(game, "recipe_page", 0), pages - 1)
    pg = game.recipe_page
    for i, n in enumerate(names[pg * per:(pg + 1) * per]):
        y = 110 + i * 70
        rr = RECIPES[n]
        game.rrect((180, y, 600, 62), game.WHITE, 14, (225, 210, 195))
        game.draw_dish(n, 215, y + 31, 22)
        game.text(f"{n}  ({rr['price']} coins)", 20, game.BROWN, (255, y + 6), bold=True)
        game.text(" + ".join(rr["ing"]), 15, game.DPINK, (255, y + 31))
        game.text(rr["steps"], 13, game.BROWN, (255, y + 46))
        mini = {"bar": "timing", "hold": "hold & release", "stir": "stir", "mash": "whisk"}[rr["game"]]
        game.text(mini, 13, game.DPINK, (765, y + 8), right=True, bold=True)
    if pages > 1:
        if game.button((180, 525, 110, 40), "< Prev", enabled=pg > 0, size=16, col=game.LAV):
            game.recipe_page -= 1
        if game.button((670, 525, 110, 40), "Next >", enabled=pg < pages - 1, size=16, col=game.LAV):
            game.recipe_page += 1
        game.text(f"{pg + 1}/{pages}", 16, game.BROWN, (game.W / 2 + 110, 535), center=True)
    if game.button((380, 525, 200, 40), "Close", size=20) or game.keyhit(pygame.K_ESCAPE, pygame.K_r):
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
            start_day(game)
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
