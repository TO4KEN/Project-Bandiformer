import pygame

from former import Former


WIDTH = 960
HEIGHT = 540
FPS = 60

LEVEL_WIDTH = 2600
GROUND_Y = 455

SKY = (145, 205, 235)
SNOW = (235, 245, 250)
ICE = (145, 205, 220)
DARK = (35, 45, 55)
PURPLE = (170, 100, 255)


class SnowEnemy:
    """Патрулирующий тюлень или пиксельный пингвин."""

    def __init__(self, x, y, kind, patrol_left, patrol_right):
        self.kind = kind.lower()
        self.rect = pygame.Rect(x, y, 32, 44)
        self.patrol_left = patrol_left
        self.patrol_right = patrol_right
        self.speed = 1.5
        self.direction = 1
        self.alive = True

    def update(self):
        if not self.alive:
            return

        self.rect.x += round(self.speed * self.direction)

        if self.rect.left <= self.patrol_left:
            self.rect.left = self.patrol_left
            self.direction = 1
        elif self.rect.right >= self.patrol_right:
            self.rect.right = self.patrol_right
            self.direction = -1

    def draw(self, surface, camera_x):
        if not self.alive:
            return

        x = self.rect.x - camera_x
        y = self.rect.y

        if self.kind == "penguin":
            self._draw_penguin(surface, x, y)
        else:
            self._draw_seal(surface, x, y)

    def _draw_penguin(self, surface, x, y):
        s = 2

        dark = (24, 39, 53)
        body = (35, 57, 72)
        white = (238, 238, 225)
        orange = (237, 145, 43)
        brown = (117, 77, 48)
        black = (15, 18, 20)

        def pixel(px, py, width, height, color):
            pygame.draw.rect(
                surface,
                color,
                (x + px * s, y + py * s, width * s, height * s),
            )

        # Тело и голова
        pixel(4, 7, 9, 13, body)
        pixel(5, 3, 8, 7, dark)

        # Крылья
        pixel(2, 9, 3, 8, dark)
        pixel(12, 9, 2, 7, dark)

        # Светлая грудка и лицо
        pixel(7, 8, 5, 10, white)
        pixel(9, 4, 3, 3, white)
        pixel(10, 5, 1, 1, black)

        # Клюв, лапы и коричневая деталь сверху
        pixel(13, 6, 3, 2, orange)
        pixel(5, 20, 4, 2, orange)
        pixel(10, 20, 4, 2, orange)
        pixel(7, 2, 5, 1, brown)

    def _draw_seal(self, surface, x, y):
        dark_gray = (75, 91, 104)
        gray = (145, 161, 171)
        light_gray = (210, 220, 222)
        black = (25, 30, 34)
        orange = (218, 137, 76)

        pygame.draw.ellipse(surface, dark_gray, (x, y + 16, 42, 23))
        pygame.draw.ellipse(surface, gray, (x + 10, y + 7, 26, 24))
        pygame.draw.ellipse(surface, light_gray, (x + 13, y + 15, 19, 14))

        pygame.draw.circle(surface, black, (x + 29, y + 15), 2)
        pygame.draw.circle(surface, black, (x + 38, y + 20), 2)
        pygame.draw.ellipse(surface, dark_gray, (x + 2, y + 29, 19, 8))
        pygame.draw.ellipse(surface, dark_gray, (x + 24, y + 29, 18, 8))
        pygame.draw.ellipse(surface, orange, (x + 12, y + 35, 10, 5))
        pygame.draw.ellipse(surface, orange, (x + 27, y + 35, 10, 5))


class SnowBox:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 40, 40)
        self.broken = False

    def draw(self, surface, camera_x):
        if self.broken:
            return

        rect = self.rect.move(-camera_x, 0)
        pygame.draw.rect(surface, (160, 95, 45), rect)
        pygame.draw.rect(surface, (220, 160, 85), rect, 4)
        pygame.draw.line(
            surface, (220, 160, 85), rect.topleft, rect.bottomright, 3
        )
        pygame.draw.line(
            surface, (220, 160, 85), rect.topright, rect.bottomleft, 3
        )


class Gem:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 22, 28)
        self.collected = False

    def draw(self, surface, camera_x):
        if self.collected:
            return

        x = self.rect.centerx - camera_x
        y = self.rect.centery

        points = [
            (x, y - 14),
            (x + 11, y),
            (x, y + 14),
            (x - 11, y),
        ]

        pygame.draw.polygon(surface, PURPLE, points)
        pygame.draw.polygon(surface, (230, 205, 255), points, 2)


