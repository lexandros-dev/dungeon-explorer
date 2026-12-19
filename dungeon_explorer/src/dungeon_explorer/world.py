"""Welt: Frame, Kammern, Level, Dungeon und die Erzeugung der Level."""

from __future__ import annotations

import random
from collections import deque
from collections.abc import Iterator, Mapping, Sequence

from .datatypes import Position, TileType
from .tiles import Door, StairDown, StairUp, Tile, TileFactory

MIN_ROOM_SIZE = 3
MAX_ROOM_SIZE = 6

# Zeichen für Level-Layouts in Textform (z. B. für eigene Level oder Tests)
LAYOUT_CHARS: dict[str, TileType] = {
    "#": TileType.WALL,
    ".": TileType.FLOOR,
    "<": TileType.STAIR_UP,
    ">": TileType.STAIR_DOWN,
    "D": TileType.DOOR,
    "^": TileType.TRAP,
    "$": TileType.COIN,
    "P": TileType.POTION,
    "S": TileType.SKELETON,
}
HERO_CHAR = "@"  # Startposition des Hero (darunter liegt Floor)


class Frame:
    """Raster aus columns x rows Tiles. Leere Felder gelten als Boden."""

    def __init__(self, columns: int = 10, rows: int = 10) -> None:
        if columns < 1 or rows < 1:
            raise ValueError("Ein Frame braucht mindestens 1x1 Tiles")
        self._columns = columns
        self._rows = rows
        self._tiles: dict[Position, Tile] = {}

    @property
    def columns(self) -> int:
        return self._columns

    @property
    def rows(self) -> int:
        return self._rows

    def __iter__(self) -> Iterator[Tile]:
        return iter(list(self._tiles.values()))

    def tile_at(self, pos: Position) -> Tile | None:
        return self._tiles.get(pos)

    def place(self, tile: Tile) -> None:
        pos = tile.get_position()
        if not self.is_inside(pos):
            raise ValueError(f"{pos} liegt außerhalb des Frames")
        old = self._tiles.get(pos)
        if old is not None and old is not tile:
            old.state.unsubscribe()
        self._tiles[pos] = tile

    def remove(self, tile: Tile) -> None:
        pos = tile.get_position()
        if self._tiles.get(pos) is tile:
            del self._tiles[pos]
        tile.state.unsubscribe()

    def move(self, tile: Tile, target: Position) -> None:
        source = tile.get_position()
        if self._tiles.get(source) is not tile:
            raise ValueError(f"{tile!r} gehört nicht zu diesem Frame")
        if not self.is_free(target):
            raise ValueError(f"{target} ist nicht frei")
        floor = self._tiles.pop(target, None)
        del self._tiles[source]
        tile.state.position = target
        self._tiles[target] = tile
        if floor is not None:  # Boden tauscht den Platz mit dem Tile
            floor.state.position = source
            self._tiles[source] = floor

    def is_inside(self, pos: Position) -> bool:
        return 0 <= pos.x < self._columns and 0 <= pos.y < self._rows

    def is_free(self, pos: Position) -> bool:
        if not self.is_inside(pos):
            return False
        tile = self._tiles.get(pos)
        return tile is None or tile.tile_type is TileType.FLOOR

    def positions_of(self, kind: TileType) -> list[Position]:
        return [pos for pos, tile in self._tiles.items() if tile.tile_type is kind]

    def activate(self) -> None:
        """Alle Tiles reagieren wieder auf Tastendrücke."""
        for tile in self._tiles.values():
            tile.state.subscribe()

    def deactivate(self) -> None:
        """Tiles eines nicht sichtbaren Frames reagieren nicht auf Tasten."""
        for tile in self._tiles.values():
            tile.state.unsubscribe()


