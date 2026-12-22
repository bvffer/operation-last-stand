import csv
import math
import os
import random

import pygame
from pygame import mixer

from algorithms import (
    bresenham_line,
    cubic_bezier,
    dda_line,
    midpoint_circle_points,
    multiply,
    point_in_circle,
    rotation,
    transform_point,
    translation,
)
from game.ui import Button, HealthBar, ScreenFade
from game.entities.actors import Drone, Soldier
from game.entities.environment import Decoration, Exit, Water
from game.entities.projectiles import Bullet, Explosion, Grenade
from game.entities.world import ItemBox, World

mixer.init()
pygame.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = int(SCREEN_WIDTH * 0.8)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Operation: Last Stand")

# set frame rate
clock = pygame.time.Clock()
FPS = 60

# game variables
GRAVITY = 1
JUMP_VELOCITY = -15.5  # عدّل القيمة دي لتزويد أو تقليل ارتفاع النط
SCROLL_THRESH = 200
TILE_SIZE = 40
ROWS = 16
COLS = 150
TILE_TYPES = 21
MAX_LEVELS = 3
screen_scroll = 0
bg_scroll = 0
level = 1
start_game = False
start_intro = False
paused = False
ANIMATION_COOLDOWN = 100
EXPLOSION_SPEED = 4
BLAST_RADIUS = TILE_SIZE * 2
LINE_OF_SIGHT_RANGE = 300


def line_blocked(points, obstacles, padding=1, step=2):
    """True when a Bresenham path crosses a solid tile, endpoints excluded."""
    samples = points[1:-1:step]
    if not samples:
        return False
    xs = [point[0] for point in samples]
    ys = [point[1] for point in samples]
    area = pygame.Rect(min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1)
    for _, tile_rect in obstacles:
        if not tile_rect.colliderect(area):
            continue
        padded = tile_rect.inflate(padding * 2, padding * 2)
        for point in samples:
            if padded.collidepoint(point):
                return True
    return False

# define player action variables
moving_left = False
moving_right = False
shoot = False
grenade = False
grenade_thrown = False

# load music and sounds
pygame.mixer.music.load("assets/audio/music2.mp3")
pygame.mixer.music.set_volume(0.3)
pygame.mixer.music.play(-1, 0.0, 5000)

jump_fx = pygame.mixer.Sound("assets/audio/jump.wav")
jump_fx.set_volume(0.05)

shot_fx = pygame.mixer.Sound("assets/audio/shot.wav")
shot_fx.set_volume(0.05)

grenade_fx = pygame.mixer.Sound("assets/audio/grenade.wav")
grenade_fx.set_volume(0.05)

# load button images
start_img = pygame.image.load("assets/img/start_btn.png").convert_alpha()
exit_img = pygame.image.load("assets/img/exit_btn.png").convert_alpha()
restart_img = pygame.image.load("assets/img/restart_btn.png").convert_alpha()

# load background images
pine1_img = pygame.image.load("assets/img/background/pine1.png").convert_alpha()
pine2_img = pygame.image.load("assets/img/background/pine2.png").convert_alpha()
mountain_img = pygame.image.load("assets/img/background/mountain.png").convert_alpha()
sky_img = pygame.image.load("assets/img/background/sky_cloud.png").convert_alpha()

# store tiles in a list
img_list = []
for x in range(TILE_TYPES):
    img = pygame.image.load(f"assets/img/tile/{x}.png").convert_alpha()
    img = pygame.transform.scale(img, (TILE_SIZE, TILE_SIZE))
    img_list.append(img)

# load icon and item box images
bullet_img = pygame.image.load("assets/img/icons/bullet.png").convert_alpha()
grenade_img = pygame.image.load("assets/img/icons/grenade.png").convert_alpha()
health_box_img = pygame.image.load("assets/img/icons/health_box.png").convert_alpha()
ammo_box_img = pygame.image.load("assets/img/icons/ammo_box.png").convert_alpha()
grenade_box_img = pygame.image.load("assets/img/icons/grenade_box.png").convert_alpha()

item_boxes = {
    "Health": health_box_img,
    "Ammo": ammo_box_img,
    "Grenade": grenade_box_img,
}

# define colors
BG = (144, 201, 120)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

# define font
font = pygame.font.SysFont("Futura", 30)


