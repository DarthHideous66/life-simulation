"water.py"

import pygame
pygame.init()
import random
class Water:

    def __init__(self, WIDTH, HEIGHT, img_path):
        self.image = pygame.image.load(img_path).convert_alpha()
        self.image = pygame.transform.scale(self.image, (100, 100))  # Optional resize
        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect(
            topleft=(random.randint(0, WIDTH - self.image.get_width()),
                     random.randint(0, HEIGHT - self.image.get_height()))
        )

    def draw(self, screen):
        screen.blit(self.image, self.rect.topleft)