# Dungeon Explorer

Turn-based 2D tile game (Python 3.13, OpenCV, uv). A software-design exercise: OO tile model, Observer
pattern, UML-documented architecture, pytest. Long-term goal: an NPC companion driven by a local LLM.
Not goals: real-time/smooth movement (DE-17 dropped), new dependencies without asking.

## Design principle
`Game.handle_key` is a discrete, deterministic API (injectable `rng` / `layouts`). Integration tests (DE-39),
an RL agent (DE-50) and the LLM NPC (DE-51) build on it. Never add global randomness, wall-clock logic or
window dependencies to game rules.

## Map
- `observer.py` input -> tile state updates · `tiles.py` Tile classes + `TileFactory` · `world.py` Frame,
  Chamber, Dungeon, `LevelFactory` · `game.py` loop, rendering, `GameContext`, `handle_key` ·
  `config.py`, `datatypes.py`, `assets.py`.
- Tile catalogue (what exists, what it does, layout characters, images): `design/tiles.md`. Read it before
  adding or changing tiles and when a requirement touches tiles. Keep it in sync (a test enforces it).
- Architecture: `design/dungeon_explorer_uml.md` (read only the relevant section).

## Checks
Ruff (format + lint) and the full pytest run happen automatically via hooks; do not run them yourself before
finishing and fix whatever the Stop hook reports. For targeted runs while debugging:
`unset VIRTUAL_ENV; uv run pytest -q -x tests/test_x.py -k name`

## Workflow
- Unit of work = backlog ID DE-xx. Read only its row: `grep DE-21 design/roadmap.md` (never the whole file).
- Skills: `/backlog DE-xx` implements an item, `/new-tile` adds a tile, `/cov` shows coverage gaps.
- Tests first, in `tests/test_<feature>.py`; reuse `tests/helpers.py` (`layout(...)`) and the `make_game` /
  `press` fixtures; seed the rng.
- Done = tests + ruff green, roadmap status, README feature list, `design/tiles.md` and UML updated where affected.
- Do not mix refactoring (DE-29, DE-30) with features. If a requirement is ambiguous or conflicts with the
  roadmap, ask instead of guessing.
- Commits: `DE-xx short description`.
- Language: conversation in German; README, roadmap and design docs in English; code comments and
  docstrings in German (existing convention in `src/` and `tests/`).
- Never read `*.png`, `assets/`, `uv.lock`, `*.drawio` (large, no value); use `design/tiles.md` instead.
- Choosing an image for a new tile: pick candidates only from `design/tiles.md` (it describes what each image shows;
  file names alone can mislead). Propose 2-3 candidates and let the user confirm the look; add images you use to the tables there.
