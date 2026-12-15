### Game idea
In the game the player moves a graphical icon (a wizard) through a tile-based dungeon using the keyboard.

**Core loop:** the game is turn-based. Every action of the player (a step or a throw) is followed by a move of the enemies. The player explores the dungeon level by level, collects coins and potions, avoids traps and skeletons, and fights back with firewalls thrown in eight directions.

**World:** the dungeon consists of several levels connected by stairs. Closed doors lead to small chambers (3x3 up to 6x6 tiles) that hide rewards and dangers. Later additions are keys and locked doors, teleporters and pushable boxes, which turn the levels into small puzzles.

**Goal:** survive, reach the end of the last level and collect as many coins as possible. The player loses when the health drops to zero.

**Long-term vision:** an NPC companion driven by a local LLM that talks to the player and helps in the dungeon, followed by AI-generated quests and dungeon scenarios.

**Scope:** start with a minimalistic dungeon game and grow it step by step along the backlog below. The structure follows the [Dungeon Explorer tutorial](https://www.academis.eu/dungeon_explorer/), adapted to a turn-based game.



#### Backlog

Legend: ✅ done · 🟡 partly done · ⬜ open · ➖ dropped

| ID | Item | Short description | Tutorial chapter | Status |
|----|------|-------------------|------------------|--------|
| DE-01 | Environment and dependencies | uv, Python >= 3.13, OpenCV, NumPy, pytest. | Installation | ✅ |
| DE-02 | Project structure and assets | Package layout, `tiles/` with licences. | Installation | ✅ |
| DE-03 | Game loop | `Game.run` and `GameWindow` on OpenCV. | The Prototype | ✅ |
| DE-04 | Tile map and floor | `Frame` 10x10 with configurable window size. | Draw the Floor | ✅ |
| DE-05 | Hero and keyboard input | `Hero`, keys `w a s d`, `q`. | The Prototype | ✅ |
| DE-06 | Wall collision | `is_passable` check. | Stop at Walls | ✅ |
| DE-07 | Exit stairs | `StairUp` / `StairDown`. | Exit Stairs | ✅ |
| DE-08 | Coins and score | `Coin`, `Hero.coins`, HUD. | Collect Coins | ✅ |
| DE-09 | Health and damage | `Creature.take_damage`; game over on death. | Health | ✅ |
| DE-10 | Traps | `Trap` tile. | Traps | ✅ |
| DE-11 | Chambers | Rooms 3x3 to 6x6 behind doors (replaces secret door). | Secret door | ✅ |
| DE-12 | Firewalls | Projectile attack in 8 directions (`FirewallFlight`). | Fireballs | ✅ |
| DE-13 | Skeletons | Enemy that moves toward the hero and deals damage. | Skeletons | ✅ |
| DE-14 | Multiple levels | `Dungeon`, `LevelFactory`, level transitions. | Multiple Levels | ✅ |
| DE-15 | Architecture and unit tests | Observer, `TileFactory`, `GameContext`, ~35 tests. | (not in tutorial) | ✅ |
| DE-16 | Basic level generator | Random layout with connectivity check. | Recap: A simple level generator | ✅ |
| DE-17 | Smooth movement | Dropped: the game is turn-based on a tile grid. | Smooth Movement | ➖ |
| DE-18 | Commit untracked files | Add `.gitignore`, `README.md`, `pyproject.toml`, `uv.lock`, `tests/` to Git; verify the GitHub remote is pushed. | Set up a GitHub Repository | 🟡 |
| DE-19 | Keys | Collectible key tile (`key.png`) that the hero carries in its inventory. | Keys | ⬜ |
| DE-20 | Locked doors | Doors that open only with a key; consume the key. | Unlock Doors | ⬜ |
| DE-21 | Teleporters | Tile that moves the hero to its paired teleporter (`teleporter.png`). | Teleporters | ⬜ |
| DE-22 | Victory condition | Add `GameStatus.WON`, a goal on the last level and a win screen. | (not in tutorial) | ⬜ |
| DE-23 | Pushable boxes | Movable obstacle the hero pushes; blocked by walls and other tiles. | Pushable Boxes | ⬜ |
| DE-24 | Puzzle level | One level that needs keys, teleporters or boxes to finish. | (combines DE-19..23) | ⬜ |
| DE-25 | Stats across levels test | Test that HP, coins and firewalls carry over on level change. | Multiple Levels | 🟡 |
| DE-26 | Switch (optional) | Tile that toggles a door or wall elsewhere. | Switch | ⬜ |
| DE-27 | Healing potion (optional) | Potion variant that restores HP (today potions only give firewalls). | Healing Potion | 🟡 |
| DE-28 | More monsters (optional) | Extra enemy classes (bat, rat, slime, snake, spider, dragon; images exist). | More Monsters | 🟡 |
| DE-29 | Refactor: lookup tables | Replace conditionals in `Hero.on_user_action`, `Skeleton.on_user_action`, `LevelFactory._random_level` with tables. | Code cleanup: Lookup Table | 🟡 |
| DE-30 | Refactor: split large code | Split `tiles.py` (479 lines) and `world.py` (458 lines); extract `GameWindow` into `render.py` so rendering does not read hero internals. | Code Cleanup: Split a Function | 🟡 |
| DE-31 | Lint and coverage setup | Ruff config and a coverage target in `pyproject.toml`. | (not in tutorial) | ⬜ |
| DE-32 | Title screen | Main menu / title screen before the game starts. | Title Screen | ⬜ |
| DE-33 | Music and sound | Background music and sound effects. | Music | ⬜ |
| DE-34 | HUD improvements | Icons (`heart.png`, `coin.png`) and a message log instead of the text bar. | (not in tutorial) | 🟡 |
| DE-35 | Explosions | Explosion animation when a firewall hits (`explosion_pixelfied.png`, `tiles/animation/`). | Explosions | ⬜ |
| DE-36 | Special effects and animations | Further effects, character and environment animation (`Creature.flash` exists). | Special Effects | 🟡 |
| DE-37 | Difficulty balancing | Tune enemy count, damage and item frequency. | (not in tutorial) | ⬜ |
| DE-38 | Save and load | Serialize levels, chambers, tiles and hero; restore progress. | Save and Load the Game | ⬜ |
| DE-39 | Integration tests | Scripted playthrough via `Game.handle_key` with injected `rng` / `layouts`; regression tests. | (not in tutorial) | ⬜ |
| DE-40 | Performance | Cache the static background instead of re-blitting every tile each frame. | (not in tutorial) | ⬜ |
| DE-41 | README update | Document keys, firewalls, chambers; fix the `dev/` folder and LLM NPC mentions; add screenshot. | (not in tutorial) | 🟡 |
| DE-42 | Gameplay video | Record a demo for the README. | Write a Video | ⬜ |
| DE-43 | Standalone executable | Build with e.g. PyInstaller; bundle `tiles/`. | Build an Executable | ⬜ |
| DE-44 | CI and release | GitHub Actions for pytest + ruff and build; publish the first release. | (not in tutorial) | ⬜ |
| DE-45 | Procedural levels | Extend `LevelFactory._random_level` (rooms, corridors, difficulty). | Recap: Random Level Generator | 🟡 |
| DE-46 | Advanced inventory | Items such as armor, sword, ring, scroll (images exist). | Recap: Items | ⬜ |
| DE-47 | A* enemy pathfinding | Replace the greedy distance-to-hero movement. | (not in tutorial) | ⬜ |
| DE-48 | Smarter enemies | Richer enemy behaviour. | (not in tutorial) | ⬜ |
| DE-49 | Dynamic difficulty | Adjust difficulty to player performance. | (not in tutorial) | ⬜ |
| DE-50 | Reinforcement-learning agent | Train an agent via the discrete `handle_key` API. | (not in tutorial) | ⬜ |
| DE-51 | LLM NPC companion | NPC driven by a local LLM (README's core idea). | (not in tutorial) | ⬜ |
| DE-52 | AI-generated quests | Quests and dungeon scenarios generated by an LLM. | (not in tutorial) | ⬜ |
