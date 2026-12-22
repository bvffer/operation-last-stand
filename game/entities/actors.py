"""Player, ground enemies, and drone behavior."""

import math
import os
import random

import pygame

from game import application as app


class Soldier(pygame.sprite.Sprite):
    def __init__(self, char_type, x, y, scale, speed, ammo, grenades):
        pygame.sprite.Sprite.__init__(self)
        self.alive = True
        self.char_type = char_type
        self.speed = speed
        self.ammo = ammo
        self.start_ammo = ammo
        self.shoot_cooldown = 0
        self.grenades = grenades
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

        # ai specific variables
        self.move_counter = 0
        self.idling = False
        self.idle_counter = 0

        # load all images for character
        animation_types = ["Idle", "Run", "Jump", "Death"]
        for animation in animation_types:
            temp_list = []
            num_of_frames = len(os.listdir(f"assets/img/{self.char_type}/{animation}"))
            for i in range(num_of_frames):
                img = pygame.image.load(
                    f"assets/img/{self.char_type}/{animation}/{i}.png"
                ).convert_alpha()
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
        app.screen_scroll = 0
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

        if self.jump and not self.in_air:
            self.vel_y = app.JUMP_VELOCITY
            self.jump = False
            self.in_air = True
            app.jump_fx.play()

        # apply gravity
        self.vel_y += app.GRAVITY
        self.vel_y = min(self.vel_y, 10)
        dy += self.vel_y

        # check collision with tiles
        for tile in app.world.obstacle_list:
            # horizontal collision
            if tile[1].colliderect(
                self.rect.x + dx, self.rect.y, self.width, self.height
            ):
                dx = 0
                if self.char_type == "enemy":
                    self.direction *= -1
                    self.move_counter = 0

            # vertical collision
            if tile[1].colliderect(
                self.rect.x, self.rect.y + dy, self.width, self.height
            ):
                if self.vel_y < 0:
                    self.vel_y = 0
                    dy = tile[1].bottom - self.rect.top
                elif self.vel_y >= 0:
                    self.vel_y = 0
                    self.in_air = False
                    dy = tile[1].top - self.rect.bottom

        # check collision with water
        if pygame.sprite.spritecollide(self, app.water_group, False):
            self.health = 0

        # check collision with exit
        level_complete = False
        if pygame.sprite.spritecollide(self, app.exit_group, False):
            level_complete = True

        # check if fallen off map
        if self.rect.bottom > app.SCREEN_HEIGHT:
            self.health = 0

        # check screen edges for player
        if self.char_type == "player":
            if self.rect.left + dx < 0 or self.rect.right + dx > app.SCREEN_WIDTH:
                dx = 0

        self.rect.x += dx
        self.rect.y += dy

        # update scroll based on player position
        if self.char_type == "player":
            if (
                self.rect.right > app.SCREEN_WIDTH - app.SCROLL_THRESH
                and app.bg_scroll < (app.world.level_length * app.TILE_SIZE) - app.SCREEN_WIDTH
            ) or (self.rect.left < app.SCROLL_THRESH and app.bg_scroll > abs(dx)):
                self.rect.x -= dx
                app.screen_scroll = -dx

        return app.screen_scroll, level_complete

    def shoot(self, aim=None):
        if self.shoot_cooldown == 0 and self.ammo > 0:
            self.shoot_cooldown = 20
            # aim is the unit fire direction; enemies keep firing straight ahead
            if aim is None or math.hypot(*aim) < 1:
                aim = (float(self.direction), 0.0)
            length = math.hypot(*aim)
            aim = (aim[0] / length, aim[1] / length)
            spawn_x = self.rect.centerx + aim[0] * 24
            spawn_y = self.rect.centery + aim[1] * 24
            bullet = app.Bullet(
                spawn_x,
                spawn_y,
                aim[0],
                aim[1],
                "player" if self.char_type == "player" else "enemy",
            )
            app.bullet_group.add(bullet)
            self.ammo -= 1
            app.shot_fx.play()

    def ai(self):
        if self.alive and app.player.alive:
            if not self.idling and random.randint(1, 200) == 1:
                self.update_action(0)
                self.idling = True
                self.idle_counter = 50

            enemy_center = (int(self.rect.centerx), int(self.rect.centery))
            player_center = (int(app.player.rect.centerx), int(app.player.rect.centery))
            in_range = (
                abs(enemy_center[0] - player_center[0]) <= app.LINE_OF_SIGHT_RANGE
                and abs(enemy_center[1] - player_center[1]) <= 170
            )
            # Bresenham: a wall between the two centres blocks the shot
            can_see = in_range and not app.line_blocked(
                app.bresenham_line(*enemy_center, *player_center), app.world.obstacle_list
            )

            if can_see:
                self.update_action(0)
                # face the player so the shot travels toward them
                if player_center[0] < enemy_center[0]:
                    self.direction = -1
                    self.flip = True
                else:
                    self.direction = 1
                    self.flip = False
                self.shoot()
            else:
                if not self.idling:
                    ai_moving_right = self.direction == 1
                    ai_moving_left = not ai_moving_right
                    self.move(ai_moving_left, ai_moving_right)
                    self.update_action(1)
                    self.move_counter += 1

                    if self.move_counter > app.TILE_SIZE:
                        self.direction *= -1
                        self.flip = self.direction == -1
                        self.move_counter *= -1
                else:
                    self.idle_counter -= 1
                    if self.idle_counter <= 0:
                        self.idling = False

        self.rect.x += app.screen_scroll

    def update_animation(self):
        self.image = self.animation_list[self.action][self.frame_index]
        if pygame.time.get_ticks() - self.update_time > app.ANIMATION_COOLDOWN:
            self.update_time = pygame.time.get_ticks()
            self.frame_index += 1

        if self.frame_index >= len(self.animation_list[self.action]):
            if self.action == 3:
                self.frame_index = len(self.animation_list[self.action]) - 1
            else:
                self.frame_index = 0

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

    def draw(self):
        app.screen.blit(pygame.transform.flip(self.image, self.flip, False), self.rect)