def draw_bg():
    screen.fill(BG)
    width = sky_img.get_width()
    for x in range(5):
        screen.blit(sky_img, ((x * width) - bg_scroll * 0.5, 0))
        screen.blit(
            mountain_img,
            (
                (x * width) - bg_scroll * 0.6,
                SCREEN_HEIGHT - mountain_img.get_height() - 300,
            ),
        )
        screen.blit(
            pine1_img,
            (
                (x * width) - bg_scroll * 0.7,
                SCREEN_HEIGHT - pine1_img.get_height() - 150,
            ),
        )
        screen.blit(
            pine2_img,
            ((x * width) - bg_scroll * 0.8, SCREEN_HEIGHT - pine2_img.get_height()),
        )


def draw_text(text, font, text_col, x, y):
    img = font.render(text, True, text_col)
    screen.blit(img, (x, y))


def reset_level():
    enemy_group.empty()
    drone_group.empty()
    bullet_group.empty()
    grenade_group.empty()
    explosion_group.empty()
    item_box_group.empty()
    decoration_group.empty()
    water_group.empty()
    exit_group.empty()

    data = []
    for _ in range(ROWS):
        r = [-1] * COLS
        data.append(r)
    return data


# create screen fades
intro_fade = ScreenFade(1, BLACK, 4)
death_fade = ScreenFade(2, RED, 4)

