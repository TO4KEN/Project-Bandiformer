import inspect

import pygame

from former import Former
from objectsenemies import Enemy


WIDTH = 960
HEIGHT = 540
FPS = 60
LEVEL_WIDTH = 2600
GROUND_Y = 455

SKY = (153, 210, 236)
GROUND = (112, 158, 83)
GRASS = (82, 135, 66)
DARK = (35, 45, 55)
WOOD = (132, 83, 45)
WOOD_LIGHT = (190, 137, 77)
PORTAL_BLUE = (50, 130, 220)


def make_enemy(x, y, enemy_type, patrol_range=80, speed=1.2):
    """Создаёт врага с учётом параметров конструктора Enemy."""
    parameters = inspect.signature(Enemy.__init__).parameters
    kwargs = {}

    for name in ("enemy_type", "kind", "type"):
        if name in parameters:
            kwargs[name] = enemy_type
            break

    if "patrol_range" in parameters:
        kwargs["patrol_range"] = patrol_range
    if "speed" in parameters:
        kwargs["speed"] = speed
    if "left_bound" in parameters:
        kwargs["left_bound"] = x - patrol_range
    if "right_bound" in parameters:
        kwargs["right_bound"] = x + patrol_range

    enemy = Enemy(x, y, **kwargs)

    if not hasattr(enemy, "alive"):
        enemy.alive = True

    return enemy


def draw_tree(surface, x, ground_y, camera_x):
    screen_x = x - camera_x // 3

    pygame.draw.rect(
        surface,
        (112, 73, 44),
        (screen_x + 20, ground_y - 75, 18, 75),
    )
    pygame.draw.circle(
        surface, (60, 125, 62), (screen_x + 28, ground_y - 88), 34
    )
    pygame.draw.circle(
        surface, (76, 148, 70), (screen_x + 8, ground_y - 72), 23
    )
    pygame.draw.circle(
        surface, (76, 148, 70), (screen_x + 48, ground_y - 72), 23
    )


def draw_house(surface, x, ground_y, camera_x):
    screen_x = x - camera_x // 3
    y = ground_y - 120

    pygame.draw.rect(surface, (224, 190, 127), (screen_x, y + 35, 110, 85))
    pygame.draw.polygon(
        surface,
        (139, 71, 55),
        [
            (screen_x - 10, y + 40),
            (screen_x + 55, y),
            (screen_x + 120, y + 40),
        ],
    )
    pygame.draw.rect(
        surface, (103, 67, 43), (screen_x + 43, y + 75, 27, 45)
    )
    pygame.draw.rect(
        surface, (127, 190, 210), (screen_x + 12, y + 55, 23, 22)
    )
    pygame.draw.rect(
        surface, (127, 190, 210), (screen_x + 77, y + 55, 23, 22)
    )


def draw_crate(surface, crate, camera_x):
    screen_rect = crate.move(-camera_x, 0)

    pygame.draw.rect(surface, WOOD, screen_rect)
    pygame.draw.rect(surface, WOOD_LIGHT, screen_rect, 4)
    pygame.draw.line(
        surface,
        WOOD_LIGHT,
        screen_rect.topleft,
        screen_rect.bottomright,
        3,
    )
    pygame.draw.line(
        surface,
        WOOD_LIGHT,
        screen_rect.topright,
        screen_rect.bottomleft,
        3,
    )


