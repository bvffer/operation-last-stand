"""Reusable interface widgets for the game."""

import pygame


class Button:
    def __init__(self, x, y, image, scale):
        width = image.get_width()
        height = image.get_height()
        self.image = pygame.transform.scale(
            image, (int(width * scale), int(height * scale))
        )
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)
        self.clicked = False

    def draw(self, surface):
        action = False
        pos = pygame.mouse.get_pos()

        if self.rect.collidepoint(pos):
            if pygame.mouse.get_pressed()[0] == 1 and not self.clicked:
                self.clicked = True
                action = True

        if pygame.mouse.get_pressed()[0] == 0:
            self.clicked = False

        surface.blit(self.image, (self.rect.x, self.rect.y))
        return action


class ScreenFade:
    def __init__(self, direction, colour, speed):
        self.direction = direction
        self.colour = colour
        self.speed = speed
        self.fade_counter = 0

    def fade(self, surface, screen_width, screen_height):
        fade_complete = False
        self.fade_counter += self.speed
        if self.direction == 1:
            pygame.draw.rect(
                surface,
                self.colour,
                (0 - self.fade_counter, 0, screen_width // 2, screen_height),
            )
            pygame.draw.rect(
                surface,
                self.colour,
                (
                    screen_width // 2 + self.fade_counter,
                    0,
                    screen_width // 2,
                    screen_height,
                ),
            )
            pygame.draw.rect(
                surface,
                self.colour,
                (0, 0 - self.fade_counter, screen_width, screen_height // 2),
            )
            pygame.draw.rect(
                surface,
                self.colour,
                (
                    0,
                    screen_height // 2 + self.fade_counter,
                    screen_width,
                    screen_height // 2,
                ),
            )
        elif self.direction == 2:
            pygame.draw.rect(
                surface,
                self.colour,
                (0, 0, screen_width, self.fade_counter),
            )

        if self.fade_counter >= screen_width:
            fade_complete = True

        return fade_complete


class HealthBar:
    def __init__(self, x, y, health, max_health):
        self.x = x
        self.y = y
        self.health = health
        self.max_health = max_health

    def draw(self, surface, health):
        self.health = health
        ratio = self.health / self.max_health
        pygame.draw.rect(surface, (0, 0, 0), (self.x - 2, self.y - 2, 154, 24))
        pygame.draw.rect(surface, (255, 0, 0), (self.x, self.y, 150, 20))
        pygame.draw.rect(
            surface, (0, 255, 0), (self.x, self.y, 150 * ratio, 20)
        )
