"""Operation: Last Stand - simple tutorial-style shooter."""

import os

import pygame

from settings import FPS, SCREEN_HEIGHT, SCREEN_WIDTH, WINDOW_TITLE

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption(WINDOW_TITLE)
clock = pygame.time.Clock()

# Game variables
GRAVITY = 0.75
FLOOR = 500
ANIMATION_COOLDOWN = 100
BG = (144, 201, 120)
RED = (255, 0, 0)

# Player action variables
moving_left = False
moving_right = False
shoot = False

# Load images
bullet_img = pygame.image.load("assets/img/icons/bullet.png").convert_alpha()


def draw_bg():
    screen.fill(BG)
    pygame.draw.line(screen, RED, (0, FLOOR), (SCREEN_WIDTH, FLOOR))


class Soldier(pygame.sprite.Sprite):
    """A player or enemy soldier with movement and animation."""

    def __init__(self, char_type, x, y, scale, speed, ammo):
        super().__init__()
        self.alive = True
        self.char_type = char_type
        self.speed = speed
        self.ammo = ammo
        self.start_ammo = ammo
        self.shoot_cooldown = 0
        self.health = 100
        self.max_health = self.health
        self.direction = 1
        self.vel_y = 0
        self.jump = False
        self.in_air = True
        self.flip = False
        self.animation_list = []
        self.frame_index = 0
        self.action = 0
        self.update_time = pygame.time.get_ticks()

        # Load all animations: 0 = idle, 1 = run, 2 = jump, 3 = death
        animation_types = ["Idle", "Run", "Jump", "Death"]
        for animation in animation_types:
            temp_list = []
            folder = f"assets/img/{self.char_type}/{animation}"
            for i in range(len(os.listdir(folder))):
                img = pygame.image.load(f"{folder}/{i}.png").convert_alpha()
                img = pygame.transform.scale(
                    img,
                    (int(img.get_width() * scale), int(img.get_height() * scale)),
                )
                temp_list.append(img)
            self.animation_list.append(temp_list)

        self.image = self.animation_list[self.action][self.frame_index]
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.width = self.image.get_width()
        self.height = self.image.get_height()

    def update(self):
        self.update_animation()
        self.check_alive()
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

    def move(self, moving_left, moving_right):
        dx = 0
        dy = 0

        if moving_left:
            dx = -self.speed
            self.flip = True
            self.direction = -1
        if moving_right:
            dx = self.speed
            self.flip = False
            self.direction = 1

        # Jump and gravity
        if self.jump and not self.in_air:
            self.vel_y = -11
            self.jump = False
            self.in_air = True

        self.vel_y += GRAVITY
        self.vel_y = min(self.vel_y, 10)
        dy += self.vel_y

        # Land on the floor
        if self.rect.bottom + dy > FLOOR:
            dy = FLOOR - self.rect.bottom
            self.in_air = False

        self.rect.x += dx
        self.rect.y += dy

    def update_animation(self):
        if pygame.time.get_ticks() - self.update_time > ANIMATION_COOLDOWN:
            self.update_time = pygame.time.get_ticks()
            self.frame_index += 1

        if self.frame_index >= len(self.animation_list[self.action]):
            if self.action == 3:
                self.frame_index = len(self.animation_list[self.action]) - 1
            else:
                self.frame_index = 0

        self.image = self.animation_list[self.action][self.frame_index]

    def update_action(self, new_action):
        if new_action != self.action:
            self.action = new_action
            self.frame_index = 0
            self.update_time = pygame.time.get_ticks()

    def check_alive(self):
        if self.health <= 0:
            self.health = 0
            self.speed = 0
            self.alive = False
            self.update_action(3)

    def shoot(self):
        if self.shoot_cooldown == 0 and self.ammo > 0:
            self.shoot_cooldown = 20
            self.ammo -= 1
            bullet = Bullet(
                self.rect.centerx + (0.75 * self.rect.size[0] * self.direction),
                self.rect.centery,
                self.direction,
            )
            bullet_group.add(bullet)

    def draw(self):
        screen.blit(pygame.transform.flip(self.image, self.flip, False), self.rect)


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, direction):
        super().__init__()
        self.speed = 10
        self.image = bullet_img
        self.rect = self.image.get_rect(center=(x, y))
        self.direction = direction

    def update(self):
        self.rect.x += self.speed * self.direction

        if self.rect.right < 0 or self.rect.left > SCREEN_WIDTH:
            self.kill()

        if self.rect.colliderect(player.rect) and player.alive:
            player.health -= 5
            self.kill()
            return

        if self.rect.colliderect(enemy.rect) and enemy.alive:
            enemy.health -= 25
            self.kill()


bullet_group = pygame.sprite.Group()

player = Soldier("player", 200, 400, 3, 5, 20)
enemy = Soldier("enemy", 700, 400, 3, 5, 20)
enemy.rect.bottom = FLOOR

run = True
while run:
    clock.tick(FPS)
    draw_bg()

    if player.alive:
        if shoot:
            player.shoot()

        # 2 = jump, 1 = run, 0 = idle
        if player.in_air:
            player.update_action(2)
        elif moving_left or moving_right:
            player.update_action(1)
        else:
            player.update_action(0)

        player.move(moving_left, moving_right)

    player.update()
    player.draw()
    enemy.update()
    enemy.draw()
    bullet_group.update()
    bullet_group.draw(screen)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_a, pygame.K_LEFT):
                moving_left = True
            if event.key in (pygame.K_d, pygame.K_RIGHT):
                moving_right = True
            if event.key in (pygame.K_w, pygame.K_UP) and player.alive:
                player.jump = True
            if event.key == pygame.K_SPACE:
                shoot = True
            if event.key == pygame.K_ESCAPE:
                run = False

        if event.type == pygame.KEYUP:
            if event.key in (pygame.K_a, pygame.K_LEFT):
                moving_left = False
            if event.key in (pygame.K_d, pygame.K_RIGHT):
                moving_right = False
            if event.key == pygame.K_SPACE:
                shoot = False

    pygame.display.update()

pygame.quit()
