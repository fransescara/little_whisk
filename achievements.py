from restaurant_data import DECOR
from recipes import RECIPES

# id, name, description, test(restaurant)
ACH = [
    ("first_perfect", "First Perfect", "Serve your first perfect dish",
     lambda r: r.totals["perfect"] >= 1),
    ("on_fire", "On Fire", "Reach a x5 perfect combo",
     lambda r: r.flags.get("best_combo", 0) >= 5),
    ("master_chef", "Master Chef", "Serve 25 perfect dishes",
     lambda r: r.totals["perfect"] >= 25),
    ("busy_bee", "Busy Bee", "Serve 50 customers",
     lambda r: r.totals["served"] >= 50),
    ("legend", "Cafe Legend", "Serve 150 customers",
     lambda r: r.totals["served"] >= 150),
    ("home", "Home Sweet Home", "Own every decoration",
     lambda r: all(d in r.owned for d in DECOR)),
    ("popular", "Neighborhood Fave", "Reach Reputation Lv 3",
     lambda r: r.rep_level() >= 3),
    ("famous", "Famous Cafe", "Reach Reputation Lv 5",
     lambda r: r.rep_level() >= 5),
    ("friend", "New Friend", "Befriend a regular customer",
     lambda r: any(v.get("happy", 0) >= 3 for v in r.regulars.values())),
    ("critic", "Critic's Choice", "Earn 5 stars from the food critic",
     lambda r: r.flags.get("critic5", False)),
    ("rush", "Rush Hour Hero", "Survive a Rush Hour with no lost customers",
     lambda r: r.flags.get("rush_clean", False)),
    ("multi", "Multitasker", "Have 2 dishes simmering at once",
     lambda r: r.flags.get("multi", False)),
    ("staff", "Staff Pick", "Hire a cafe helper",
     lambda r: "helper" in r.owned),
    ("goal5", "Goal Getter", "Complete 5 daily goals",
     lambda r: r.totals["goals"] >= 5),
    ("day10", "Ten Days Open", "Reach Day 10",
     lambda r: r.day >= 10),
    ("endless", "Endless Cafe", "Reach Endless Mode (Day 13)",
     lambda r: r.day >= 13),
]

# one achievement for every dish: unlocked the first time it is served
for _n in RECIPES:
    ACH.append((
        "dish_" + _n.lower().replace(" ", "_"),
        "First " + _n,
        "Serve " + _n + " to a customer",
        lambda r, n=_n: n in r.dishes,
    ))
ACH.append((
    "cookbook", "Cookbook Complete", "Unlock every dish in the Recipe Book",
    lambda r: all(n in r.dishes for n in RECIPES),
))


def check(game):
    """Unlock any newly earned achievements. Returns list of names."""
    r = game.restaurant
    new = []
    for aid, name, _desc, test in ACH:
        if aid not in r.ach and test(r):
            r.ach.append(aid)
            new.append(name)
    return new
