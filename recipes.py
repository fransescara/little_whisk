import pygame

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

DESC = {
    "Pancakes": "Fluffy golden stacks with a pat of melting butter. The cafe's cozy classic.",
    "Strawberry Toast": "Warm toast topped with sweet cream and fresh strawberries.",
    "Lemonade": "Cool, sparkling and just tangy enough. Perfect for a sunny afternoon.",
    "Waffles": "Crisp on the outside, soft inside, with little squares made for butter.",
    "Cupcake": "A tiny frosted cake with a cherry on top. Tricky to bake, easy to love.",
    "Hot Chocolate": "Warm milk and melted chocolate crowned with a cloud of cream.",
    "Fruit Parfait": "Layers of cream, berries and sugar in a pretty glass.",
    "Pasta": "Tender noodles tossed in a slow-simmered tomato sauce. A hearty favorite.",
}

# which kitchen station cooks each dish
STATION = {
    "Pancakes": "stove",
    "Strawberry Toast": "toaster",
    "Lemonade": "blender",
    "Waffles": "toaster",
    "Cupcake": "stove",
    "Hot Chocolate": "stove",
    "Fruit Parfait": "blender",
    "Pasta": "stove",
}
STATION_NAME = {"stove": "stove", "toaster": "toaster", "blender": "blender"}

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


def draw_dish_art(surf, name, x, y, r):
    """Draw a small cartoon of the dish on top of its plate.

    Returns True if the dish has a drawing, False otherwise
    (so the game can fall back to the plain colored circle).
    Everything scales with r (plate radius, 16 = normal size).
    """
    import dishes
    if dishes.draw_food(surf, name, x, y, r):
        return True
    u = r / 16.0

    def P(dx, dy):
        return (int(x + dx * u), int(y + dy * u))

    def R(dx, dy, w, h):
        return pygame.Rect(int(x + dx * u), int(y + dy * u), max(1, int(w * u)), max(1, int(h * u)))

    def poly(col, pts, outline=None):
        pp = [P(*p) for p in pts]
        pygame.draw.polygon(surf, col, pp)
        if outline:
            pygame.draw.polygon(surf, outline, pp, 1)

    def ell(col, dx, dy, w, h, outline=None):
        pygame.draw.ellipse(surf, col, R(dx, dy, w, h))
        if outline:
            pygame.draw.ellipse(surf, outline, R(dx, dy, w, h), 1)

    def circ(col, dx, dy, rad):
        pygame.draw.circle(surf, col, P(dx, dy), max(1, int(rad * u)))

    rad_r = max(2, int(3 * u))

    if name == "Pancakes":
        for dy in (4, 0, -4):
            ell((235, 190, 110), -11, dy - 4, 22, 8, (190, 140, 70))
        ell((170, 100, 50), -7, -8, 14, 5)
        pygame.draw.rect(surf, (252, 230, 140), R(-3, -10, 6, 4), border_radius=1)
    elif name == "Strawberry Toast":
        pygame.draw.rect(surf, (225, 185, 130), R(-10, -9, 20, 18), border_radius=rad_r)
        pygame.draw.rect(surf, (170, 120, 70), R(-10, -9, 20, 18), 1, border_radius=rad_r)
        pygame.draw.rect(surf, (245, 215, 160), R(-7, -6, 14, 12), border_radius=max(1, int(2 * u)))
        ell((255, 248, 248), -6, -3, 12, 7)
        circ((240, 110, 120), -3, -1, 3)
        circ((240, 110, 120), 3, 1, 3)
        circ((240, 110, 120), 0, -4, 2)
    elif name == "Lemonade":
        pygame.draw.line(surf, (240, 140, 160), P(2, -5), P(6, -14), max(1, int(2 * u)))
        poly((252, 238, 140), [(-8, -9), (8, -9), (6, 10), (-6, 10)], (190, 195, 210))
        poly((255, 250, 200), [(-6, -9), (-3, -9), (-3, 6), (-5, 6)])
        circ((252, 225, 70), 8, -9, 5)
        pygame.draw.circle(surf, (200, 170, 40), P(8, -9), max(1, int(5 * u)), 1)
        pygame.draw.line(surf, (255, 250, 210), P(5, -9), P(11, -9), 1)
        pygame.draw.line(surf, (255, 250, 210), P(8, -12), P(8, -6), 1)
    elif name == "Waffles":
        pygame.draw.rect(surf, (225, 170, 90), R(-10, -10, 20, 20), border_radius=rad_r)
        for t in (-4, 1, 6):
            pygame.draw.line(surf, (185, 125, 60), P(t, -9), P(t, 9), 1)
            pygame.draw.line(surf, (185, 125, 60), P(-9, t), P(9, t), 1)
        pygame.draw.rect(surf, (170, 110, 50), R(-10, -10, 20, 20), 1, border_radius=rad_r)
        pygame.draw.rect(surf, (252, 230, 140), R(-3, -4, 6, 5), border_radius=1)
    elif name == "Cupcake":
        poly((210, 160, 220), [(-8, 0), (8, 0), (6, 10), (-6, 10)], (160, 110, 170))
        for t in (-4, 0, 4):
            pygame.draw.line(surf, (170, 120, 180), P(t, 1), P(t * 0.75, 9), 1)
        ell((250, 200, 215), -9, -4, 18, 9, (220, 150, 175))
        ell((250, 200, 215), -6, -9, 12, 8, (220, 150, 175))
        circ((214, 70, 90), 0, -12, 3)
    elif name == "Hot Chocolate":
        pygame.draw.arc(surf, (190, 170, 160), R(5, -3, 9, 9), -1.57, 1.57, max(1, int(2 * u)))
        pygame.draw.rect(surf, (245, 235, 225), R(-8, -4, 16, 14), border_radius=rad_r)
        pygame.draw.rect(surf, (190, 170, 160), R(-8, -4, 16, 14), 1, border_radius=rad_r)
        ell((110, 70, 50), -8, -6, 16, 5)
        ell((255, 250, 245), -5, -7, 10, 5)
        for sx in (-3, 3):
            pygame.draw.lines(surf, (200, 200, 215), False,
                              [P(sx, -9), P(sx + 2, -11), P(sx, -13), P(sx + 2, -15)], 1)
    elif name == "Fruit Parfait":
        poly((240, 110, 120), [(-8, -8), (8, -8), (7.2, -3), (-7.2, -3)])
        poly((255, 245, 245), [(-7.2, -3), (7.2, -3), (6.3, 3), (-6.3, 3)])
        poly((250, 170, 190), [(-6.3, 3), (6.3, 3), (5.2, 10), (-5.2, 10)])
        pygame.draw.polygon(surf, (190, 195, 215),
                            [P(-8, -8), P(8, -8), P(5, 11), P(-5, 11)], 1)
        circ((235, 80, 100), 0, -10, 4)
        pygame.draw.polygon(surf, (110, 170, 100), [P(-3, -13), P(0, -15), P(3, -13), P(0, -12)])
    elif name == "Pasta":
        ell((245, 220, 160), -11, -7, 22, 15, (210, 175, 100))
        for off in (-6, -1, 4):
            pygame.draw.arc(surf, (210, 175, 100), R(off - 5, -6, 10, 12), 3.5, 6.0, 1)
        ell((235, 100, 90), -6, -8, 12, 7)
        circ((100, 170, 90), 1, -6, 2)
    else:
        return False
    return True
