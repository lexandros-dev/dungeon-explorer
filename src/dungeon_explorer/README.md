# Dungeon Explorer

A 2D tile game where a wizard, steered with WASD, collects coins and avoids traps and skeletons while moving between dungeon levels, with the help of an NPC character controlled by a local LLM.

## Features

- 10x10 tile frame with configurable window size
- Wizard (Hero) movement with `w` / `a` / `s` / `d`
- Multiple dungeon levels connected by stairs (`Stair_Down` / `Stair_Up`)
- Closed doors leading to chambers (3x3 up to 6x6 tiles)
- Tiles: Wall, Door, Trap, Skeleton, Coin, Stairs
- Tile state updates via the Observer pattern (`UserActionsMonitor` notifies `Tile_State`)
- NPC companion driven by a local LLM *(planned, not yet implemented)*

## Requirements

- Python >= 3.13
- [uv](https://docs.astral.sh/uv/)
- `opencv-python`, `numpy` (installed via `uv sync`)

## Run

From the `src` folder:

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
uv run pytest dungeon_explorer/tests
```

## Architecture

Classes, relationships, runtime flows and design patterns are described in [design/dungeon_explorer_uml.md](design/dungeon_explorer_uml.md), based on the UML class diagram [design/dungeon_explorer_uml.drawio](design/dungeon_explorer_uml.drawio).

## Project Structure

```
dungeon_explorer/
├── __main__.py     # entry point
├── config.py       # frame size from environment variables
├── datatypes.py    # Position, TileType, UserAction, GameStatus
├── game.py         # game loop and rendering
├── observer.py     # Observer / Observable, UserActionsMonitor
├── world.py        # levels and chambers
├── tiles/          # tile images
├── tests/          # pytest suite
├── design/         # UML class diagram (draw.io, PNG) and its description
└── dev/            # early design notes and drafts
```

## Credits

Tile graphics: see [tiles/ART_LICENSE.txt](tiles/ART_LICENSE.txt) and [tiles/LICENSE.txt](tiles/LICENSE.txt).
