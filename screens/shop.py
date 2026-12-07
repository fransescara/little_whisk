import pygame
import achievements
import decor
from recipes import ING_ORDER, ING_COL
from restaurant_data import SHOP, STOCK_TARGET, STOCK_MAX

TABS = ["Upgrades", "Menu", "Decor", "Pantry"]
TAB_KINDS = {
    "Upgrades": ("tool", "furniture", "staff"),
    "Menu": ("recipe",),
    "Decor": ("decor",),
}


def _msg(game, s):
    game.shop_msg = (s, 3.0)


def draw_shop(game, dt, midday=False):
    """The Upgrade Shop. After a day it ends with 'Start Day N'; opened mid-day (B or
    the Shop button) the cafe is paused behind it and it ends with 'Back to the cafe'."""
    if not midday:
        game.bg()
    r = game.restaurant
    tab = getattr(game, "shop_tab", 0)
    game.card((70, 25, 820, 600), "Upgrade Shop")
    game.text(f"Coins: {r.coins}", 24, game.BROWN, (110, 72), bold=True)
    prog = r.rep_progress()
    rep_txt = f"Reputation Lv {r.rep_level()}"
    rep_txt += f"  ({prog[0]}/{prog[1]})" if prog else "  (MAX)"
    game.text(rep_txt, 20, game.DPINK, (850, 76), right=True, bold=True)
    if midday:
        game.text("The cafe is paused while you shop.", 14, game.BROWN, (game.W / 2, 96), center=True)

    for i, name in enumerate(TABS):
        sel = i == tab
        if game.button((100 + i * 195, 112, 185, 38), name, col=game.SAGE if sel else (235, 225, 215), size=18):
            game.shop_tab = i
            tab = i

    if TABS[tab] == "Pantry":
        _draw_pantry(game)
    else:
        kinds = TAB_KINDS[TABS[tab]]
        items = [it for it in SHOP if it[4] in kinds]
        for i, (iid, name, price, desc, kind, need) in enumerate(items):
            rect = pygame.Rect(100 + (i % 2) * 395, 165 + (i // 2) * 100, 375, 90)
            game.rrect(rect, game.WHITE, 16, (225, 210, 195))
            tx = rect.x + 14
            if kind == "decor":                      # little picture of the item
                game.canvas.blit(decor.preview(iid, 70), (rect.x + 10, rect.y + 10))
                tx = rect.x + 90
            game.text(name, 20, game.BROWN, (tx, rect.y + 8), bold=True)
            game.text(desc, 14, game.BROWN, (tx, rect.y + 34))
            locked = r.rep_level() < need
            by = rect.y + (54 if kind == "decor" else 40)
            if iid in r.owned:
                game.text("Owned", 18, game.SAGE, (tx, rect.y + 60), bold=True)
            elif locked:
                game.text(f"Needs Reputation Lv {need}", 14, game.RED, (tx, rect.y + 62), bold=True)
                game.button((rect.right - 118, by, 104, 32 if kind == "decor" else 40), "Locked", enabled=False, size=16)
            elif game.button(
                (rect.right - 118, by, 104, 32 if kind == "decor" else 40),
                f"Buy {price}",
                enabled=r.coins >= price,
                col=game.SAGE,
                size=16,
            ):
                if r.buy_item(iid, price):
                    if midday and iid == "helper" and not getattr(game, "helper", None):
                        game.helper = dict(pos=[300.0, 190.0], t=0.0)      # she starts working right away
                    names = achievements.check(game)
                    if names:
                        r.save_game()
                        _msg(game, "Achievement unlocked: " + ", ".join(names))

    sm = getattr(game, "shop_msg", None)
    if sm and sm[1] > 0:
        game.text(sm[0], 18, game.DPINK, (game.W / 2, 522), center=True, bold=True)
        game.shop_msg = (sm[0], sm[1] - dt)

    if midday:
        if game.button((330, 548, 300, 54), "Back to the cafe") or game.keyhit(pygame.K_ESCAPE, pygame.K_b):
            game.state = "play"
    elif game.button((330, 548, 300, 54), f"Start Day {r.day}"):
        r.pending_shop = False
        r.save_game()
        game.start_day()


def _draw_pantry(game):
    r = game.restaurant
    for i, ing in enumerate(ING_ORDER):
        x = 100 + (i % 3) * 262
        y = 162 + (i // 3) * 66
        game.rrect((x, y, 250, 58), game.WHITE, 14, (225, 210, 195))
        pygame.draw.circle(game.canvas, ING_COL[ing], (x + 24, y + 29), 13)
        pygame.draw.circle(game.canvas, (225, 210, 195), (x + 24, y + 29), 13, 2)
        game.text(ing, 17, game.BROWN, (x + 46, y + 8), bold=True)
        st = r.stock.get(ing, 0)
        game.text(f"In stock: {st}", 14, game.RED if st <= 2 else game.BROWN, (x + 46, y + 32))
        full = st >= STOCK_MAX
        if game.button((x + 160, y + 10, 82, 38), "+4 (3)", enabled=(not full and r.coins >= 3), col=game.SAGE, size=15):
            r.buy_stock(ing, 4, 3)
    cost = r.topup_cost()
    label = f"Top up all to {STOCK_TARGET} ({cost} coins)" if cost else "Pantry is fully stocked!"
    if game.button((250, 462, 460, 46), label, enabled=cost > 0 and r.coins >= cost, col=game.BUTTER, size=18):
        r.topup_all()
