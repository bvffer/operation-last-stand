# Operation: Last Stand

A simple 2D side-scrolling shooter built with Python and Pygame.

## Features

- Side-scrolling levels with parallax backgrounds and CSV tile maps
- Player and soldier enemies with idle, run, jump, and death animations
- Mouse-aimed shooting, ammunition, grenades, and explosions
- Health, ammunition, and grenade pickups
- Soldier line-of-sight AI and a patrolling drone
- Pause/resume, start, exit, and restart controls
- Rasterization and geometry algorithms used for traces, visibility, blasts, and drone movement

## Controls

| Key | Action |
| --- | --- |
| A / D | Move left / right |
| W or Space | Jump |
| Left mouse button | Shoot toward the mouse pointer |
| Q | Throw a grenade |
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
  application.py Game setup and shared resources
  levels/
    loader.py    CSV level loading
  rendering/
    background.py Parallax background rendering
  scenes/
    gameplay.py  Main game loop and input handling
  ui.py          Reusable buttons, fades, and health bar
  entities/
    actors.py       Player and enemy classes
    environment.py  Scrolling map sprites
    projectiles.py  Bullets, grenades, and explosions
    world.py        Level parsing and item boxes
settings.py      Legacy configuration module
docs/
  Operation_Last_Stand_Project_Documentation.docx
assets/          Sprites, audio, and map files
requirements.txt Python dependencies
```

The full project report, including the team, design, controls, and setup instructions, is available in [docs/Operation_Last_Stand_Project_Documentation.docx](docs/Operation_Last_Stand_Project_Documentation.docx).

## Status

The project currently contains three playable CSV tile maps and the gameplay systems listed above. Further balancing, testing, and additional content can be added in future iterations.


