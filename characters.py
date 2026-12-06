"""Cuter drawings for the player avatar and the animal customers."""
import pygame

BROWN = (92, 64, 51)
WHITE = (255, 255, 255)
SKIN = (250, 220, 195)
BLUSH = (255, 170, 170)
NOSE_PINK = (240, 140, 150)


def _shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def _light(c, a):
    return tuple(min(255, int(v + (255 - v) * a)) for v in c)


def _shadow(surf, x, y, w, h):
    """Soft oval shadow under a character."""
    w, h = max(2, int(w)), max(2, int(h))
    sh = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.ellipse(sh, (70, 45, 30, 60), sh.get_rect())
    surf.blit(sh, (int(x - w / 2), int(y - h / 2)))


def _heart(surf, x, y, k, col):
    r = max(1, int(2 * k))
    pygame.draw.circle(surf, col, (int(x - 2 * k), int(y)), r)
    pygame.draw.circle(surf, col, (int(x + 2 * k), int(y)), r)
    pygame.draw.polygon(
        surf, col,
        [(int(x - 4 * k), int(y + 1 * k)), (int(x + 4 * k), int(y + 1 * k)), (int(x), int(y + 5 * k))],
    )


# ------------------------------------------------------------------ player
def draw_avatar_art(surf, x, y, hair, outfit, style, s=1.0):
    """Cafe owner. style 0-3 picks the hairstyle."""

    def d(dx, dy):
        return (int(x + dx * s), int(y + dy * s))

    def rr(dx, dy, w, h):
        return pygame.Rect(int(x + dx * s), int(y + dy * s), max(1, int(w * s)), max(1, int(h * s)))

    def rad(v):
        return max(1, int(v * s))

    shoe = (120, 82, 66)
    hair_dark = _shade(hair, 0.8)
    hair_light = _light(hair, 0.3)

    _shadow(surf, x, y + 42 * s, 46 * s, 12 * s)

    # shoes
    pygame.draw.ellipse(surf, shoe, rr(-14, 36, 13, 8))
    pygame.draw.ellipse(surf, shoe, rr(1, 36, 13, 8))

    # hair behind the head
    if style == 0:  # bun
        pygame.draw.circle(surf, hair, d(0, -34), rad(8))
        pygame.draw.circle(surf, hair_dark, d(0, -34), rad(8), 1)
    elif style == 1:  # pigtails
        for dx in (-20, 20):
            pygame.draw.circle(surf, hair, d(dx, -4), rad(7))
            pygame.draw.circle(surf, hair_dark, d(dx, -4), rad(7), 1)
    elif style == 2:  # bob
        pygame.draw.ellipse(surf, hair, rr(-21, -27, 42, 36))
    else:  # curly puffs
        for dx, dy, r in ((-16, -24, 8), (16, -24, 8), (0, -32, 9)):
            pygame.draw.circle(surf, hair, d(dx, dy), rad(r))
            pygame.draw.circle(surf, hair_dark, d(dx, dy), rad(r), 1)

    # body and arms
    pygame.draw.rect(surf, outfit, rr(-17, 0, 34, 40), border_radius=rad(14))
    pygame.draw.rect(surf, _shade(outfit, 0.82), rr(-17, 0, 34, 40), 1, border_radius=rad(14))
    for dx in (-19, 19):
        pygame.draw.circle(surf, outfit, d(dx, 15), rad(6))
        pygame.draw.circle(surf, SKIN, d(dx * 1.05, 24), rad(4))

    # apron
    pygame.draw.rect(surf, WHITE, rr(-12, 9, 24, 29), border_radius=rad(8))
    pygame.draw.rect(surf, (232, 222, 212), rr(-12, 9, 24, 29), 1, border_radius=rad(8))
    pygame.draw.line(surf, (232, 222, 212), d(-9, 3), d(-7, 11), max(1, int(2 * s)))
    pygame.draw.line(surf, (232, 222, 212), d(9, 3), d(7, 11), max(1, int(2 * s)))
    pygame.draw.rect(surf, (250, 240, 235), rr(-7, 25, 14, 9), border_radius=rad(3))
    pygame.draw.rect(surf, (232, 222, 212), rr(-7, 25, 14, 9), 1, border_radius=rad(3))
    _heart(surf, x, y + 28 * s, s, NOSE_PINK)

    # head
    pygame.draw.circle(surf, hair, d(0, -14), rad(19))
    pygame.draw.circle(surf, SKIN, d(0, -8), rad(16))
    pygame.draw.circle(surf, _shade(SKIN, 0.9), d(0, -8), rad(16), 1)

    # fringe
    pygame.draw.ellipse(surf, hair, rr(-16, -26, 32, 14))
    pygame.draw.arc(surf, hair_light, rr(-11, -25, 22, 9), 0.5, 2.6, max(1, int(2 * s)))

    # face
    for dx in (-6, 6):
        pygame.draw.circle(surf, BROWN, d(dx, -8), rad(2.6))
        pygame.draw.circle(surf, WHITE, d(dx + 0.8, -9), rad(1))
    pygame.draw.arc(surf, BROWN, rr(-4, -6, 8, 6), 3.5, 5.9, 1)
    for dx in (-10, 10):
        pygame.draw.circle(surf, BLUSH, d(dx, -3), rad(3))


