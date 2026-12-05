import random
from recipes import RECIPES

CUST_TYPES = [
    ("cat", (235, 170, 100)),
    ("bear", (175, 125, 95)),
    ("bunny", (245, 240, 240)),
]
KIND_COL = dict(CUST_TYPES)

# Every animal has its own personality.
TRAITS = {
    "cat": dict(label="Sweet tooth", tip=1, pat=1.0, speed=1.0, think=0.0),
    "bear": dict(label="Big tipper", tip=3, pat=1.25, speed=0.7, think=3.0),
    "bunny": dict(label="In a hurry", tip=2, pat=0.7, speed=1.3, think=0.0),
}

# Regulars remember your cafe. Serve them well 3 times to become friends!
REGULARS = [
    ("Miso", "cat"),
    ("Boba", "bear"),
    ("Mochi", "bunny"),
    ("Pudding", "cat"),
    ("Bean", "bear"),
    ("Clover", "bunny"),
]
FAVORITES = {
    "Miso": "Cupcake",
    "Boba": "Pancakes",
    "Mochi": "Lemonade",
    "Pudding": "Fruit Parfait",
    "Bean": "Hot Chocolate",
    "Clover": "Strawberry Toast",
}


def create_customer(cid, table_idx, door_pos, maxpat, day, spawned,
                    unlocked_recipes, shirts, regular=None, regs=None, role=None):
    kind, col = random.choice(CUST_TYPES)
    name, fav, happy = None, None, 0
    if regular:
        name, kind = regular
        col = KIND_COL[kind]
        fav = FAVORITES[name]
        happy = (regs or {}).get(name, {}).get("happy", 0)
    trait = TRAITS[kind]
    desserts = [r for r in unlocked_recipes if RECIPES[r]["dessert"]]

    if day == 1 and spawned == 0:
        order = "Pancakes"
    elif role == "critic":
        order = max(unlocked_recipes, key=lambda r: RECIPES[r]["price"])
    elif role == "birthday":
        order = max(desserts or unlocked_recipes, key=lambda r: RECIPES[r]["price"])
    elif name and happy >= 3 and fav in unlocked_recipes:
        order = fav
    elif kind == "cat":
        order = random.choice(desserts or unlocked_recipes)
    else:
        order = random.choice(unlocked_recipes)

    pat = maxpat * trait["pat"]
    if role == "critic":
        pat *= 1.2
    if role == "birthday":
        pat *= 1.3
    if happy >= 6:
        pat *= 1.2

    return dict(
        id=cid,
        table=table_idx,
        pos=[door_pos[0], door_pos[1]],
        state="walk",
        type=(kind, col),
        order=order,
        pat=pat,
        maxpat=pat,
        shirt=random.choice(shirts),
        timer=0,
        cooked=False,
        ot=0,
        name=name,
        fav=fav,
        friend=happy >= 3,
        role=role,
        tip=trait["tip"],
        speed=trait["speed"],
        think=trait["think"],
        trait=trait["label"],
        w=0.0,
    )
