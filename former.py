import math
import pygame


class Former:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 34, 54)
        self.speed = 4.5
        self.jump_speed = -13.5
        self.gravity = 0.65
        self.vx = 0
        self.vy = 0
        self.on_ground = False

        # Два прыжка: с поверхности и один дополнительный в воздухе.
        self.max_jumps = 2
        self.jumps_remaining = self.max_jumps

        self.facing = 1
        self.spin_timer = 0
        self.animation_time = 0
        self.respawn_point = (x, y)
        self.sprite = self._make_sprite()

    def _make_sprite(self):
        sprite = pygame.Surface((32, 40), pygame.SRCALPHA)

        fur = (240, 112, 30)
        light_fur = (255, 151, 43)
        dark_fur = (184, 66, 24)
        skin = (248, 190, 128)
        blue = (47, 91, 202)
        dark_blue = (29, 53, 132)
        red = (215, 54, 38)
        dark_red = (128, 36, 38)

        # Торчащие пряди и голова
        pygame.draw.rect(sprite, dark_fur, (10, 2, 13, 5))
        pygame.draw.rect(sprite, fur, (12, 1, 10, 5))
        pygame.draw.rect(sprite, light_fur, (15, 0, 5, 4))
        pygame.draw.rect(sprite, fur, (8, 4, 5, 5))
        pygame.draw.rect(sprite, dark_fur, (21, 4, 5, 5))
        pygame.draw.rect(sprite, dark_fur, (7, 6, 19, 14))
        pygame.draw.rect(sprite, fur, (8, 7, 17, 12))
        pygame.draw.rect(sprite, light_fur, (10, 8, 12, 8))

        # Морда, глаза и улыбка
        pygame.draw.rect(sprite, skin, (9, 13, 15, 7))
        pygame.draw.rect(sprite, skin, (12, 11, 11, 8))
        pygame.draw.rect(sprite, (255, 218, 160), (12, 14, 10, 4))
        pygame.draw.rect(sprite, dark_fur, (9, 9, 7, 3))
        pygame.draw.rect(sprite, dark_fur, (18, 9, 7, 3))
        pygame.draw.rect(sprite, (255, 255, 240), (11, 11, 5, 5))
        pygame.draw.rect(sprite, (255, 255, 240), (19, 11, 5, 5))
        pygame.draw.rect(sprite, (30, 35, 40), (13, 12, 2, 4))
        pygame.draw.rect(sprite, (30, 35, 40), (20, 12, 2, 4))
        pygame.draw.rect(sprite, (47, 34, 35), (16, 15, 5, 3))
        pygame.draw.rect(sprite, (111, 43, 37), (13, 18, 9, 2))
        pygame.draw.rect(sprite, (255, 239, 205), (15, 18, 5, 1))

        # Тело и руки
        pygame.draw.rect(sprite, fur, (13, 20, 8, 4))
        pygame.draw.rect(sprite, dark_fur, (9, 22, 15, 9))
        pygame.draw.rect(sprite, fur, (10, 22, 13, 8))
        pygame.draw.rect(sprite, light_fur, (12, 23, 7, 5))
        pygame.draw.rect(sprite, dark_fur, (5, 23, 5, 4))
        pygame.draw.rect(sprite, fur, (4, 25, 5, 5))
        pygame.draw.rect(sprite, skin, (3, 28, 5, 3))
        pygame.draw.rect(sprite, dark_fur, (23, 23, 5, 4))
        pygame.draw.rect(sprite, fur, (24, 25, 5, 5))
        pygame.draw.rect(sprite, skin, (25, 28, 5, 3))

        # Шорты, ноги и кроссовки
        pygame.draw.rect(sprite, dark_blue, (9, 30, 15, 5))
        pygame.draw.rect(sprite, blue, (10, 30, 13, 4))
        pygame.draw.rect(sprite, (89, 137, 245), (12, 30, 5, 2))
        pygame.draw.rect(sprite, dark_fur, (10, 34, 5, 3))
        pygame.draw.rect(sprite, fur, (11, 34, 4, 3))
        pygame.draw.rect(sprite, dark_fur, (19, 34, 5, 3))
        pygame.draw.rect(sprite, fur, (19, 34, 4, 3))
        pygame.draw.rect(sprite, dark_red, (6, 36, 10, 3))
        pygame.draw.rect(sprite, red, (5, 35, 10, 3))
        pygame.draw.rect(sprite, dark_red, (18, 36, 11, 3))
        pygame.draw.rect(sprite, red, (19, 35, 10, 3))

        return pygame.transform.scale(sprite, (64, 80))

    def handle_input(self, keys):
        self.vx = 0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vx = -self.speed
            self.facing = -1

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vx = self.speed
            self.facing = 1

    def jump(self):
        if self.jumps_remaining > 0:
            self.vy = self.jump_speed
            self.jumps_remaining -= 1
            self.on_ground = False

    def spin(self):
        if self.spin_timer <= 0:
            self.spin_timer = 24

    def move(self, platforms, crates):
        solids = platforms + [crate.rect for crate in crates]
        self.vy = min(self.vy + self.gravity, 15)

        self.rect.x += round(self.vx)

        for solid in solids:
            if self.rect.colliderect(solid):
                if self.vx > 0:
                    self.rect.right = solid.left
                elif self.vx < 0:
                    self.rect.left = solid.right

        self.rect.y += round(self.vy)
        self.on_ground = False

        for solid in solids:
            if self.rect.colliderect(solid):
                if self.vy > 0:
                    self.rect.bottom = solid.top
                    self.on_ground = True
                    self.jumps_remaining = self.max_jumps
                elif self.vy < 0:
                    self.rect.top = solid.bottom

                self.vy = 0

        if self.spin_timer > 0:
            self.spin_timer -= 1

        self.animation_time += 1

        if self.rect.top > 700:
            self.respawn()

    def respawn(self):
        self.rect.topleft = self.respawn_point
        self.vx = 0
        self.vy = 0
        self.on_ground = False
        self.jumps_remaining = self.max_jumps

    def draw(self, surface, camera_x):
        sprite = self.sprite

        if self.facing < 0:
            sprite = pygame.transform.flip(sprite, True, False)

        center_x = self.rect.centerx - camera_x
        center_y = self.rect.centery

        if self.spin_timer > 0:
            progress = 1 - self.spin_timer / 24
            angle = -360 * progress * self.facing

            pygame.draw.circle(
                surface,
                (255, 211, 83),
                (center_x, center_y),
                37,
                3,
            )

            rotated = pygame.transform.rotate(sprite, angle)
            destination = rotated.get_rect(center=(center_x, center_y))
            surface.blit(rotated, destination)
            return

        bob = 0
        if self.on_ground and abs(self.vx) > 0:
            bob = round(math.sin(self.animation_time * 0.35) * 2)

        destination = sprite.get_rect(
            midbottom=(center_x, self.rect.bottom + bob)
        )
        surface.blit(sprite, destination)