# --------------------------------------------------------------- customers
def draw_customer_art(surf, cu, x, y):
    """Animal customer: cat, bear or bunny, plus birthday / critic extras."""
    x, y = int(x), int(y)
    kind, col = cu["type"]
    shirt = cu["shirt"]
    inner = _light(col, 0.45)
    outline = _shade(col, 0.78)
    state = cu.get("state")
    pat = max(0.0, cu.get("pat", 1.0))
    frac = pat / max(0.001, cu.get("maxpat", 1.0))
    worried = state in ("wait", "ordered") and frac < 0.3
    happy = state in ("eating",)

    _shadow(surf, x, y + 42, 44, 12)

    # feet
    for dx in (-13, 1):
        pygame.draw.ellipse(surf, _shade(col, 0.92), (x + dx, y + 36, 12, 8))
        pygame.draw.ellipse(surf, outline, (x + dx, y + 36, 12, 8), 1)

    # ears (behind head)
    for dx in (-1, 1):
        if kind == "cat":
            pygame.draw.polygon(surf, col, [(x + dx * 8, y - 26), (x + dx * 20, y - 41), (x + dx * 20, y - 17)])
            pygame.draw.polygon(surf, outline, [(x + dx * 8, y - 26), (x + dx * 20, y - 41), (x + dx * 20, y - 17)], 1)
            pygame.draw.polygon(surf, (245, 175, 185), [(x + dx * 11, y - 26), (x + dx * 17, y - 35), (x + dx * 17, y - 22)])
        elif kind == "bear":
            pygame.draw.circle(surf, col, (x + dx * 16, y - 24), 8)
            pygame.draw.circle(surf, outline, (x + dx * 16, y - 24), 8, 1)
            pygame.draw.circle(surf, inner, (x + dx * 16, y - 24), 4)
        else:
            pygame.draw.ellipse(surf, col, (x + dx * 10 - 5, y - 54, 10, 32))
            pygame.draw.ellipse(surf, outline, (x + dx * 10 - 5, y - 54, 10, 32), 1)
            pygame.draw.ellipse(surf, (245, 175, 185), (x + dx * 10 - 3, y - 50, 6, 23))

    # body, belly patch and arms
    pygame.draw.rect(surf, shirt, (x - 16, y + 1, 32, 39), border_radius=13)
    pygame.draw.rect(surf, _shade(shirt, 0.82), (x - 16, y + 1, 32, 39), 1, border_radius=13)
    pygame.draw.ellipse(surf, _light(shirt, 0.4), (x - 8, y + 13, 16, 20))
    for dx in (-18, 18):
        pygame.draw.circle(surf, col, (x + dx, y + 16), 6)
        pygame.draw.circle(surf, outline, (x + dx, y + 16), 6, 1)

    # head
    pygame.draw.circle(surf, col, (x, y - 8), 19)
    pygame.draw.circle(surf, outline, (x, y - 8), 19, 1)

    # muzzle / nose / mouth
    if kind == "bear":
        pygame.draw.ellipse(surf, inner, (x - 9, y - 7, 18, 13))
        pygame.draw.ellipse(surf, (75, 48, 42), (x - 3, y - 6, 6, 4))
        pygame.draw.line(surf, (75, 48, 42), (x, y - 3), (x, y), 1)
        mouth_y = y + 1
    elif kind == "cat":
        pygame.draw.polygon(surf, NOSE_PINK, [(x - 2, y - 6), (x + 2, y - 6), (x, y - 3)])
        mouth_y = y - 3
        for dx in (-1, 1):
            pygame.draw.line(surf, (255, 255, 255), (x + dx * 11, y - 5), (x + dx * 21, y - 8), 1)
            pygame.draw.line(surf, (255, 255, 255), (x + dx * 11, y - 3), (x + dx * 21, y - 3), 1)
    else:
        pygame.draw.ellipse(surf, NOSE_PINK, (x - 2, y - 7, 4, 3))
        pygame.draw.rect(surf, WHITE, (x - 2, y - 2, 4, 4), border_radius=1)
        pygame.draw.rect(surf, (220, 210, 205), (x - 2, y - 2, 4, 4), 1, border_radius=1)
        mouth_y = y - 4

    if kind != "bunny":
        if worried:
            pygame.draw.arc(surf, BROWN, (x - 4, mouth_y + 1, 8, 6), 0.4, 2.7, 1)
        else:
            pygame.draw.arc(surf, BROWN, (x - 4, mouth_y - 3, 8, 6), 3.5, 5.9, 1)

    # eyes and cheeks
    for dx in (-6, 6):
        if happy:
            pygame.draw.arc(surf, BROWN, (x + dx - 3, y - 14, 7, 7), 0.4, 2.8, 2)
        else:
            pygame.draw.circle(surf, BROWN, (x + dx, y - 10), 3)
            pygame.draw.circle(surf, WHITE, (x + dx + 1, y - 11), 1)
    for dx in (-12, 12):
        pygame.draw.circle(surf, BLUSH, (x + dx, y - 3), 3)

    role = cu.get("role")
    if role == "birthday":
        hat = [(x - 10, y - 24), (x + 10, y - 24), (x, y - 51)]
        pygame.draw.polygon(surf, NOSE_PINK, hat)
        pygame.draw.polygon(surf, (214, 106, 122), hat, 1)
        for hx, hy in ((x - 3, y - 32), (x + 3, y - 38), (x - 1, y - 43)):
            pygame.draw.circle(surf, WHITE, (hx, hy), 2)
        pygame.draw.circle(surf, (252, 232, 160), (x, y - 52), 4)
    elif role == "critic":
        pygame.draw.ellipse(surf, (130, 70, 60), (x - 15, y - 34, 30, 11))
        pygame.draw.ellipse(surf, (95, 50, 45), (x - 15, y - 34, 30, 11), 1)
        pygame.draw.circle(surf, (95, 50, 45), (x + 4, y - 35), 2)
        for dx in (-6, 6):
            pygame.draw.circle(surf, BROWN, (x + dx, y - 10), 7, 2)
        pygame.draw.line(surf, BROWN, (x - 1, y - 10), (x + 1, y - 10), 2)