# create buttons
start_button = Button(SCREEN_WIDTH // 2 - 130, SCREEN_HEIGHT // 2 - 150, start_img, 1)
exit_button = Button(SCREEN_WIDTH // 2 - 110, SCREEN_HEIGHT // 2 + 50, exit_img, 1)
restart_button = Button(
    SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 - 50, restart_img, 2
)

# create sprite groups
enemy_group = pygame.sprite.Group()
drone_group = pygame.sprite.Group()
bullet_group = pygame.sprite.Group()
grenade_group = pygame.sprite.Group()
explosion_group = pygame.sprite.Group()
item_box_group = pygame.sprite.Group()
decoration_group = pygame.sprite.Group()
water_group = pygame.sprite.Group()
exit_group = pygame.sprite.Group()

# create empty tile list
world_data = []
for row in range(ROWS):
    r = [-1] * COLS
    world_data.append(r)

# load in level data and create world
with open(f"assets/level{level}_data.csv", newline="") as csvfile:
    reader = csv.reader(csvfile, delimiter=",")
    for x, row in enumerate(reader):
        for y, tile in enumerate(row):
            world_data[x][y] = int(tile)

world = World()
player, health_bar = world.process_data(world_data)

class Game:
    """Own the interactive game loop."""

    def run(self):
        global run, start_game, start_intro, paused, bg_scroll, level, world_data
        global world, player, health_bar, screen_scroll
        global moving_left, moving_right, shoot, grenade, grenade_thrown

        run = True
        while run:
            clock.tick(FPS)

            if not start_game:
                screen.fill(BG)
                if start_button.draw(screen):
                    start_game = True
                    start_intro = True
                    paused = False
                if exit_button.draw(screen):
                    run = False
            else:
                if paused:
                    screen_scroll = 0
                draw_bg()
                world.draw()

                if health_bar:
                    health_bar.draw(screen, player.health)

                draw_text("AMMO: ", font, WHITE, 10, 35)
                for x in range(player.ammo):
                    screen.blit(bullet_img, (90 + (x * 10), 40))

                draw_text("GRENADES: ", font, WHITE, 10, 60)
                for x in range(player.grenades):
                    screen.blit(grenade_img, (135 + (x * 15), 60))

                if start_intro:
                    if intro_fade.fade(screen, SCREEN_WIDTH, SCREEN_HEIGHT):
                        start_intro = False
                        intro_fade.fade_counter = 0

                if player.alive:
                    if not paused:
                        mouse_x, mouse_y = pygame.mouse.get_pos()
                        aim = (mouse_x - player.rect.centerx, mouse_y - player.rect.centery)
                        if shoot:
                            player.shoot(aim)
                        elif grenade and not grenade_thrown and player.grenades > 0:
                            grenade = Grenade(
                                player.rect.centerx
                                + (0.5 * player.rect.size[0] * player.direction),
                                player.rect.top,
                                player.direction,
                            )
                            grenade_group.add(grenade)
                            player.grenades -= 1
                            grenade_thrown = True

                        if player.in_air:
                            player.update_action(2)
                        elif moving_left or moving_right:
                            player.update_action(1)
                        else:
                            player.update_action(0)

                        screen_scroll, level_complete = player.move(moving_left, moving_right)
                        bg_scroll -= screen_scroll

                        # face where the mouse aims, otherwise face the walking direction
                        if abs(aim[0]) > 4:
                            player.direction = 1 if aim[0] > 0 else -1
                            player.flip = aim[0] < 0

                        if level_complete:
                            level += 1
                            bg_scroll = 0
                            world_data = reset_level()
                            if level <= MAX_LEVELS:
                                with open(
                                    f"assets/level{level}_data.csv", newline=""
                                ) as csvfile:
                                    reader = csv.reader(csvfile, delimiter=",")
                                    for x, row in enumerate(reader):
                                        for y, tile in enumerate(row):
                                            world_data[x][y] = int(tile)
                                world = World()
                                player, health_bar = world.process_data(world_data)
                                start_intro = True
                else:
                    screen_scroll = 0
                    if death_fade.fade(screen, SCREEN_WIDTH, SCREEN_HEIGHT):
                        if restart_button.draw(screen):
                            death_fade.fade_counter = 0
                            start_intro = True
                            paused = False
                            bg_scroll = 0
                            world_data = reset_level()
                            with open(f"assets/level{level}_data.csv", newline="") as csvfile:
                                reader = csv.reader(csvfile, delimiter=",")
                                for x, row in enumerate(reader):
                                    for y, tile in enumerate(row):
                                        world_data[x][y] = int(tile)
                            world = World()
                            player, health_bar = world.process_data(world_data)

                if not paused:
                    player.update()
                player.draw()

                for enemy in enemy_group:
                    if not paused:
                        enemy.ai()
                        enemy.update()
                    enemy.draw()

                if not paused:
                    bullet_group.update()
                    drone_group.update()
                    grenade_group.update()
                    explosion_group.update()
                    item_box_group.update()
                    decoration_group.update(screen_scroll)
                    water_group.update(screen_scroll)
                    exit_group.update(screen_scroll)

                bullet_group.draw(screen)
                for bullet in bullet_group:
                    bullet.draw()
                drone_group.draw(screen)
                grenade_group.draw(screen)
                for grenade in grenade_group:
                    grenade.draw_warning()
                explosion_group.draw(screen)
                item_box_group.draw(screen)
                decoration_group.draw(screen)
                water_group.draw(screen)
                exit_group.draw(screen)

                # crosshair: where the player's bullets will fly
                mouse_pos = pygame.mouse.get_pos()
                for point in midpoint_circle_points(mouse_pos[0], mouse_pos[1], 6):
                    if 0 <= point[0] < SCREEN_WIDTH and 0 <= point[1] < SCREEN_HEIGHT:
                        screen.set_at(point, (255, 235, 170))
                screen.set_at(mouse_pos, (255, 235, 170))

                if paused:
                    shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                    shade.fill((0, 0, 0, 150))
                    screen.blit(shade, (0, 0))
                    label = font.render("PAUSED", True, WHITE)
                    hint = font.render("Press P to resume", True, WHITE)
                    screen.blit(
                        label,
                        label.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20)),
                    )
                    screen.blit(
                        hint,
                        hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20)),
                    )

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    run = False

                if event.type == pygame.KEYDOWN:
                    if paused and event.key not in (pygame.K_p, pygame.K_ESCAPE):
                        continue
                    if event.key == pygame.K_a:
                        moving_left = True
                    if event.key == pygame.K_d:
                        moving_right = True
                    if event.key == pygame.K_q:
                        grenade = True
                    if event.key == pygame.K_w or event.key == pygame.K_SPACE:
                        if player.alive:
                            player.jump = True
                    if event.key == pygame.K_p and start_game and player.alive:
                        paused = not paused
                        if paused:
                            pygame.mixer.music.pause()
                        else:
                            pygame.mixer.music.unpause()
                    if event.key == pygame.K_ESCAPE:
                        run = False

                if event.type == pygame.KEYUP:
                    if event.key == pygame.K_a:
                        moving_left = False
                    if event.key == pygame.K_d:
                        moving_right = False
                    if event.key == pygame.K_q:
                        grenade = False
                        grenade_thrown = False

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1 and not paused:  # left mouse button
                        shoot = True

                if event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        shoot = False

            pygame.display.update()

        pygame.quit()