class Chamber(Frame):
    """Kammer: Raum von 3x3 bis 6x6 Tiles in der Mitte eines eigenen Frames."""

    def __init__(
        self, room_width: int, room_height: int, columns: int = 10, rows: int = 10
    ) -> None:
        for size in (room_width, room_height):
            if not MIN_ROOM_SIZE <= size <= MAX_ROOM_SIZE:
                raise ValueError(
                    f"Raumgröße {size} liegt nicht in {MIN_ROOM_SIZE}..{MAX_ROOM_SIZE}"
                )
        if room_width + 2 > columns or room_height + 2 > rows:
            raise ValueError("Raum samt Wänden passt nicht in den Frame")
        super().__init__(columns, rows)
        self._room_width = room_width
        self._room_height = room_height
        self.exit_door: Door | None = None

    @property
    def room_width(self) -> int:
        return self._room_width

    @property
    def room_height(self) -> int:
        return self._room_height

    def room_origin(self) -> Position:
        return Position(
            (self.columns - self._room_width) // 2, (self.rows - self._room_height) // 2
        )

    def in_room(self, pos: Position) -> bool:
        origin = self.room_origin()
        return (
            origin.x <= pos.x < origin.x + self._room_width
            and origin.y <= pos.y < origin.y + self._room_height
        )

    def entry_position(self) -> Position:
        """Feld im Raum direkt vor der Ausgangstür (dort betritt der Hero die Kammer)."""
        if self.exit_door is None:
            raise ValueError("Die Kammer hat keine Ausgangstür")
        door = self.exit_door.get_position()
        return Position(door.x, door.y - 1)


class Level:
    def __init__(
        self,
        number: int,
        map_frame: Frame,
        chambers: Sequence[Chamber] = (),
        stair_up: StairUp | None = None,
        stair_down: StairDown | None = None,
        start_position: Position | None = None,
    ) -> None:
        self._number = number
        self._map = map_frame
        self._chambers = list(chambers)
        self._active_frame: Frame = map_frame
        self._stair_up = stair_up
        self._stair_down = stair_down
        self._start_position = start_position or Position(0, 0)

    @property
    def number(self) -> int:
        return self._number

    @property
    def map(self) -> Frame:
        return self._map

    @property
    def chambers(self) -> tuple[Chamber, ...]:
        return tuple(self._chambers)

    @property
    def stair_up(self) -> StairUp | None:
        return self._stair_up

    @property
    def stair_down(self) -> StairDown | None:
        return self._stair_down

    @property
    def start_position(self) -> Position:
        return self._start_position

    def get_active_frame(self) -> Frame:
        return self._active_frame

    def enter_chamber(self, door: Door) -> None:
        chamber = door.chamber
        if chamber is None or chamber not in self._chambers:
            raise ValueError("Die Tür führt zu keiner Kammer dieses Levels")
        self._active_frame.deactivate()
        self._active_frame = chamber
        chamber.activate()

    def leave_chamber(self) -> None:
        if self._active_frame is self._map:
            return
        self._active_frame.deactivate()
        self._active_frame = self._map
        self._map.activate()


class Dungeon:
    """Folge von Leveln. Level werden erst erzeugt, wenn der Hero sie erreicht."""

    def __init__(self, factory: LevelFactory, level_count: int) -> None:
        if level_count < 1:
            raise ValueError("Ein Dungeon braucht mindestens ein Level")
        self._factory = factory
        self._level_count = level_count
        self._levels = [factory.create_level(1, True, level_count == 1)]
        self._current_index = 0

    @property
    def levels(self) -> tuple[Level, ...]:
        return tuple(self._levels)

    @property
    def level_count(self) -> int:
        return self._level_count

    def current_level(self) -> Level:
        return self._levels[self._current_index]

    def is_first(self) -> bool:
        return self._current_index == 0

    def is_last(self) -> bool:
        return self._current_index == self._level_count - 1

    def descend(self) -> Level:
        if self.is_last():
            raise RuntimeError("Es gibt kein tieferes Level")
        self._switch_to(self._current_index + 1)
        return self.current_level()

    def ascend(self) -> Level:
        if self.is_first():
            raise RuntimeError("Es gibt kein höheres Level")
        self._switch_to(self._current_index - 1)
        return self.current_level()

    def _switch_to(self, index: int) -> None:
        self.current_level().get_active_frame().deactivate()
        self._current_index = index
        if index == len(self._levels):
            number = index + 1
            self._levels.append(
                self._factory.create_level(number, False, number == self._level_count)
            )
        self.current_level().get_active_frame().activate()


