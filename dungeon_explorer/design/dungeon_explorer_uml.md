# Dungeon Explorer – Architecture (UML)

Source: [dungeon_explorer_uml.drawio](dungeon_explorer_uml.drawio) (export: [dungeon_explorer_uml.png](dungeon_explorer_uml.png)).

## 1. Idea in one paragraph

A key press becomes a `UserAction`. The `UserActionsMonitor` (Observable) passes it to every subscribed `TileState` (Observer), which forwards it to its `Tile`. Tiles act on the game only through the narrow `GameContext` interface, which `Game` implements. The world is a tree: `Dungeon` → `Level` → `Frame` (map and chambers) → `Tile`.

## 2. Layers

```
game.py       Game, GameWindow, GameContext       entry, game loop, rendering
   ▼
world.py      Dungeon, Level, Frame, Chamber      world structure, level generation
   ▼
tiles.py      Tile hierarchy, TileFactory         game objects and rules
   ▼
observer.py   UserActionsMonitor, TileState       key events
   ▼
datatypes.py  enums, Position                     shared values

config.py     ConfigProvider, GameConfig          used by game.py only
```

▼ = imports. Tiles reach `Game` only through `GameContext`, so there is no import cycle.

## 3. Classes

### 3.1 Observer – `observer.py`

| Class | Role |
|---|---|
| `Observable` «interface» | `attach`, `detach`, `notify` |
| `Observer` «interface» | `update(observable)` |
| `UserActionsMonitor` | Implements `Observable`. Maps a key to a `UserAction`, stores `last_action`, notifies all observers. |
| `TileState` | Implements `Observer`. Mutable state of one tile: `position`, `status`, `owner`. Subscribes on construction; `update()` calls `owner.on_user_action(action)`. |

### 3.2 Tiles – `tiles.py`

`Tile` «abstract»
- Owns its `TileState` (composition 1:1, injected via constructor = DI).
- Uses `GameContext` to change level, enter a chamber, etc.
- Contract: `is_passable()`; `interact(hero)` returns `True` if the hero may enter; hook `on_user_action(action)` (default: no-op); `remove()`.

Static tiles:

| Tile | `interact(hero)` | Hero enters |
|---|---|---|
| `Floor` | – | yes |
| `Wall` | – | no |
| `Door` | locked (`lock` colour): `hero.use_key(lock)` opens it, else nothing; closed: opens it; open: `context.enter_chamber(self)` | no |
| `StairUp` | `context.change_level(-1)` | no (game places hero) |
| `StairDown` | `context.change_level(+1)` | no (game places hero) |
| `Trap` | `hero.take_damage(damage)` | yes |
| `Coin` | `hero.add_coins(value)`, coin is removed | yes |
| `Key` | `hero.add_key(color)`, key is removed | yes |
| `HealingPotion` | `hero.heal(heal)` (1..3, capped at `max_health`), potion is removed; `get_tint()` = `HEAL_TINTS[heal]` | yes |

Creatures:
- `Creature` «abstract»: `health`, `move_to()`, `take_damage()`, `heal()` (capped at `max_health`), `is_alive()`; never passable.
- `Hero`: `coins`, `keys` (count per `KeyColor`; `add_key`, `has_key`, `use_key`). On a move action: target = `position.moved(action)`; moves if the target is inside the frame and its tile's `interact()` allows it.
- `Skeleton`: `damage`, `rng`, `loot_factory` (the `TileFactory`, injected). Steps to a free neighbour after each turn; `interact()` is a fight. When defeated (melee or firewall) it drops a `HealingPotion` on its field with `DROP_CHANCE` 0.3; heal = `damage` clamped to 1..3.

`TileFactory`: creates a `TileState` and the matching concrete `Tile` («create»); holds `monitor`, `context` and `rng`; passes itself to each `Skeleton` as `loot_factory`.

### 3.3 World – `world.py`

| Class | Role |
|---|---|
| `Frame` | Grid of `columns × rows` (10 × 10) tiles. `tile_at`, `place`, `remove`, `move`, `is_inside`, `is_free`. `activate()` / `deactivate()` (un)subscribe all tile states: only the visible frame reacts to keys. |
| `Chamber` | Extends `Frame`. Room of 3×3 to 6×6 tiles, centred, rest is wall; `exit_door`, `room_origin()`. |
| `Level` | `number`, one map `Frame`, 0..* `Chamber`s, `active_frame`, `stair_up` / `stair_down` (0..1). `enter_chamber(door)`, `leave_chamber()`. |
| `Dungeon` | 1..* `Level`s, `current_index`. `descend()`, `ascend()`, `is_first()`, `is_last()`. |
| `LevelFactory` | `create_level(number, is_first, is_last)`, `create_chamber()`; uses `TileFactory` and a random generator. |

Stair rule: level 1 has only `StairDown`, the last level only `StairUp`, every other level exactly one of each.

### 3.4 Game control – `game.py`

