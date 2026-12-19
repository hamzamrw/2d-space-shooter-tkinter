# Vesmírna Strieľačka

A small 2D space shooter built with Python, Tkinter, and Pillow. Fight through five levels of increasingly difficult enemy formations, avoid incoming fire, and aim for a high score.

![Gameplay screenshot](screenshots/readme_gameplay.png)

## Features

- Five levels with Scout, Frigate, and Battlecruiser enemies
- Animated ships, projectiles, and destruction effects
- Mouse-controlled movement and keyboard shooting
- Pause and resume gameplay
- Run history, lifetime statistics, and best-record tracking

## Requirements

- Python 3.12 or newer
- Tkinter, available with your Python installation (some Linux distributions package it separately)
- Dependencies listed in `requirements.txt`

## Setup and Run

Clone or download the repository, then open a terminal in the project directory.

### Linux and macOS

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python program.py
```

If Tkinter is unavailable, install it using your operating system's package manager. It is not installed from `requirements.txt`.

### Windows

```powershell
py -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python program.py
```

## Controls

- Move: drag the mouse with the left button held
- Shoot: hold Space
- Pause or resume: Esc

## Screenshots

![Paused game with run statistics](screenshots/readme_pause.png)

![Game-over screen with run summary](screenshots/readme_game_over.png)

## Saved Data

Game statistics are stored in `game_log/data.json`, and recent run summaries are appended to `game_log/saves.txt`. The project includes initial versions of both files.

## Project Structure

- `program.py` - game window, levels, gameplay loop, and interface
- `hrac.py` - player ship and player behavior
- `nepriatel.py` - enemy ship behavior
- `strely.py` - player and enemy projectiles
- `pomocky.py` - shared image and UI helpers
- `spravca_dat.py` - statistics persistence
- `obrazky/` and `lode_obrazky/` - game images and sprite sheets
