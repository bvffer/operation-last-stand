# Operation: Last Stand

A simple 2D side-scrolling shooter built with Python and Pygame.

## Features

- Player and enemy soldiers
- Idle, run, jump, and death animations
- Shooting with ammo and a fire-rate cooldown
- Gravity, jumping, and a basic ground line

## Controls

| Key | Action |
| --- | --- |
| A / D or ← / → | Move left / right |
| W or ↑ | Jump |
| Space | Shoot |
| P | Pause / resume |
| Esc | Quit |

## Run the game

```bash
python -m venv .venv
```

Activate the virtual environment:

```powershell
# Windows
.venv\Scripts\activate
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Install the dependencies and start the game:

```bash
pip install -r requirements.txt
python main.py
```

## Project structure

```text
main.py          Application entry point
game/
  application.py Game controller and gameplay systems
  ui.py          Reusable buttons, fades, and health bar
  __init__.py    Game package
entities/
  environment.py Scrolling terrain sprites
  __init__.py    Entity package
settings.py      Screen size, FPS, and window title
assets/          Sprites, audio, and map files
requirements.txt Python dependencies
```

## Status

This is an early prototype. Enemy AI, health and ammo displays, grenades, pickups, and full levels are not implemented yet.


