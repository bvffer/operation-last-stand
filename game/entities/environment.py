"""Static map sprites that move with the scrolling world."""

import pygame


class WorldSprite(pygame.sprite.Sprite):
    def __init__(self, image, x, y, tile_size):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.midtop = (
            x + tile_size // 2,
            y + (tile_size - self.image.get_height()),
        )

    def update(self, scroll):
        self.rect.x += scroll


class Decoration(WorldSprite):
    pass


class Water(WorldSprite):
    pass


class Exit(WorldSprite):
    pass
