"""Level parsing and collectible item sprites."""

import pygame

from game import application as app


class World:
    def __init__(self):
        self.obstacle_list = []
        self.level_length = 0
        self.drone_spawned = False

    def process_data(self, data):
        self.level_length = len(data[0])
        player = None
        health_bar = None
        for y, row in enumerate(data):
            for x, tile in enumerate(row):
                if tile >= 0:
                    img = app.img_list[tile]
                    img_rect = img.get_rect()
                    img_rect.x = x * app.TILE_SIZE
                    img_rect.y = y * app.TILE_SIZE
                    tile_data = (img, img_rect)
                    if 0 <= tile <= 8:
                        self.obstacle_list.append(tile_data)
                    elif 9 <= tile <= 10:
                        water = app.Water(img, x * app.TILE_SIZE, y * app.TILE_SIZE, app.TILE_SIZE)
                        app.water_group.add(water)
                    elif 11 <= tile <= 14:
                        decoration = app.Decoration(
                            img, x * app.TILE_SIZE, y * app.TILE_SIZE, app.TILE_SIZE
                        )
                        app.decoration_group.add(decoration)
                    elif tile == 15:
                        player = app.Soldier(
                            "player", x * app.TILE_SIZE, y * app.TILE_SIZE, 1.65, 5, 20, 5
                        )
                        health_bar = app.HealthBar(
                            10, 10, player.health, player.max_health
                        )
                    elif tile == 16:
                        enemy = app.Soldier(
                            "enemy", x * app.TILE_SIZE, y * app.TILE_SIZE, 1.65, 2, 20, 0
                        )
                        app.enemy_group.add(enemy)
                        if not self.drone_spawned:
                            # one drone per level, patrolling above the first enemy
                            app.drone_group.add(
                                app.Drone(x * app.TILE_SIZE + app.TILE_SIZE // 2, y * app.TILE_SIZE - 90)
                            )
                            self.drone_spawned = True
                    elif tile == 17:
                        item_box = app.ItemBox("Ammo", x * app.TILE_SIZE, y * app.TILE_SIZE)
                        app.item_box_group.add(item_box)
                    elif tile == 18:
                        item_box = app.ItemBox("Grenade", x * app.TILE_SIZE, y * app.TILE_SIZE)
                        app.item_box_group.add(item_box)
                    elif tile == 19:
                        item_box = app.ItemBox("Health", x * app.TILE_SIZE, y * app.TILE_SIZE)
                        app.item_box_group.add(item_box)
                    elif tile == 20:
                        exit_tile = app.Exit(
                            img, x * app.TILE_SIZE, y * app.TILE_SIZE, app.TILE_SIZE
                        )
                        app.exit_group.add(exit_tile)
        return player, health_bar

    def draw(self):
        for tile in self.obstacle_list:
            tile[1][0] += app.screen_scroll
            app.screen.blit(tile[0], tile[1])



class ItemBox(pygame.sprite.Sprite):
    def __init__(self, item_type, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.item_type = item_type
        self.image = app.item_boxes[self.item_type]
        self.rect = self.image.get_rect()
        self.rect.midtop = (
            x + app.TILE_SIZE // 2,
            y + (app.TILE_SIZE - self.image.get_height()),
        )

    def update(self):
        self.rect.x += app.screen_scroll
        if pygame.sprite.collide_rect(self, app.player):
            if self.item_type == "Health":
                app.player.health += 25
                app.player.health = min(app.player.health, app.player.max_health)
            elif self.item_type == "Ammo":
                app.player.ammo += 15
            elif self.item_type == "Grenade":
                app.player.grenades += 3
            self.kill()