def run_game():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Project BandiFormer — The Greater Village")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 29)

    player = Former(80, GROUND_Y - 65)

    platforms = [
        pygame.Rect(0, GROUND_Y, LEVEL_WIDTH, HEIGHT - GROUND_Y),
        pygame.Rect(330, 375, 150, 20),
        pygame.Rect(680, 325, 160, 20),
        pygame.Rect(1080, 375, 180, 20),
        pygame.Rect(1500, 325, 170, 20),
        pygame.Rect(1930, 375, 170, 20),
    ]

    crates = [
        pygame.Rect(260, GROUND_Y - 40, 40, 40),
        pygame.Rect(380, 335, 40, 40),
        pygame.Rect(740, 285, 40, 40),
        pygame.Rect(1160, 335, 40, 40),
        pygame.Rect(1560, 285, 40, 40),
        pygame.Rect(1990, 335, 40, 40),
    ]
    broken_crates = set()

    enemies = [
        make_enemy(520, GROUND_Y - 56, "armadillo", 75, 1.1),
        make_enemy(900, GROUND_Y - 44, "penguin", 85, 1.2),
        make_enemy(1320, GROUND_Y - 56, "armadillo", 90, 1.3),
        make_enemy(1740, GROUND_Y - 44, "penguin", 80, 1.1),
        make_enemy(2180, GROUND_Y - 56, "armadillo", 75, 1.2),
    ]

    portal = pygame.Rect(LEVEL_WIDTH - 75, GROUND_Y - 80, 50, 80)
    camera_x = 0
    running = True
    level_complete = False

    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    player.jump()
                elif event.key in (pygame.K_x, pygame.K_LSHIFT, pygame.K_RSHIFT):
                    player.spin()
                elif event.key == pygame.K_ESCAPE:
                    running = False
                elif (
                    event.key == pygame.K_e
                    and level_complete
                    and player.rect.colliderect(portal)
                ):
                    running = False

        player.handle_input(pygame.key.get_pressed())

        # Ящики — pygame.Rect, поэтому передаём в move() пустой список.
        player.move(platforms, [])

        for enemy in enemies:
            enemy.update()

            if not enemy.alive or not player.rect.colliderect(enemy.rect):
                continue

            landed_on_enemy = (
                player.vy > 0
                and player.rect.bottom - enemy.rect.top < 22
            )

            if landed_on_enemy or player.spin_timer > 0:
                enemy.defeat()

                if landed_on_enemy:
                    player.vy = -9
            else:
                player.respawn()

        if player.spin_timer > 0:
            attack_area = player.rect.inflate(60, 35)

            for index, crate in enumerate(crates):
                if (
                    index not in broken_crates
                    and attack_area.colliderect(crate)
                ):
                    broken_crates.add(index)

        for index, crate in enumerate(crates):
            if index in broken_crates:
                continue

            if not player.rect.colliderect(crate):
                continue

            if player.vy > 0 and player.rect.bottom - crate.top < 20:
                broken_crates.add(index)
                player.vy = -6

        level_complete = player.rect.colliderect(portal)
        camera_x = max(
            0,
            min(player.rect.centerx - WIDTH // 2, LEVEL_WIDTH - WIDTH),
        )

        screen.fill(SKY)

        for x in range(100, LEVEL_WIDTH, 360):
            draw_tree(screen, x, GROUND_Y, camera_x)

        for x in range(230, LEVEL_WIDTH, 720):
            draw_house(screen, x, GROUND_Y, camera_x)

        for platform in platforms:
            screen_rect = platform.move(-camera_x, 0)
            pygame.draw.rect(screen, GROUND, screen_rect)
            pygame.draw.rect(
                screen,
                GRASS,
                (screen_rect.x, screen_rect.y, screen_rect.width, 9),
            )

        for index, crate in enumerate(crates):
            if index not in broken_crates:
                draw_crate(screen, crate, camera_x)

        for enemy in enemies:
            enemy.draw(screen, camera_x)

        portal_screen = portal.move(-camera_x, 0)
        portal_color = PORTAL_BLUE if level_complete else (95, 105, 115)
        pygame.draw.ellipse(screen, portal_color, portal_screen)
        pygame.draw.ellipse(screen, (115, 225, 255), portal_screen, 5)

        player.draw(screen, camera_x)

        hud = font.render(
            f"The Greater Village   Ящики: "
            f"{len(broken_crates)}/{len(crates)}",
            True,
            DARK,
        )
        screen.blit(hud, (20, 20))

        if level_complete:
            message = font.render(
                "Press E to exit the level.",
                True,
                DARK,
            )
            screen.blit(message, (20, 55))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    run_game()
