"""Bullets, grenades, and their explosion effects."""

import math

import pygame

from game import application as app


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, dx, dy, owner="player"):
        pygame.sprite.Sprite.__init__(self)
        self.speed = 10
        # dx, dy is a unit direction: the player aims it, enemies fire (1, 0)
        self.vx = dx * self.speed
        self.vy = dy * self.speed
        self.owner = owner
        self.angle = -math.degrees(math.atan2(dy, dx))
        self.image = pygame.transform.rotate(app.bullet_img, self.angle)
        self.rect = self.image.get_rect(center=(x, y))
        self.previous_center = self.rect.center
        self.tracer_points = app.dda_line(
            int(x), int(y), int(x + dx * 24), int(y + dy * 24)
        )

    def update(self):
        self.previous_center = self.rect.center
        self.rect.x += self.vx + app.screen_scroll
        self.rect.y += self.vy
        if (
            self.rect.right < 0
            or self.rect.left > app.SCREEN_WIDTH
            or self.rect.bottom < 0
            or self.rect.top > app.SCREEN_HEIGHT
        ):
            self.kill()
            return

        # DDA: every pixel the bullet passed through since the last frame
        self.tracer_points = app.dda_line(
            self.previous_center[0],
            self.previous_center[1],
            self.rect.centerx,
            self.rect.centery,
        )

        for _, tile_rect in app.world.obstacle_list:
            if tile_rect.colliderect(self.rect) or any(
                tile_rect.collidepoint(point) for point in self.tracer_points
            ):
                self.kill()
                return

        if self.owner == "player":
            for enemy in list(app.enemy_group) + list(app.drone_group):
                if self.rect.colliderect(enemy.rect) and enemy.alive:
                    enemy.health -= 25
                    self.kill()
                    return
        elif app.player.alive and self.rect.colliderect(app.player.rect):
            app.player.health -= 5
            self.kill()

    def draw(self):
        if len(self.tracer_points) > 1:
            pygame.draw.lines(app.screen, (255, 205, 90), False, self.tracer_points)



class Grenade(pygame.sprite.Sprite):
    def __init__(self, x, y, direction):
        pygame.sprite.Sprite.__init__(self)
        self.timer = 100
        self.vel_y = app.JUMP_VELOCITY
        self.speed = 7
        self.image = app.grenade_img
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.direction = direction

    def update(self):
        self.vel_y += app.GRAVITY
        dx = self.direction * self.speed
        dy = self.vel_y

        for tile in app.world.obstacle_list:
            if tile[1].colliderect(
                self.rect.x + dx, self.rect.y, self.rect.width, self.rect.height
            ):
                self.direction *= -1
                dx = self.direction * self.speed

            if tile[1].colliderect(
                self.rect.x, self.rect.y + dy, self.rect.width, self.rect.height
            ):
                self.speed = 0
                if self.vel_y < 0:
                    self.vel_y = 0
                    dy = tile[1].bottom - self.rect.top
                elif self.vel_y >= 0:
                    self.vel_y = 0
                    dy = tile[1].top - self.rect.bottom

        self.rect.x += dx + app.screen_scroll
        self.rect.y += dy

        self.timer -= 1
        if self.timer <= 0:
            self.kill()
            app.grenade_fx.play()
            explosion = app.Explosion(self.rect.x, self.rect.y, 0.5)
            app.explosion_group.add(explosion)

            # midpoint-circle blast: distance test matches the ring drawn below
            if app.point_in_circle(
                app.player.rect.centerx,
                app.player.rect.centery,
                self.rect.centerx,
                self.rect.centery,
                app.BLAST_RADIUS,
            ):
                app.player.health -= 50

            for target in list(app.enemy_group) + list(app.drone_group):
                if app.point_in_circle(
                    target.rect.centerx,
                    target.rect.centery,
                    self.rect.centerx,
                    self.rect.centery,
                    app.BLAST_RADIUS,
                ):
                    target.health -= 50

    def draw_warning(self):
        """Draw the blast ring from midpoint-circle pixels while the fuse burns."""
        if not 0 < self.timer <= 30:
            return
        for x, y in app.midpoint_circle_points(
            self.rect.centerx, self.rect.centery, app.BLAST_RADIUS
        ):
            pygame.draw.rect(app.screen, (255, 120, 60), (x - 1, y - 1, 2, 2))



class Explosion(pygame.sprite.Sprite):
    def __init__(self, x, y, scale):
        pygame.sprite.Sprite.__init__(self)
        self.images = []
        for num in range(1, 6):
            img = pygame.image.load(
                f"assets/img/explosion/exp{num}.png"
            ).convert_alpha()
            img = pygame.transform.scale(
                img,
                (int(img.get_width() * scale), int(img.get_height() * scale)),
            )
            self.images.append(img)
        self.frame_index = 0
        self.image = self.images[self.frame_index]
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.counter = 0

    def update(self):
        self.rect.x += app.screen_scroll
        self.counter += 1
        if self.counter >= app.EXPLOSION_SPEED:
            self.counter = 0
            self.frame_index += 1
            if self.frame_index >= len(self.images):
                self.kill()
            else:
                self.image = self.images[self.frame_index]
