"food.py"

import pygame
pygame.init()
import random

class Bush:
    def __init__(self, WIDTH, HEIGHT, img_path):
        self.image = pygame.image.load(img_path).convert_alpha()
        self.image = pygame.transform.scale(self.image, (64, 64))  # Optional resize
        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect(
            topleft=(random.randint(0, WIDTH - self.image.get_width()),
                     random.randint(0, HEIGHT - self.image.get_height()))
        )


        # Fruit spawn spots (relative to bush image)
        self.fruit_spots = [
            (10, 10),
            (32, 16),
            (20, 40)
        ]

    def draw(self, surface):
        surface.blit(self.image, self.rect.topleft)

class Fruit:
    def __init__(self, img_path, bush, spot):  # `spot` is one of the bush's fruit_spots
        self.image = pygame.image.load(img_path).convert_alpha()
        self.image = pygame.transform.scale(self.image, (20, 20))
        self.mask = pygame.mask.from_surface(self.image)
        self.regen_time = 30  # 3 seconds, because dt is in seconds
        self.timer = 0
        self.eaten = False
        self.rect = self.image.get_rect(
            topleft=(bush.rect.x + spot[0], bush.rect.y + spot[1])
        )

    def get_eaten(self):

        self.eaten = True
        self.timer = 0

    def update(self, dt):
        if self.eaten:
            self.timer += dt
            #
            if self.timer >= self.regen_time:

                self.eaten = False
                self.timer = 0

    def draw(self, surface):
        surface.blit(self.image, self.rect.topleft)

