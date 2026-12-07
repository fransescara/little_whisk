import pygame
from avatars import GENDER_LOOKS


def draw_setup(game, dt):
    game.bg()
    game.card((100, 30, 760, 580), "Create Your Cafe Owner")
    for e in game.keys:
        if e.key == pygame.K_BACKSPACE:
            game.setup_name = game.setup_name[:-1]
        elif e.unicode and e.unicode.isprintable() and len(game.setup_name) < 12:
            game.setup_name += e.unicode

    game.text("Your name:", 22, game.BROWN, (150, 100), bold=True)
    game.rrect((150, 130, 300, 48), game.WHITE, 12, game.PINK)
    cur = "|" if int(pygame.time.get_ticks() / 500) % 2 else ""
    game.text(game.setup_name + cur, 26, game.BROWN, (164, 140))

    game.text("Gender option:", 22, game.BROWN, (150, 205), bold=True)
    gl = ["Female", "Male", "Non-binary", "Prefer not to say"]
    for i, g in enumerate(gl):
        r = (150 + (i % 2) * 190, 238 + (i // 2) * 52, 180, 44)
        if game.button(r, g, col=game.SAGE if game.setup_gender == i else (235, 225, 215), size=16):
            game.setup_gender = i

    # each gender gets looks that fit it; "Prefer not to say" can browse all of them
    looks = GENDER_LOOKS[gl[game.setup_gender]]
    if game.setup_avatar not in looks:
        game.setup_avatar = looks[0]
    pages = (len(looks) + 3) // 4
    page = getattr(game, "setup_page", 0)
    if not (0 <= page < pages) or game.setup_avatar not in looks[page * 4:page * 4 + 4]:
        page = looks.index(game.setup_avatar) // 4
    game.setup_page = page

    game.text("Avatar look:", 22, game.BROWN, (150, 360), bold=True)
    if pages > 1:
        if game.button((330, 356, 40, 32), "<", enabled=page > 0, size=18, col=game.LAV):
            game.setup_page = page - 1
            game.setup_avatar = looks[game.setup_page * 4]
        game.text(f"{page + 1}/{pages}", 16, game.BROWN, (396, 372), center=True, bold=True)
        if game.button((422, 356, 40, 32), ">", enabled=page < pages - 1, size=18, col=game.LAV):
            game.setup_page = page + 1
            game.setup_avatar = looks[game.setup_page * 4]
    for i, idx in enumerate(looks[page * 4:page * 4 + 4]):
        r = pygame.Rect(150 + i * 90, 395, 80, 110)
        game.rrect(r, game.SAGE if game.setup_avatar == idx else (240, 230, 220), 14, game.WHITE)
        game.draw_avatar(r.centerx, r.y + 58, idx, 1.0)
        if game.click and r.collidepoint(game.click):
            game.setup_avatar = idx
            game.click = None
            game.play("click")

    game.rrect((560, 120, 250, 330), game.WHITE, 20, game.PINK)
    game.text("Preview", 22, game.DPINK, (685, 150), center=True, bold=True)
    game.draw_avatar(685, 268, game.setup_avatar, 2.0)
    game.text(game.setup_name or "(your name)", 28, game.BROWN, (685, 395), center=True, bold=True)
    game.text(gl[game.setup_gender], 16, game.BROWN, (685, 428), center=True)

    if game.button((180, 530, 200, 52), "Back", col=game.BUTTER):
        game.state = "menu"
    if game.button((560, 530, 250, 52), "Confirm!", enabled=bool(game.setup_name.strip())):
        game.restaurant.start_new_career(
            game.setup_name.strip(),
            gl[game.setup_gender],
            game.setup_avatar,
        )
        game.intro_page = 0
        game.state = "intro"


def draw_intro(game, dt):
    game.bg()
    game.card((130, 100, 700, 440))
    name = game.restaurant.profile["name"]
    pages = [
        f"Hi, {name}! You've dreamed of owning a cafe for years.",
        "Today, the sign is finally up: Little Whisk.",
        "One stove, six tables, and a bell on the door.",
        "Outside, a cat, a bear and a bunny peek in. It's Day One!",
    ]
    game.draw_avatar(game.W // 2, 222, game.restaurant.profile["avatar"], 2.0)
    n = min(len(pages), game.intro_page + 1)
    for i in range(n):
        game.text(pages[i], 22, game.BROWN, (game.W / 2, 330 + i * 38), center=True)
    last = game.intro_page >= len(pages) - 1
    if game.button((380, 470, 200, 52), "Open the cafe!" if last else "Next"):
        if last:
            game.start_day()
        else:
            game.intro_page += 1
