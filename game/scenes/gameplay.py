"""Main gameplay scene and event loop."""

import pygame

from game import application as app
from game.rendering.background import draw_background


class Game:
    """Own the interactive game loop."""

    def run(self):

        app.run = True
        while app.run:
            app.clock.tick(app.FPS)

            if not app.start_game:
                app.screen.fill(app.BG)
                if app.start_button.draw(app.screen):
                    app.start_game = True
                    app.start_intro = True
                    app.paused = False
                if app.exit_button.draw(app.screen):
                    app.run = False
            else:
                if app.paused:
                    app.screen_scroll = 0
                draw_background(
                    app.screen,
                    app.bg_scroll,
                    app.SCREEN_HEIGHT,
                    app.BG,
                    app.sky_img,
                    app.mountain_img,
                    app.pine1_img,
                    app.pine2_img,
                )
                app.world.draw()

                if app.health_bar:
                    app.health_bar.draw(app.screen, app.player.health)

                app.draw_text("AMMO: ", app.font, app.WHITE, 10, 35)
                for x in range(app.player.ammo):
                    app.screen.blit(app.bullet_img, (90 + (x * 10), 40))

                app.draw_text("GRENADES: ", app.font, app.WHITE, 10, 60)
                for x in range(app.player.grenades):
                    app.screen.blit(app.grenade_img, (135 + (x * 15), 60))

                if app.start_intro:
                    if app.intro_fade.fade(app.screen, app.SCREEN_WIDTH, app.SCREEN_HEIGHT):
                        app.start_intro = False
                        app.intro_fade.fade_counter = 0

                if app.player.alive:
                    if not app.paused:
                        app.mouse_x, app.mouse_y = app.pygame.mouse.get_pos()
                        aim = (app.mouse_x - app.player.rect.centerx, app.mouse_y - app.player.rect.centery)
                        if app.shoot:
                            app.player.shoot(aim)
                        elif app.grenade and not app.grenade_thrown and app.player.grenades > 0:
                            app.grenade = app.Grenade(
                                app.player.rect.centerx
                                + (0.5 * app.player.rect.size[0] * app.player.direction),
                                app.player.rect.top,
                                app.player.direction,
                            )
                            app.grenade_group.add(app.grenade)
                            app.player.grenades -= 1
                            app.grenade_thrown = True

                        if app.player.in_air:
                            app.player.update_action(2)
                        elif app.moving_left or app.moving_right:
                            app.player.update_action(1)
                        else:
                            app.player.update_action(0)

                        app.screen_scroll, level_complete = app.player.move(app.moving_left, app.moving_right)
                        app.bg_scroll -= app.screen_scroll

                        # face where the mouse aims, otherwise face the walking direction
                        if abs(aim[0]) > 4:
                            app.player.direction = 1 if aim[0] > 0 else -1
                            app.player.flip = aim[0] < 0

                        if level_complete:
                            app.level += 1
                            app.bg_scroll = 0
                            app.world_data = app.reset_level()
                            if app.level <= app.MAX_LEVELS:
                                app.world_data = app.load_level_data(app.level, app.ROWS, app.COLS)
                                app.world = app.World()
                                app.player, app.health_bar = app.world.process_data(app.world_data)
                                app.start_intro = True
                else:
                    app.screen_scroll = 0
                    if app.death_fade.fade(app.screen, app.SCREEN_WIDTH, app.SCREEN_HEIGHT):
                        if app.restart_button.draw(app.screen):
                            app.death_fade.fade_counter = 0
                            app.start_intro = True
                            app.paused = False
                            app.bg_scroll = 0
                            app.world_data = app.reset_level()
                            app.world_data = app.load_level_data(app.level, app.ROWS, app.COLS)
                            app.world = app.World()
                            app.player, app.health_bar = app.world.process_data(app.world_data)

                if not app.paused:
                    app.player.update()
                app.player.draw()

                for enemy in app.enemy_group:
                    if not app.paused:
                        enemy.ai()
                        enemy.update()
                    enemy.draw()

                if not app.paused:
                    app.bullet_group.update()
                    app.drone_group.update()
                    app.grenade_group.update()
                    app.explosion_group.update()
                    app.item_box_group.update()
                    app.decoration_group.update(app.screen_scroll)
                    app.water_group.update(app.screen_scroll)
                    app.exit_group.update(app.screen_scroll)

                app.bullet_group.draw(app.screen)
                for bullet in app.bullet_group:
                    bullet.draw()
                app.drone_group.draw(app.screen)
                app.grenade_group.draw(app.screen)
                for grenade in app.grenade_group:
                    grenade.draw_warning()
                app.explosion_group.draw(app.screen)
                app.item_box_group.draw(app.screen)
                app.decoration_group.draw(app.screen)
                app.water_group.draw(app.screen)
                app.exit_group.draw(app.screen)

                # crosshair: where the player's bullets will fly
                mouse_pos = app.pygame.mouse.get_pos()
                for point in app.midpoint_circle_points(mouse_pos[0], mouse_pos[1], 6):
                    if 0 <= point[0] < app.SCREEN_WIDTH and 0 <= point[1] < app.SCREEN_HEIGHT:
                        app.screen.set_at(point, (255, 235, 170))
                app.screen.set_at(mouse_pos, (255, 235, 170))

                if app.paused:
                    shade = app.pygame.Surface((app.SCREEN_WIDTH, app.SCREEN_HEIGHT), app.pygame.SRCALPHA)
                    shade.fill((0, 0, 0, 150))
                    app.screen.blit(shade, (0, 0))
                    label = app.font.render("PAUSED", True, app.WHITE)
                    hint = app.font.render("Press P to resume", True, app.WHITE)
                    app.screen.blit(
                        label,
                        label.get_rect(center=(app.SCREEN_WIDTH // 2, app.SCREEN_HEIGHT // 2 - 20)),
                    )
                    app.screen.blit(
                        hint,
                        hint.get_rect(center=(app.SCREEN_WIDTH // 2, app.SCREEN_HEIGHT // 2 + 20)),
                    )

            for event in app.pygame.event.get():
                if event.type == app.pygame.QUIT:
                    app.run = False

                if event.type == app.pygame.KEYDOWN:
                    if app.paused and event.key not in (app.pygame.K_p, app.pygame.K_ESCAPE):
                        continue
                    if event.key == app.pygame.K_a:
                        app.moving_left = True
                    if event.key == app.pygame.K_d:
                        app.moving_right = True
                    if event.key == app.pygame.K_q:
                        app.grenade = True
                    if event.key == app.pygame.K_w or event.key == app.pygame.K_SPACE:
                        if app.player.alive:
                            app.player.jump = True
                    if event.key == app.pygame.K_p and app.start_game and app.player.alive:
                        app.paused = not app.paused
                        if app.paused:
                            app.pygame.mixer.music.pause()
                        else:
                            app.pygame.mixer.music.unpause()
                    if event.key == app.pygame.K_ESCAPE:
                        app.run = False

                if event.type == app.pygame.KEYUP:
                    if event.key == app.pygame.K_a:
                        app.moving_left = False
                    if event.key == app.pygame.K_d:
                        app.moving_right = False
                    if event.key == app.pygame.K_q:
                        app.grenade = False
                        app.grenade_thrown = False

                if event.type == app.pygame.MOUSEBUTTONDOWN:
                    if event.button == 1 and not app.paused:  # left mouse button
                        app.shoot = True

                if event.type == app.pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        app.shoot = False

            app.pygame.display.update()

        app.pygame.quit()
