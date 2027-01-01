import pygame


class Crate:
    def __init__(self, x, y, size=40, kind="wood"):
        self.rect = pygame.Rect(x, y, size, size)
        self.kind = kind

    def draw(self, surface, camera_x):
        box = self.rect.move(-camera_x, 0)

        if self.kind == "time":
            color = (70, 170, 220)
        else:
            color = (156, 99, 57)

        pygame.draw.rect(surface, color, box)
        pygame.draw.rect(surface, (225, 177, 111), box, 3)
        pygame.draw.line(surface, (92, 58, 37), box.topleft, box.bottomright, 3)
        pygame.draw.line(surface, (92, 58, 37), box.topright, box.bottomleft, 3)

    def destroy(self):
        return self.kind == "wood"
