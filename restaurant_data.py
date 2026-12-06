import copy
import json
import os

from recipes import ING_ORDER

SAVE_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "little_whisk_save.json",
)

DECOR = ("plant", "rug", "lamp", "art", "lights", "statue")
REP_STEPS = [0, 12, 35, 70, 120]  # reputation points needed for Lv 1..5
STOCK_TARGET = 12
STOCK_MAX = 30

# id, name, price, description, kind, reputation level needed
SHOP = [
    ("stove", "Better Stove", 35, "Wider cooking timing zone", "tool", 1),
    ("burner2", "Second Burner", 55, "Auto-simmer up to 2 dishes while you work", "tool", 1),
    ("tray", "Serving Tray", 40, "Carry 2 dishes at once", "tool", 1),
    ("table", "Extra Table", 40, "Room for one more customer", "furniture", 1),
    ("patio", "Patio Table", 90, "A 6th table out by the window", "furniture", 2),
    ("helper", "Cafe Helper", 90, "Takes orders for you automatically", "staff", 2),
    ("Waffles", "Waffle Recipe", 30, "New order: Waffles (whisk game!)", "recipe", 1),
    ("Cupcake", "Cupcake Recipe", 45, "New order: Cupcake (tricky timing)", "recipe", 1),
    ("Hot Chocolate", "Hot Choc Recipe", 40, "New order: Hot Chocolate", "recipe", 2),
    ("Fruit Parfait", "Parfait Recipe", 55, "New order: Fruit Parfait", "recipe", 3),
    ("Pasta", "Pasta Recipe", 75, "New order: Pasta (24 coins!)", "recipe", 4),
    ("plant", "Potted Plant", 15, "Cozy +1: more coins, calmer guests", "decor", 1),
    ("rug", "Pastel Rug", 25, "Cozy +1", "decor", 1),
    ("lamp", "Cozy Lamp", 20, "Cozy +1", "decor", 1),
    ("art", "Wall Art", 30, "Cozy +1", "decor", 1),
    ("lights", "String Lights", 35, "Cozy +1", "decor", 2),
    ("statue", "Lucky Cat Statue", 50, "Cozy +1", "decor", 3),
]


def default_stock():
    return {i: STOCK_TARGET for i in ING_ORDER}


