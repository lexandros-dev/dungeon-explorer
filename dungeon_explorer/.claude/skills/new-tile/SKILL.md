---
name: new-tile
description: Checklist for adding a new tile type (class, factory, layout character, image, tests, docs).
disable-model-invocation: true
argument-hint: <tile name and behaviour>
---

Add a new tile: $ARGUMENTS

1. Read `design/tiles.md`: does a similar tile exist or an unused image fit (section "Images that are not used yet" describes what each image shows)?
   Propose 2-3 image candidates with their descriptions and let the user confirm; do not choose by file name alone and do not try to read PNGs.
2. `datatypes.py`: new `TileType` member (and `TileStatus` if needed).
3. `tiles.py`: subclass of `Tile` (or `Creature`) with `tile_type`, `image_name`, `is_passable()`, `interact()`;
   register it in `TileFactory` (`_TYPES` or a special case when it needs parameters).
4. `world.py`: layout character in `LAYOUT_CHARS`; `game.py`: add the image to `REQUIRED_IMAGES`.
5. Tests in `tests/test_<tile>.py`, using `layout(...)` and `make_game`.
6. Docs: row in `design/tiles.md` (with description), README features, roadmap status, UML class diagram if the structure changes.