class Drone(pygame.sprite.Sprite):
    """Flying enemy: cubic Bezier flight path, matrix-rotated cannon."""

    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface((44, 28), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, (35, 45, 60), (2, 4, 40, 20))
        pygame.draw.ellipse(self.image, (70, 95, 120), (10, 7, 24, 12))
        pygame.draw.circle(self.image, (40, 220, 230), (33, 14), 6)
        pygame.draw.line(self.image, (150, 170, 190), (14, 6), (5, 2), 2)
        pygame.draw.line(self.image, (150, 170, 190), (14, 22), (5, 26), 2)
        self.rect = self.image.get_rect(center=(x, y))
        # control points of the flight curve, in app.screen coordinates
        self.control_points = (
            (x - 120, y + 40),
            (x - 40, y - 70),
            (x + 40, y - 70),
            (x + 120, y + 40),
        )
        self.t = 0.0
        self.health = 50
        self.max_health = 50
        self.alive = True
        self.angle = 0.0
        self.shoot_cooldown = 90
        self.cannon_shape = ((-6, -5), (26, -4), (32, 0), (26, 4), (-6, 5))

    def ai(self):
        """Movement and aiming live in update(); kept for the enemy loop."""

    def weapon_geometry(self):
        """Rotate the cannon about the drone centre with a 3x3 matrix."""
        pivot = (float(self.rect.centerx), float(self.rect.centery))
        matrix = app.multiply(
            app.translation(pivot[0], pivot[1]), app.rotation(self.angle)
        )
        vertices = [
            app.transform_point(matrix, point) for point in self.cannon_shape
        ]
        muzzle = app.transform_point(matrix, (32, 0))
        return vertices, muzzle

    def update(self):
        if not self.alive:
            return

        # follow the world scroll so the curve stays over the same ground
        if app.screen_scroll:
            self.control_points = tuple(
                (px + app.screen_scroll, py) for px, py in self.control_points
            )

        # ping-pong along the Bezier curve
        self.t += 0.004
        if self.t > 1.0:
            self.t = 2.0 - self.t
        position = app.cubic_bezier(*self.control_points, self.t)
        self.rect.center = (int(position[0]), int(position[1]))

        dx = app.player.rect.centerx - self.rect.centerx
        dy = app.player.rect.centery - self.rect.centery
        self.angle = -math.degrees(math.atan2(dy, dx))
        vertices, muzzle = self.weapon_geometry()
        pygame.draw.polygon(app.screen, (55, 70, 90), vertices)
        pygame.draw.polygon(app.screen, (125, 155, 180), vertices, 2)

        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        elif app.player.alive and abs(dx) < 450 and abs(dy) < 220:
            self.shoot_cooldown = 70
            app.bullet_group.add(
                app.Bullet(
                    muzzle[0],
                    muzzle[1],
                    1.0 if dx > 0 else -1.0,
                    0.0,
                    "enemy",
                )
            )
            app.shot_fx.play()

        if self.health <= 0:
            self.alive = False
            app.explosion_group.add(app.Explosion(self.rect.centerx, self.rect.centery, 0.5))
            self.kill()

    def draw(self):
        app.screen.blit(self.image, self.rect)
