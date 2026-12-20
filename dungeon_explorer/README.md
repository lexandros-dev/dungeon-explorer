# Dungeon Explorer

Dungeon Explorer is a turn-based 2D tile game written in Python with OpenCV. A wizard, controlled from the keyboard, moves through multiple dungeon levels, collects coins, avoids traps and fights monsters. The project is built as a software-design exercise: an object-oriented tile model, the Observer pattern for input handling, a UML-documented architecture and a pytest suite. A companion NPC driven by a local LLM is planned as the next major feature.

**Core loop:** the game is turn-based. Every action of the player (a step or a throw) is followed by a move of the enemies. The player explores the dungeon level by level, collects coins and potions, avoids traps and skeletons, and fights back with firewalls thrown in eight directions.

**World:** the dungeon consists of several levels connected by stairs. Closed doors lead to small chambers (3x3 up to 6x6 tiles) that hide rewards and dangers. Later additions are keys and locked doors, teleporters and pushable boxes, which turn the levels into small puzzles.

**Goal:** survive, reach the end of the last level and collect as many coins as possible. The player loses when the health drops to zero.

**Long-term vision:** an NPC companion driven by a local LLM that talks to the player and helps in the dungeon, followed by AI-generated quests and dungeon scenarios.

**Scope:** start with a minimalistic dungeon game and grow it step by step along the [roadmap](design/roadmap.md). The structure follows the [Dungeon Explorer tutorial](https://www.academis.eu/dungeon_explorer/), adapted to a turn-based game.

## Roadmap

The backlog of finished, partly done and planned features is kept in [design/roadmap.md](design/roadmap.md).

## Features

- 10x10 tile frame with configurable window size
- Wizard (Hero) movement with `w` / `a` / `s` / `d`
- Multiple dungeon levels connected by stairs (`Stair_Down` / `Stair_Up`)
- Closed doors leading to chambers (3x3 up to 6x6 tiles)
- Tiles: Wall, Door, Trap, Skeleton, Coin, Key, Stairs
- Coloured keys (16 colours per game) that the hero collects; they are shown in the status bar
- Locked chamber doors that open with the key of the same colour (the key is used up); the deeper the level, the more doors are locked, and the key lies in the same or a neighbouring level
- Healing potions (hearts): a defeated monster drops one with a chance of 30 %; stronger monsters drop stronger potions (1 HP white, 2 HP yellow, 3 HP dark blue), healing never exceeds the hero's maximum health
- Tile state updates via the Observer pattern (`UserActionsMonitor` notifies `Tile_State`)
- NPC companion driven by a local LLM *(planned, not yet implemented)*

## Requirements

- Python >= 3.13
- [uv](https://docs.astral.sh/uv/)
- `opencv-python`, `numpy` (installed via `uv sync`)

## Run

From the project folder (the tile images are unpacked automatically from `assets/tiles.zip` on first start):

```bash
uv run python -m dungeon_explorer
```

Set the window size (in pixels) with environment variables:

```bash
FRAME_WIDTH=800 FRAME_HEIGHT=800 uv run python -m dungeon_explorer
```

Default size is 640x640 px.

## Controls

| Key | Action            |
|-----|-------------------|
| `w` | Move up           |
| `a` | Move left         |
| `s` | Move down         |
| `d` | Move right        |
| `q` | Quit the game     |

## Tests

```bash
uv run pytest
```

## Architecture

Classes, relationships, runtime flows and design patterns are described in [design/dungeon_explorer_uml.md](design/dungeon_explorer_uml.md), based on the UML class diagram [design/dungeon_explorer_uml.drawio](design/dungeon_explorer_uml.drawio).

## Project Structure

```
dungeon_explorer/            # project root (pyproject.toml)
├── pyproject.toml
├── src/
│   └── dungeon_explorer/    # Python package
│       ├── __main__.py      # entry point
│       ├── config.py        # frame size from environment variables
│       ├── datatypes.py     # Position, TileType, UserAction, GameStatus
│       ├── game.py          # game loop and rendering
│       ├── observer.py      # Observer / Observable, UserActionsMonitor
│       ├── tiles.py         # tile classes and TileFactory
│       ├── world.py         # levels and chambers
│       ├── assets.py        # unpacks the tile images from the archive
│       └── tiles/           # tile images (unpacked, not in Git)
├── assets/
│   └── tiles.zip            # archive of the tile images
├── tests/                   # pytest suite
├── design/                  # UML class diagram (draw.io, PNG), its description and the roadmap
└── dev/                     # early design notes and drafts
```

## Credits

Tile graphics (archive `assets/tiles.zip`): see `tiles/ART_LICENSE.txt` and `tiles/LICENSE.txt` inside the archive.