| Class | Role |
|---|---|
| `GameContext` «interface» | Facade for tiles: `current_frame`, `change_level`, `enter_chamber`, `leave_chamber`, `end_game`, `get_hero`. |
| `Game` | Implements `GameContext` and `Observer` (reacts to QUIT). Owns `UserActionsMonitor`, `GameWindow`, `Dungeon`; knows `config`, `hero`, `status`. `run()` = game loop. |
| `GameWindow` | OpenCV view: `draw(frame, hero)`, `read_key()`, `close()`; loads tile images scaled to tile size. |

### 3.5 Configuration – `config.py`

| Class | Role |
|---|---|
| `ConfigProvider` «interface» | `load(): GameConfig` (Strategy). |
| `EnvConfigProvider` | Reads `FRAME_WIDTH` / `FRAME_HEIGHT` in pixels, default 640. |
| `FormConfigProvider` «planned» | Start form, later phase. |
| `GameConfig` «dataclass» | Frame size (px), `columns` = `rows` = 10, `level_count` = 5; `tile_width = frame_width // columns`. |

### 3.6 Data types – `datatypes.py`

| Type | Values / members |
|---|---|
| `UserAction` | `MOVE_UP` (w), `MOVE_LEFT` (a), `MOVE_DOWN` (s), `MOVE_RIGHT` (d), `QUIT` (q) |
| `TileStatus` | `ACTIVE`, `CLOSED`, `OPEN`, `TRIGGERED`, `COLLECTED`, `DEFEATED` |
| `TileType` | one value per tile class, plus `FLOOR` |
| `GameStatus` | `RUNNING`, `GAME_OVER`, `EXITED` |
| `LevelFactory` | Random levels lock chamber doors with `lock_chance(number, level_count)` (0.2 → 0.9 with depth, colours drawn without replacement); `choose_key_offset()`, `place_key()`, `unlock_door()`. Layout chars: `a`..`p` keys, `0`..`9` locked doors. |
| `Dungeon` | Distributes the keys of locked doors to the same or a neighbouring level (`_pending_keys` for levels not yet generated); if no key can be placed the door is unlocked. |
| `KeyColor` «dataclass» | `hue` (OpenCV hue 0..179), `saturation` and `value` (factors 0..1, default 1; used for the white and dark healing potion tints). `make_palette()` creates 16 evenly spread colors per game; layout chars `a`..`p` pick palette colors. |
| `Position` «dataclass» | `x`, `y` in tiles; `moved(action)` |

## 4. Relationships

| Kind | Relations |
|---|---|
| Realization | `UserActionsMonitor` → `Observable`; `TileState`, `Game` → `Observer`; `Game` → `GameContext`; `EnvConfigProvider`, `FormConfigProvider` → `ConfigProvider` |
| Inheritance | `Floor`, `Wall`, `Door`, `StairUp`, `StairDown`, `Trap`, `Coin`, `Key`, `HealingPotion`, `Creature` → `Tile`; `Hero`, `Skeleton` → `Creature`; `Chamber` → `Frame` |
| Composition | `Game` 1 ◆ 1 `UserActionsMonitor`, `GameWindow`, `Dungeon`; `Dungeon` 1 ◆ 1..* `Level`; `Level` 1 ◆ 1 `Frame` (map), 1 ◆ 0..* `Chamber`; `Frame` 1 ◆ 1..* `Tile`; `Tile` 1 ◆ 1 `TileState` |
| Aggregation | `UserActionsMonitor` 1 ◇ 0..* `Observer` |
| Association | `Dungeon` → `LevelFactory`; `Skeleton` → 0..1 `TileFactory` ("drops loot via"); `Door` → 0..1 `Chamber` ("leads to") |
| Dependency | `Tile` «use» `GameContext`; `TileFactory` «create» `Tile`; `ConfigProvider` «create» `GameConfig` |

## 5. Runtime flows

**Key press**
1. `Game.run()`: `window.draw(current_frame(), hero)` → `key = window.read_key()` → `monitor.on_key_pressed(key)`.
2. The monitor maps the key to a `UserAction`, sets `last_action`, calls `notify()`.
3. Each subscribed `TileState.update()` calls `owner.on_user_action(action)`.
4. `Hero` moves or interacts, `Skeleton` steps, `Game.update()` sets `EXITED` on QUIT.

**Level change**: `StairDown.interact()` → `context.change_level(+1)` → `Dungeon.descend()`; the old frame is deactivated, the new one activated.

**Chamber**: the first bump opens a `Door`, the second calls `context.enter_chamber(door)` → `Level` swaps `active_frame` to the chamber (map deactivated, chamber activated).

## 6. Patterns

| Pattern | Where |
|---|---|
| Observer | `UserActionsMonitor` → `TileState` (and `Game`) |
| Composition + DI | `TileState` injected into `Tile`; `GameContext` into tiles; `ConfigProvider` into `Game` |
| Strategy | `ConfigProvider` implementations |
| Factory | `TileFactory`, `LevelFactory` |
| Hook method | `Tile.on_user_action()`, overridden by `Hero` and `Skeleton` |
| Narrow interface | `GameContext` decouples tiles from `Game` |

me(provider, window, rng, layouts)` build levels from text (`#`, `@`, `>`, …). The tests use this.