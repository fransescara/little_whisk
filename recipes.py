RECIPES = {
    "Pancakes": dict(
        ing=["Flour", "Egg", "Milk"],
        price=12,
        col=(235, 190, 110),
        steps="Mix batter > Pour > Flip > Plate",
        game="bar", spd=0.85, zw=0.24, cook=7, dessert=False,
    ),
    "Strawberry Toast": dict(
        ing=["Bread", "Cream", "Strawberry"],
        price=10,
        col=(240, 120, 130),
        steps="Toast bread > Add cream > Add strawberries",
        game="hold", cook=5, dessert=True,
    ),
    "Lemonade": dict(
        ing=["Lemon", "Water", "Sugar"],
        price=8,
        col=(250, 230, 100),
        steps="Add lemon > Add water > Stir > Serve",
        game="stir", cook=4, dessert=False,
    ),
    "Waffles": dict(
        ing=["Flour", "Egg", "Butter"],
        price=16,
        col=(225, 170, 90),
        steps="Mix > Press in iron > Plate",
        game="mash", cook=8, dessert=True,
    ),
    "Cupcake": dict(
        ing=["Flour", "Sugar", "Cream"],
        price=20,
        col=(210, 160, 220),
        steps="Mix > Bake > Frost",
        game="bar", spd=1.25, zw=0.16, cook=10, dessert=True,
    ),
    "Hot Chocolate": dict(
        ing=["Milk", "Sugar", "Cream"],
        price=14,
        col=(150, 100, 80),
        steps="Warm milk > Melt chocolate > Top with cream",
        game="hold", cook=6, dessert=False,
    ),
    "Fruit Parfait": dict(
        ing=["Cream", "Strawberry", "Sugar"],
        price=18,
        col=(250, 170, 190),
        steps="Layer cream > Add fruit > Sprinkle sugar",
        game="bar", spd=1.0, zw=0.2, cook=5, dessert=True,
    ),
    "Pasta": dict(
        ing=["Noodles", "Tomato", "Butter"],
        price=24,
        col=(240, 150, 100),
        steps="Boil noodles > Simmer sauce > Toss",
        game="stir", cook=10, dessert=False,
    ),
}

GAME_HELP = {
    "bar": "Cook it! Stop the marker in the green zone (SPACE)",
    "hold": "Toast it! HOLD space to heat, RELEASE in the green zone",
    "stir": "Stir it! Alternate LEFT / RIGHT (or A / D) to fill the bar",
    "mash": "Whisk it! Mash SPACE to fill the bar before time runs out",
}

START_RECIPES = ["Pancakes", "Strawberry Toast", "Lemonade"]
OPTIONAL_RECIPES = ["Waffles", "Cupcake", "Hot Chocolate", "Fruit Parfait", "Pasta"]
ING_ORDER = [
    "Flour", "Egg", "Milk", "Bread", "Cream",
    "Strawberry", "Lemon", "Water", "Sugar", "Butter",
    "Noodles", "Tomato",
]
ING_COL = {
    "Flour": (245, 235, 215),
    "Egg": (250, 225, 160),
    "Milk": (235, 240, 250),
    "Bread": (225, 185, 130),
    "Cream": (255, 245, 245),
    "Strawberry": (240, 110, 120),
    "Lemon": (250, 235, 110),
    "Water": (170, 215, 240),
    "Sugar": (250, 250, 250),
    "Butter": (252, 230, 140),
    "Noodles": (245, 220, 160),
    "Tomato": (235, 100, 90),
}


def get_unlocked_recipes(owned):
    return START_RECIPES + [r for r in OPTIONAL_RECIPES if r in owned]