class RestaurantData:
    def __init__(self, save_file=SAVE_PATH):
        self.save_file = save_file
        self.default_settings = dict(
            master=0.8, music=0.5, sfx=0.8, fullscreen=False, res=0
        )
        self.settings = dict(self.default_settings)
        self.data = {}
        self._snap = None
        self.reset_state()
        self.load_from_disk()

    def reset_state(self):
        self.profile = dict(name="", gender="Prefer not to say", avatar=0)
        self.day = 1
        self.coins = 0
        self.owned = []
        self.pending_shop = False
        self.day_start_coins = 0
        self.rep = 0
        self.stock = default_stock()
        self.regulars = {}
        self.totals = dict(served=0, perfect=0, lost=0, goals=0)
        self.ach = []
        self.flags = {}
        self.dishes = []  # dishes served at least once (unlocked in the Recipe Book)

    def load_from_disk(self):
        if os.path.exists(self.save_file):
            try:
                with open(self.save_file, "r", encoding="utf-8") as f:
                    self.data = json.load(f)
                self.settings.update(self.data.get("settings", {}))
            except Exception:
                self.data = {}

    def has_save(self):
        return "name" in self.data

    def save_game(self):
        payload = dict(
            self.profile,
            day=self.day,
            coins=self.coins,
            owned=self.owned,
            pending_shop=self.pending_shop,
            rep=self.rep,
            stock=self.stock,
            regulars=self.regulars,
            totals=self.totals,
            ach=self.ach,
            flags=self.flags,
            dishes=self.dishes,
            settings=self.settings,
        )
        with open(self.save_file, "w", encoding="utf-8") as f:
            json.dump(payload, f)
        self.data = payload

    def save_settings_only(self):
        if self.has_save():
            self.data["settings"] = dict(self.settings)
            with open(self.save_file, "w", encoding="utf-8") as f:
                json.dump(self.data, f)

    def apply_loaded_game(self):
        d = self.data
        self.profile = dict(
            name=d["name"],
            gender=d.get("gender", ""),
            avatar=d.get("avatar", 0),
        )
        self.day = d.get("day", 1)
        self.coins = d.get("coins", 0)
        self.owned = list(d.get("owned", []))
        self.pending_shop = d.get("pending_shop", False)
        self.rep = d.get("rep", 0)
        self.stock = default_stock()
        self.stock.update(d.get("stock", {}))
        self.regulars = dict(d.get("regulars", {}))
        self.totals = dict(served=0, perfect=0, lost=0, goals=0)
        self.totals.update(d.get("totals", {}))
        self.ach = list(d.get("ach", []))
        self.flags = dict(d.get("flags", {}))
        self.dishes = list(d.get("dishes", []))

    def start_new_career(self, name, gender, avatar):
        self.reset_state()
        self.profile = dict(name=name, gender=gender, avatar=avatar)
        self.save_game()

    # ---- day snapshot (so "Restart Day" / "Save and Main Menu" are fair) ----
    def snapshot(self):
        self._snap = copy.deepcopy(dict(
            coins=self.coins, rep=self.rep, stock=self.stock,
            regulars=self.regulars, totals=self.totals,
            ach=self.ach, flags=self.flags, dishes=self.dishes,
        ))

    def restore(self):
        if self._snap:
            s = copy.deepcopy(self._snap)
            self.coins = s["coins"]
            self.rep = s["rep"]
            self.stock = s["stock"]
            self.regulars = s["regulars"]
            self.totals = s["totals"]
            self.ach = s["ach"]
            self.flags = s["flags"]
            self.dishes = s["dishes"]

    # ---- cafe stats ----
    def cozy_bonus(self):
        return sum(1 for item in DECOR if item in self.owned)

    def cozy_coins(self):
        return (self.cozy_bonus() + 1) // 2

    def cozy_patience(self):
        return 1 + 0.05 * self.cozy_bonus()

    def table_count(self):
        return 4 + ("table" in self.owned) + ("patio" in self.owned)

    def max_hold(self):
        return 2 if "tray" in self.owned else 1

    def sim_slots(self):
        return 2 if "burner2" in self.owned else 0

    def rep_level(self):
        lvl = 1
        for i, t in enumerate(REP_STEPS):
            if self.rep >= t:
                lvl = i + 1
        return lvl

    def rep_progress(self):
        lvl = self.rep_level()
        if lvl >= len(REP_STEPS):
            return None
        return self.rep - REP_STEPS[lvl - 1], REP_STEPS[lvl] - REP_STEPS[lvl - 1]

    def add_rep(self, n):
        before = self.rep_level()
        self.rep = max(0, self.rep + n)
        return self.rep_level() > before

    # ---- shop ----
    def can_buy(self, item_id, price):
        return item_id not in self.owned and self.coins >= price

    def buy_item(self, item_id, price):
        if not self.can_buy(item_id, price):
            return False
        self.coins -= price
        self.owned.append(item_id)
        self.save_game()
        return True

    def buy_stock(self, ing, n, cost):
        if self.coins < cost or self.stock.get(ing, 0) >= STOCK_MAX:
            return False
        self.coins -= cost
        self.stock[ing] = min(STOCK_MAX, self.stock.get(ing, 0) + n)
        self.save_game()
        return True

    def topup_cost(self):
        return sum(max(0, STOCK_TARGET - self.stock.get(i, 0)) for i in ING_ORDER)

    def topup_all(self):
        cost = self.topup_cost()
        if cost <= 0 or self.coins < cost:
            return False
        self.coins -= cost
        for i in ING_ORDER:
            self.stock[i] = max(self.stock.get(i, 0), STOCK_TARGET)
        self.save_game()
        return True