def run_snowworld():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Project BandiFormer — Snow World")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 30)
    small_font = pygame.font.Font(None, 25)

    player = Former(80, GROUND_Y - 65)

    platforms = [
        pygame.Rect(0, GROUND_Y, LEVEL_WIDTH, HEIGHT - GROUND_Y),
        pygame.Rect(380, 370, 150, 22),
        pygame.Rect(750, 315, 160, 22),
        pygame.Rect(1200, 370, 180, 22),
        pygame.Rect(1680, 320, 180, 22),
        pygame.Rect(2100, 370, 160, 22),
    ]

    boxes = [
        SnowBox(260, GROUND_Y - 40),
        SnowBox(450, 330),
        SnowBox(820, 275),
        SnowBox(1260, 330),
        SnowBox(1740, 280),
        SnowBox(2160, 330),
    ]

    enemies = [
        SnowEnemy(600, GROUND_Y - 44, "seal", 540, 700),
        SnowEnemy(980, GROUND_Y - 44, "penguin", 920, 1090),
        SnowEnemy(1450, GROUND_Y - 44, "seal", 1380, 1560),
        SnowEnemy(1900, GROUND_Y - 44, "penguin", 1840, 2040),
    ]

    # Три обычных кристалла
    gems = [
        Gem(LEVEL_WIDTH - 150, GROUND_Y - 90),
        Gem(LEVEL_WIDTH - 105, GROUND_Y - 125),
        Gem(LEVEL_WIDTH - 60, GROUND_Y - 90),
    ]

    # Бонусный гем появляется только после разрушения всех ящиков
    bonus_gem = Gem(LEVEL_WIDTH - 105, GROUND_Y - 190)
    bonus_gem_unlocked = False
    bonus_gem_collected = False

    portal = pygame.Rect(LEVEL_WIDTH - 35, GROUND_Y - 75, 35, 75)

    boxes_broken = 0
    gems_collected = 0
    camera_x = 0
    running = True
    won = False

    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    player.jump()

                elif event.key in (
                    pygame.K_x,
                    pygame.K_LSHIFT,
                    pygame.K_RSHIFT,
                ):
                    player.spin()

                elif event.key == pygame.K_ESCAPE:
                    running = False

                elif (
                    event.key == pygame.K_e
                    and won
                    and player.rect.colliderect(portal)
                ):
                    running = False

        keys = pygame.key.get_pressed()
        player.handle_input(keys)

        active_boxes = [box for box in boxes if not box.broken]
        player.move(platforms, active_boxes)

        # Врагов можно победить прыжком сверху или вращением.
        for enemy in enemies:
            enemy.update()

            if not enemy.alive or not player.rect.colliderect(enemy.rect):
                continue

            landed_on_enemy = (
                player.vy > 0
                and player.rect.bottom - enemy.rect.top < 22
            )

            if landed_on_enemy or player.spin_timer > 0:
                enemy.alive = False

                if landed_on_enemy:
                    player.vy = -9
            else:
                player.respawn()

        # Вращение ломает ящики.
        if player.spin_timer > 0:
            attack_area = player.rect.inflate(60, 35)

            for box in boxes:
                if not box.broken and attack_area.colliderect(box.rect):
                    box.broken = True
                    boxes_broken += 1

        # Ящики также ломаются при приземлении сверху.
        for box in boxes:
            if box.broken or not player.rect.colliderect(box.rect):
                continue

            if player.vy > 0 and player.rect.bottom - box.rect.top < 20:
                box.broken = True
                boxes_broken += 1
                player.vy = -6

        # Обычные кристаллы.
        for gem in gems:
            if not gem.collected and player.rect.colliderect(gem.rect):
                gem.collected = True
                gems_collected += 1

        # Разрушение всех ящиков открывает бонусный гем.
        if boxes_broken == len(boxes):
            bonus_gem_unlocked = True

        if (
            bonus_gem_unlocked
            and not bonus_gem_collected
            and player.rect.colliderect(bonus_gem.rect)
        ):
            bonus_gem.collected = True
            bonus_gem_collected = True

        # Для победы нужны все обычные кристаллы и бонусный гем.
        won = (
            gems_collected == len(gems)
            and bonus_gem_collected
        )

        camera_x = max(
            0,
            min(player.rect.centerx - WIDTH // 2, LEVEL_WIDTH - WIDTH),
        )

        screen.fill(SKY)

        # Снежные холмы на заднем плане.
        pygame.draw.ellipse(
            screen,
            (200, 230, 240),
            (100 - camera_x // 4, 300, 420, 220),
        )
        pygame.draw.ellipse(
            screen,
            (185, 220, 235),
            (650 - camera_x // 4, 320, 500, 210),
        )

        # Земля и платформы.
        for platform in platforms:
            rect = platform.move(-camera_x, 0)
            pygame.draw.rect(screen, ICE, rect)
            pygame.draw.rect(screen, SNOW, (rect.x, rect.y, rect.width, 8))

        for box in boxes:
            box.draw(screen, camera_x)

        for enemy in enemies:
            enemy.draw(screen, camera_x)

        for gem in gems:
            gem.draw(screen, camera_x)

        if bonus_gem_unlocked:
            bonus_gem.draw(screen, camera_x)

        # Портал меняет цвет после выполнения условий.
        portal_screen = portal.move(-camera_x, 0)
        portal_color = (45, 125, 220) if won else (90, 100, 115)
        portal_glow = (80, 220, 255) if won else (145, 155, 165)

        pygame.draw.ellipse(screen, portal_color, portal_screen)
        pygame.draw.ellipse(screen, portal_glow, portal_screen, 5)

        player.draw(screen, camera_x)

        hud = font.render(
            f"Crates: {boxes_broken}/{len(boxes)}   "
            f"Crystals: {gems_collected}/{len(gems)}   "
            f"Bonus: {'1/1' if bonus_gem_collected else '0/1'}",
            True,
            DARK,
        )
        screen.blit(hud, (20, 20))

        if not bonus_gem_unlocked:
            message_text = "Please Break all crates to get gem."
            message = small_font.render(message_text, True, DARK)
            screen.blit(message, (20, 55))
        elif not won:
            message_text = "collect all crystals to get bonus gem."
            message = small_font.render(message_text, True, DARK)
            screen.blit(message, (20, 55))
        else:
            message_text = "You Level completed! approach the portal and press button E to exit level."
            message = small_font.render(message_text, True, DARK)
            screen.blit(message, (20, 55))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    run_snowworld()
