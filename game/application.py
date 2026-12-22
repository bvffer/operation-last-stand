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
from game.levels.loader import load_level_data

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
world_data = load_level_data(level, ROWS, COLS)

world = World()
player, health_bar = world.process_data(world_data)


from game.scenes.gameplay import Game
