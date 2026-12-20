### Milestones

The milestones group the backlog items below (referenced by ID) by the features each release delivers.

| # | Milestone | Focus | Main features (backlog IDs) | Status |
|---|-----------|-------|-----------------------------|--------|
| 1 | Project setup | Working development base | Python/uv environment and dependencies (DE-01), package layout and assets (DE-02), Git and GitHub repository (DE-18) | ✅ |
| 2 | Requirements analysis and design commitment | Fix the scope and the architecture before growing the game | Game idea and scope (README), UML class diagram, Observer / `TileFactory` / `GameContext` architecture and unit tests (DE-15), decision for a turn-based game (DE-17), this roadmap | ✅ |
| 3 | Prototype (pre-Alpha release) | A playable game core | Game loop (DE-03), tile map (DE-04), hero and keyboard input (DE-05), wall collision (DE-06), stairs (DE-07), coins (DE-08), health and damage (DE-09), traps (DE-10), chambers (DE-11), firewalls (DE-12), skeletons (DE-13), multiple levels (DE-14), basic level generator (DE-16) | ✅ |
| 4 | Alpha release | Feature-complete gameplay: the game can be won | Keys (DE-19), locked doors (DE-20), teleporters (DE-21), victory condition (DE-22), pushable boxes (DE-23), puzzle level (DE-24), stats across levels (DE-25); optional: switch (DE-26), healing potion (DE-27), more monsters (DE-28); code health: lookup tables (DE-29), split large code (DE-30), lint and coverage (DE-31) | 🟡 |
| 5 | Beta release | Polish, stability and persistence | Title screen (DE-32), music and sound (DE-33), HUD (DE-34), explosions (DE-35), effects and animations (DE-36), difficulty balancing (DE-37), save and load (DE-38), integration tests (DE-39), performance (DE-40) | ⬜ |
| 6 | Major release (1.0) | Documented, distributable game | README update (DE-41), gameplay video (DE-42), standalone executable (DE-43), CI and first GitHub release (DE-44) | ⬜ |
| 7 | Introducing NPC (second major release, 2.0) | LLM-driven companion and smarter gameplay | LLM NPC companion (DE-51), AI-generated quests (DE-52); supporting features: procedural levels (DE-45), advanced inventory (DE-46), A* pathfinding (DE-47), smarter enemies (DE-48), dynamic difficulty (DE-49), reinforcement-learning agent (DE-50) | ⬜ |

### Backlog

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
| DE-18 | Commit untracked files | Add `.gitignore`, `README.md`, `pyproject.toml`, `uv.lock`, `tests/` to Git; verify the GitHub remote is pushed. | Set up a GitHub Repository | ✅ |
| DE-19 | Keys | Collectible key tile (`key.png`, tinted per colour, 16 colours per game) that the hero carries in its inventory; shown as icons in the HUD. | Keys | ✅ |
| DE-20 | Locked doors | Chamber doors that open only with the key of the same colour; the key is consumed. Random levels lock doors with a chance rising from 0.2 (level 1) to 0.9 (last level); the key lies in the same or a neighbouring level (waiting list for the next level). | Unlock Doors | ✅ |
| DE-21 | Teleporters | Tile that moves the hero to its paired teleporter (`teleporter.png`). | Teleporters | ⬜ |
| DE-22 | Victory condition | Add `GameStatus.WON`, a goal on the last level and a win screen. | (not in tutorial) | ⬜ |
| DE-23 | Pushable boxes | Movable obstacle the hero pushes; blocked by walls and other tiles. | Pushable Boxes | ⬜ |
| DE-24 | Puzzle level | One level that needs keys, teleporters or boxes to finish. | (combines DE-19..23) | ⬜ |
| DE-25 | Stats across levels test | Test that HP, coins and firewalls carry over on level change. | Multiple Levels | ✅ |
| DE-26 | Switch (optional) | Tile that toggles a door or wall elsewhere. | Switch | ⬜ |
| DE-27 | Healing potion (optional) | Potion variant that restores HP (today potions only give firewalls). | Healing Potion | 🟡 |
| DE-28 | More monsters (optional) | Extra enemy classes (bat, rat, slime, snake, spider, dragon; images exist). | More Monsters | 🟡 |
| DE-29 | Refactor: lookup tables | Replace conditionals in `Hero.on_user_action`, `Skeleton.on_user_action`, `LevelFactory._random_level` with tables. | Code cleanup: Lookup Table | 🟡 |
| DE-30 | Refactor: split large code | Split `tiles.py` (479 lines) and `world.py` (458 lines); extract `GameWindow` into `render.py` so rendering does not read hero internals. | Code Cleanup: Split a Function | 🟡 |
| DE-31 | Lint and coverage setup | Ruff config and a coverage target in `pyproject.toml`. | (not in tutorial) | ✅ |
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
| DE-53 | Claude Code setup | `CLAUDE.md`; hooks that enforce ruff and pytest after changes (Stop) and check the tile catalogue at session start; skills `/backlog`, `/new-tile`, `/cov`; agent `design-reviewer`; tile catalogue `design/tiles.md` with a consistency test. | (not in tutorial) | ✅ |
