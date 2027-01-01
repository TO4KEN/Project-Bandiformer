import time
import pygame

from crates import Crate
from former import Former
from objectsenemies import Enemy


WIDTH = 960
HEIGHT = 540

SKY = (115, 195, 235)
GROUND = (72, 125, 67)
DIRT = (123, 83, 51)
GOLD = (255, 215, 65)
DARK = (45, 43, 55)


def draw_text(surface, font, text, x, y, color=DARK):
    image = font.render(text, True, color)
    surface.blit(image, (x, y))


def run_game(time_trial=False):
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Project BandiFormer — Jungle")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 32)

    level_width = 2200
    portal = pygame.Rect(level_width - 150, 350, 54, 70)

    platforms = [
        pygame.Rect(0, 470, 620, 70),
        pygame.Rect(720, 430, 380, 110),
        pygame.Rect(1190, 470, 420, 70),
        pygame.Rect(1690, 420, 510, 120),
        pygame.Rect(390, 355, 140, 24),
        pygame.Rect(850, 315, 150, 24),
        pygame.Rect(1320, 355, 140, 24),
    ]

    crates = [
        Crate(270, 430),
        Crate(310, 430),
        Crate(950, 390),
        Crate(1440, 430),
    ]

    enemies = [
        Enemy(490, 430, 450, 585),
        Enemy(1270, 430, 1210, 1570, speed=1.8),
    ]

    gems = [
        pygame.Rect(x, y, 20, 24)
        for x, y in [
            (220, 405),
            (410, 315),
            (470, 315),
            (875, 275),
            (1020, 385),
            (1355, 315),
            (1510, 430),
            (1810, 370),
        ]
    ]

    player = Former(80, 390)
    score = 0
    camera_x = 0
    start_time = time.time()
    won = False

    while True:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return

            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    player.jump()

                if event.key in (
                    pygame.K_x,
                    pygame.K_LSHIFT,
                    pygame.K_RSHIFT,
                ):
                    player.spin()

        keys = pygame.key.get_pressed()

        player.handle_input(keys)
        player.move(platforms, crates)

        # На последнем участке показываем портал.
        if player.rect.x >= level_width - 220:
            won = True

        # Вход в портал возвращает управление в хаб.
        if won and player.rect.colliderect(portal) and keys[pygame.K_e]:
            return

        # Вращательная атака ломает ящики и побеждает врагов.
        if player.spin_timer > 0:
            attack_area = player.rect.inflate(60, 35)

            crates[:] = [
                crate
                for crate in crates
                if not (
                    attack_area.colliderect(crate.rect)
                    and crate.destroy()
                )
            ]

            enemies[:] = [
                enemy
                for enemy in enemies
                if not attack_area.colliderect(enemy.rect)
            ]

        # Движение и столкновение с врагами.
        for enemy in enemies[:]:
            enemy.update()

            if player.rect.colliderect(enemy.rect):
                landed_on_enemy = (
                    player.vy > 0
                    and player.rect.bottom - enemy.rect.top < 22
                )

                if landed_on_enemy:
                    enemies.remove(enemy)
                    player.vy = -9
                elif player.spin_timer <= 0:
                    player.respawn()
                    break

        # Сбор кристаллов.
        for gem in gems[:]:
            if player.rect.colliderect(gem):
                gems.remove(gem)
                score += 1

        # Камера следует за персонажем.
        camera_x = max(
            0,
            min(player.rect.centerx - WIDTH // 2, level_width - WIDTH),
        )

        screen.fill(SKY)

        # Облака.
        for x, y in [
            (130, 105),
            (440, 150),
            (760, 90),
            (1020, 130),
            (1770, 100),
        ]:
            cloud_x = int(x - camera_x // 3)
            pygame.draw.circle(screen, (240, 250, 255), (cloud_x, y), 25)
            pygame.draw.circle(
                screen, (240, 250, 255), (cloud_x + 25, y + 5), 20
            )
            pygame.draw.circle(
                screen, (240, 250, 255), (cloud_x - 22, y + 7), 18
            )

        # Земля и платформы.
        for platform in platforms:
            shown = platform.move(-camera_x, 0)
            pygame.draw.rect(screen, DIRT, shown)
            pygame.draw.rect(
                screen,
                GROUND,
                (shown.x, shown.y, shown.width, 12),
            )

        # Ящики и враги.
        for crate in crates:
            crate.draw(screen, camera_x)

        for enemy in enemies:
            enemy.draw(screen, camera_x)

        # Кристаллы.
        for gem in gems:
            shown = gem.move(-camera_x, 0)
            points = [
                (shown.centerx, shown.top),
                (shown.right, shown.centery),
                (shown.centerx, shown.bottom),
                (shown.left, shown.centery),
            ]
            pygame.draw.polygon(screen, GOLD, points)
            pygame.draw.polygon(screen, (255, 248, 175), points, 2)

        # Портал.
        portal_screen = portal.move(-camera_x, 0)
        pygame.draw.ellipse(screen, (45, 125, 220), portal_screen)
        pygame.draw.ellipse(screen, (80, 220, 255), portal_screen, 5)
        pygame.draw.ellipse(
            screen,
            (190, 250, 255),
            portal_screen.inflate(-14, -12),
            3,
        )

        player.draw(screen, camera_x)

        draw_text(screen, font, f"Crystals: {score}/8", 20, 18)

        if time_trial:
            elapsed = time.time() - start_time
            draw_text(screen, font, f"Time: {elapsed:.1f} second", 20, 50)
        else:
            draw_text(
                screen,
                font,
                "A/D or ←/→ — Move   SPACE — Jump   X — Spin",
                20,
                50,
            )

        if won:
            draw_text(
                screen,
                font,
                "Press E to exit level",
                portal_screen.x - 120,
                portal_screen.y - 35,
                (20, 90, 40),
            )

        pygame.display.flip()


if __name__ == "__main__":
    run_game()
