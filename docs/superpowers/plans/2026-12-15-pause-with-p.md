# Pause with P Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a P-key toggle that freezes all gameplay, dims the screen with a PAUSED overlay, pauses the music, and resumes exactly where it stopped.

**Architecture:** `main.py` is one module-level Pygame loop. A module-level `paused` flag gates the update half of the gameplay branch while the draw half keeps rendering the frozen frame. The same P handler pauses/unpauses the music. A translucent surface drawn at the end of the frame shows the PAUSED state.

**Tech Stack:** Python 3, Pygame 2 (existing `requirements.txt`), no new dependencies.

**Spec:** `docs/superpowers/specs/2026-12-15-pause-design.md`

## Global Constraints

- Everything stays in `main.py`; do not restructure the game loop or add files beyond the README edit.
- Pause is toggled only by `pygame.K_p`, only while `start_game` is true and `player.alive` is true.
- While paused: no player input-driven movement/shooting, no enemy or drone AI, no bullet/grenade/explosion/item-box/decoration/water/exit updates, no animation frame advance, no fuse countdown.
- Drawing continues uninterrupted while paused (background, world, HUD, sprites, crosshair), then a translucent overlay and text are drawn on top.
- Background music pauses on pause and resumes on unpause.
- No automated test harness exists: `main.py` starts its loop at import time, so a unit test cannot import it. Verification is `py_compile` plus the scripted playtest in Task 1, Step 8.

## Review Focus

- **Camera mid-scroll:** pausing while the player is moving must not let `world.draw()` keep shifting tiles by a stale `screen_scroll`; reset it to 0 each paused frame.
- **Rapid toggling:** P P P must leave simulation and music in the same state (one handler toggles both).
- **Wrong screens:** P on the start menu or the death fade must do nothing (guard on `start_game` and `player.alive`).
- **Burning fuse:** a grenade thrown before pausing must not explode while paused (the grenade group does not update).
- **Resume continuity:** unpausing must not replay accumulated ticks, teleport the player, or double-fire a held shot.

## Task 1: Pause toggle, overlay, and README

**Files:**
- Modify: `main.py` (game variables ~line 46; start button ~line 933; gameplay branch ~line 938; player `if` ~line 958; update/draw block ~line 1018; event loop ~line 1059)
- Modify: `README.md` (controls table, line ~19)

**Interfaces:**
- Consumes: module-level `screen`, `SCREEN_WIDTH`, `SCREEN_HEIGHT`, `font`, `WHITE`, `player`, `start_game`, `screen_scroll`, sprite groups.
- Produces: module-level `paused: bool`; no new functions.

- [ ] **Step 1: Add the `paused` flag and reset it on start/restart**

In `main.py`, after:

```python
start_game = False
start_intro = False
```

add:

```python
paused = False
```

In the start-button branch:

```python
        if start_button.draw(screen):
            start_game = True
            start_intro = True
```

add `paused = False` after `start_intro = True`. Do the same in the restart-button branch inside the death handling, after `start_intro = True`.

- [ ] **Step 2: Toggle pause and music from the event loop**

In the `KEYDOWN` handler, immediately before the `K_ESCAPE` test, add:

```python
            if event.key == pygame.K_p and start_game and player.alive:
                paused = not paused
                if paused:
                    pygame.mixer.music.pause()
                else:
                    pygame.mixer.music.unpause()
```

- [ ] **Step 3: Freeze simulation while paused**

At the top of the `else:` gameplay branch (inside `while run`, right after the line `else:` that follows the start-menu branch), add:

```python
        if paused:
            screen_scroll = 0
```

Wrap the player input/movement body in a pause guard: change

```python
        if player.alive:
            mouse_x, mouse_y = pygame.mouse.get_pos()
```

so the whole block from `mouse_x, mouse_y = ...` through the `if level_complete:` body is indented one level under:

```python
        if player.alive:
            if not paused:
```

Leave the `else:` death branch attached to `if player.alive:` — do not merge the conditions.

Change:

```python
        player.update()
        player.draw()
```

to:

```python
        if not paused:
            player.update()
        player.draw()
```

Change the enemy loop to:

```python
        for enemy in enemy_group:
            if not paused:
                enemy.ai()
                enemy.update()
            enemy.draw()
```

Wrap the contiguous group-update calls in one guard, keeping every draw call outside it:

```python
        if not paused:
            bullet_group.update()
            drone_group.update()
            grenade_group.update()
            explosion_group.update()
            item_box_group.update()
            decoration_group.update()
            water_group.update()
            exit_group.update()
```

- [ ] **Step 4: Draw the PAUSED overlay**

At the end of the gameplay branch, after the crosshair code (`screen.set_at(mouse_pos, ...)`), add:

```python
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
```

- [ ] **Step 5: Update the controls table**

In `README.md`, add a row after the Space row:

```markdown
| P | Pause / resume |
```

- [ ] **Step 6: Compile check**

Run: `python -m py_compile main.py`
Expected: exit code 0, no output.

- [ ] **Step 7: Commit**

```bash
git add main.py README.md
git commit -m "feat: pause and resume with P"
```

- [ ] **Step 8: Scripted playtest**

Run `python main.py` in a window and check, in order:

1. Start screen: press P — nothing happens, menu stays interactive.
2. Start the game; while walking right, press P — the frame freezes, dark overlay, `PAUSED`, music stops. Wait 3 seconds; enemies, bullets and grenade fuses have not advanced.
3. Press P — overlay clears, music resumes, enemies/bullets continue from the same positions, and the world has not drifted horizontally.
4. Throw a grenade (Q), press P immediately, wait past the fuse — no explosion until unpaused.
5. Jump, pause in mid-air, unpause — the player lands normally, no teleport.
6. Die (walk into water), let the death fade appear, press P — nothing happens; the restart button is still clickable.
