# Pause with P — design

**Intent:** Let the player stop and resume the game at will with a single key, without leaving the run.

**Why:** There is no pause today; the only way out mid-run is Esc, which quits. A one-key toggle is the smallest useful form of that control.

**Goals**

- `P` toggles pause during gameplay.
- While paused, all gameplay simulation stops: player input/movement/shooting, enemies, drones, bullets, grenades, fuse timers, explosions, and animation frames.
- The last rendered frame stays visible, dimmed, with `PAUSED` and `Press P to resume`.
- Background music pauses and resumes from the same point.

**Non-goals**

- No pause menu, restart-from-pause, or settings.
- No pause during the start menu, death fade, or level transition.
- No key rebinding.

**Anti-goals**

- Do not let enemies, bullets, or fuse timers advance while paused.
- Do not reset or restart the level on pause.

**Constraints**

- Single-file Pygame loop in `main.py`; updates and drawing are interleaved there.
- Sprites draw themselves to the module-level `screen` surface; the game has no tests or separate game-state object.

**Approaches considered**

1. **Freeze updates, keep drawing, overlay `PAUSED`** (chosen) — guard the update block with a `paused` flag, re-render the frozen frame each tick, and draw a translucent overlay plus text. Small, localized, nothing else changes.
2. Pause menu with Resume / Restart / Quit buttons using the existing `Button` class — more clicks and more coupling to start/death screens than the request calls for. Rejected.

**Design (chosen, approved)**

- Module-level `paused` flag, default `False`, reset when the player starts or restarts a level and when a new level loads.
- In the main event loop, `P` toggles `paused` only while `start_game` is true and the player is alive; toggling also calls `pygame.mixer.music.pause()` / `unpause()`.
- In the gameplay branch, the player input/shoot/grenade block and every update call run only when not paused. Drawing, HUD, crosshair, and the intro fade continue so the frozen frame is still shown.
- When paused, draw a semi-transparent dark overlay over the whole screen, plus `PAUSED` centred and `Press P to resume` beneath it.
- README controls table gains a `P` row: "Pause / resume".

**Left to the builder**

- Exact overlay opacity, font sizes, and text placement.
- Whether the crosshair is drawn while paused (builder's call: keep it, dimmed by the overlay).