class LevelFactory:
    """Erzeugt Level zufällig oder aus einem Text-Layout (siehe LAYOUT_CHARS)."""

    def __init__(
        self,
        tile_factory: TileFactory,
        rng: random.Random | None = None,
        columns: int = 10,
        rows: int = 10,
        layouts: Mapping[int, Sequence[str]] | None = None,
    ) -> None:
        self._tile_factory = tile_factory
        self._rng = rng or random.Random()
        self._columns = columns
        self._rows = rows
        self._layouts = dict(layouts or {})

    def create_level(self, number: int, is_first: bool, is_last: bool) -> Level:
        layout = self._layouts.get(number)
        if layout is not None:
            level = self._level_from_layout(number, layout)
        else:
            level = self._random_level(number, is_first, is_last)
        self._check_stairs(level, is_first, is_last)
        return level

    def create_chamber(self) -> Chamber:
        width = self._rng.randint(MIN_ROOM_SIZE, MAX_ROOM_SIZE)
        height = self._rng.randint(MIN_ROOM_SIZE, MAX_ROOM_SIZE)
        chamber = Chamber(width, height, self._columns, self._rows)
        for pos in self._all_positions():
            kind = TileType.FLOOR if chamber.in_room(pos) else TileType.WALL
            chamber.place(self._tile_factory.create(kind, pos))

        origin = chamber.room_origin()
        door = self._tile_factory.create(
            TileType.DOOR, Position(origin.x + width // 2, origin.y + height)
        )
        assert isinstance(door, Door)
        door.open()
        chamber.place(door)
        chamber.exit_door = door

        free = [
            p
            for p in self._all_positions()
            if chamber.in_room(p) and p != chamber.entry_position()
        ]
        for pos in self._rng.sample(free, k=self._rng.randint(1, 3)):
            chamber.place(self._tile_factory.create(TileType.COIN, pos))

        chamber.deactivate()  # erst beim Betreten aktiv
        return chamber

    # ------------------------------------------------------------ intern
    def _all_positions(self) -> list[Position]:
        return [Position(x, y) for y in range(self._rows) for x in range(self._columns)]

    def _level_from_layout(self, number: int, layout: Sequence[str]) -> Level:
        if len(layout) != self._rows or any(
            len(line) != self._columns for line in layout
        ):
            raise ValueError(
                f"Layout von Level {number} muss {self._columns}x{self._rows} Zeichen haben"
            )
        grid: dict[Position, TileType] = {}
        start: Position | None = None
        for y, line in enumerate(layout):
            for x, char in enumerate(line):
                pos = Position(x, y)
                if char == HERO_CHAR:
                    start, char = pos, "."
                if char not in LAYOUT_CHARS:
                    raise ValueError(f"Unbekanntes Zeichen {char!r} in Level {number}")
                grid[pos] = LAYOUT_CHARS[char]
        return self._build_level(number, grid, start)

    def _random_level(self, number: int, is_first: bool, is_last: bool) -> Level:
        rng = self._rng
        grid = {
            pos: TileType.WALL if self._on_border(pos) else TileType.FLOOR
            for pos in self._all_positions()
        }
        interior = [pos for pos, kind in grid.items() if kind is TileType.FLOOR]

        # Innenwände setzen, solange alle begehbaren Felder verbunden bleiben
        for _ in range(rng.randint(6, 10)):
            pos = rng.choice(interior)
            if grid[pos] is not TileType.FLOOR:
                continue
            grid[pos] = TileType.WALL
            if not self._connected(grid):
                grid[pos] = TileType.FLOOR

        # Türen in der Außenwand; das Feld davor bleibt frei
        free = [pos for pos in interior if grid[pos] is TileType.FLOOR]
        doors = [
            pos
            for pos in self._all_positions()
            if self._on_border(pos)
            and not self._is_corner(pos)
            and grid.get(self._inward(pos)) is TileType.FLOOR
        ]
        for door in rng.sample(doors, k=min(len(doors), rng.randint(1, 2))):
            grid[door] = TileType.DOOR
            if self._inward(door) in free:
                free.remove(self._inward(door))

        rng.shuffle(free)
        start = free.pop()
        specials: list[TileType] = []
        if not is_first:
            specials.append(TileType.STAIR_UP)
        if not is_last:
            specials.append(TileType.STAIR_DOWN)
        specials += [TileType.TRAP] * rng.randint(1, 1 + number // 2)
        specials += [TileType.COIN] * rng.randint(3, 5)
        skeletons = min(1 + number // 2, 3)
        specials += [TileType.SKELETON] * skeletons
        specials += [TileType.POTION] * skeletons  # eine Energy-Potion je Skeleton
        for kind in specials:
            if free:
                grid[free.pop()] = kind
        return self._build_level(number, grid, start)

    def _build_level(
        self, number: int, grid: dict[Position, TileType], start: Position | None
    ) -> Level:
        frame = Frame(self._columns, self._rows)
        chambers: list[Chamber] = []
        stairs: dict[TileType, list[Tile]] = {
            TileType.STAIR_UP: [],
            TileType.STAIR_DOWN: [],
        }
        for pos, kind in grid.items():
            tile = self._tile_factory.create(kind, pos)
            frame.place(tile)
            if isinstance(tile, Door):
                tile.chamber = self.create_chamber()
                chambers.append(tile.chamber)
            elif kind in stairs:
                stairs[kind].append(tile)
        for kind, found in stairs.items():
            if len(found) > 1:
                raise ValueError(f"Level {number} hat mehr als eine {kind.name}")
        if start is None:
            start = self._rng.choice(frame.positions_of(TileType.FLOOR))
        stair_up = stairs[TileType.STAIR_UP][0] if stairs[TileType.STAIR_UP] else None
        stair_down = (
            stairs[TileType.STAIR_DOWN][0] if stairs[TileType.STAIR_DOWN] else None
        )
        assert stair_up is None or isinstance(stair_up, StairUp)
        assert stair_down is None or isinstance(stair_down, StairDown)
        return Level(number, frame, chambers, stair_up, stair_down, start)

    @staticmethod
    def _check_stairs(level: Level, is_first: bool, is_last: bool) -> None:
        if is_first == (level.stair_up is not None):
            raise ValueError(
                f"Level {level.number}: Stair_Up "
                + ("verboten im ersten Level" if is_first else "fehlt")
            )
        if is_last == (level.stair_down is not None):
            raise ValueError(
                f"Level {level.number}: Stair_Down "
                + ("verboten im letzten Level" if is_last else "fehlt")
            )

    def _on_border(self, pos: Position) -> bool:
        return pos.x in (0, self._columns - 1) or pos.y in (0, self._rows - 1)

    def _is_corner(self, pos: Position) -> bool:
        return pos.x in (0, self._columns - 1) and pos.y in (0, self._rows - 1)

    def _inward(self, pos: Position) -> Position:
        """Nachbarfeld einer Randposition in Richtung Frame-Mitte."""
        dx = 1 if pos.x == 0 else -1 if pos.x == self._columns - 1 else 0
        dy = 1 if pos.y == 0 else -1 if pos.y == self._rows - 1 else 0
        return Position(pos.x + dx, pos.y + dy)

    @staticmethod
    def _connected(grid: Mapping[Position, TileType]) -> bool:
        """Sind alle Nicht-Wand-Felder untereinander erreichbar?"""
        open_cells = {pos for pos, kind in grid.items() if kind is not TileType.WALL}
        if not open_cells:
            return True
        start = next(iter(open_cells))
        seen = {start}
        queue = deque([start])
        while queue:
            for nxt in queue.popleft().neighbours():
                if nxt in open_cells and nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        return seen == open_cells
