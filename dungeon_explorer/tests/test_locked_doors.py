"""DE-20: verschlossene Kammertüren, passende Schlüssel und die zufällige Verteilung."""

import numpy as np
import pytest

from dungeon_explorer.datatypes import KeyColor, Position, TileStatus, TileType
from dungeon_explorer.game import GameWindow
from dungeon_explorer.tiles import Door, Key
from dungeon_explorer.world import (
    KEY_LEVEL_WEIGHTS,
    LOCK_CHANCE_MAX,
    LOCK_CHANCE_MIN,
    LevelFactory,
    lock_chance,
)
from helpers import WALL_ROW, layout

ALWAYS_LOCK = (1.0, 1.0)

# Tür '0' (Palettenfarbe 0) am linken Rand, Schlüssel 'a' (Farbe 0) rechts daneben.
LOCKED_WITH_KEY = layout("0.@a.....#")
LOCKED_WRONG_KEY = layout("0.@b.....#")


def door_at(game, x, y):
    tile = game.current_frame().tile_at(Position(x, y))
    assert isinstance(tile, Door)
    return tile


def all_levels(game):
    """Erzeugt alle Level des Dungeons (der Hero läuft die Treppen nach unten)."""
    while not game.dungeon.is_last():
        game.change_level(+1)
    return game.dungeon.levels


def keys_in(level):
    return [t for t in level.map if isinstance(t, Key)]


def locked_doors_in(level):
    return [t for t in level.map if isinstance(t, Door) and t.is_locked]


# ------------------------------------------------------------ Tür und Schlüssel
def test_layout_creates_locked_door_with_palette_color(make_game):
    game = make_game(LOCKED_WITH_KEY)
    door = door_at(game, 0, 1)

    assert door.is_locked
    assert door.state.status is TileStatus.LOCKED
    assert door.lock == game.dungeon.palette[0]
    assert not door.is_passable()
    assert door.chamber is not None


def test_locked_door_stays_closed_without_key(make_game, press):
    game = make_game(LOCKED_WITH_KEY)

    press(game, "aa")  # Hero läuft gegen die Tür

    assert game.hero.get_position() == Position(1, 1)
    assert door_at(game, 0, 1).is_locked
    assert game.current_frame() is game.dungeon.current_level().map


def test_matching_key_unlocks_door_and_is_consumed(make_game, press):
    game = make_game(LOCKED_WITH_KEY)
    door = door_at(game, 0, 1)

    press(game, "daaa")  # Schlüssel holen, zurück, Tür berühren
    assert game.hero.keys == {}  # der Schlüssel ist verbraucht
    assert door.state.status is TileStatus.OPEN
    assert not door.is_locked
    assert game.hero.get_position() == Position(1, 1)  # das Aufschließen kostet einen Zug

    press(game, "a")  # jetzt führt die Tür in die Kammer
    assert game.current_frame() is door.chamber


def test_wrong_color_does_not_unlock_door(make_game, press):
    game = make_game(LOCKED_WRONG_KEY)

    press(game, "daaa")

    assert door_at(game, 0, 1).is_locked
    assert game.hero.keys == {game.dungeon.palette[1]: 1}  # der falsche Schlüssel bleibt erhalten


def test_one_key_opens_only_one_door(make_game, press):
    game = make_game(layout("0.@a.....#", "0........#"))

    press(game, "daaa")  # erste Tür aufgeschlossen, kein Schlüssel mehr
    press(game, "sa")  # zweite Tür: gleiche Farbe, aber kein Schlüssel mehr

    assert door_at(game, 0, 2).is_locked


def test_locked_door_is_drawn_tinted(make_game):
    game = make_game(layout("0.@.....D#"))
    window = GameWindow(game.config)
    canvas = window.render(game.current_frame(), game.hero)
    tw, th = window._tile_width, window._tile_height

    locked = canvas[th : 2 * th, 0:tw]
    plain = canvas[th : 2 * th, 8 * tw : 9 * tw]

    assert not np.array_equal(locked, plain)
    plain_door = door_at(game, 8, 1)
    assert plain_door.get_tint() is None
    assert door_at(game, 0, 1).get_tint() == game.dungeon.palette[0]


def test_remove_lock_makes_a_normal_closed_door(make_game):
    door = door_at(make_game(LOCKED_WITH_KEY), 0, 1)

    door.remove_lock()

    assert door.lock is None
    assert door.state.status is TileStatus.CLOSED
    assert door.get_tint() is None


# ------------------------------------------------------------ Wahrscheinlichkeit
def test_lock_chance_grows_with_depth():
    chances = [lock_chance(n, 5) for n in range(1, 6)]

    assert chances[0] == pytest.approx(LOCK_CHANCE_MIN) == pytest.approx(0.2)
    assert chances[-1] == pytest.approx(LOCK_CHANCE_MAX) == pytest.approx(0.9)
    assert chances == sorted(chances)
    assert len(set(chances)) == 5
    assert chances[2] == pytest.approx(0.55)


def test_lock_chance_with_a_single_level_is_the_minimum():
    assert lock_chance(1, 1) == pytest.approx(0.2)


def test_lock_chance_range_can_be_overridden():
    assert lock_chance(3, 3, (0.0, 1.0)) == pytest.approx(1.0)
    assert lock_chance(1, 3, (0.5, 0.5)) == pytest.approx(0.5)


def doors_of_random_levels(make_game, seed, lock_chance_range, level_count=3):
    game = make_game(level_count=level_count, seed=seed, lock_chance_range=lock_chance_range)
    levels = all_levels(game)
    return [door for level in levels for door in level.map if isinstance(door, Door)]


def test_no_locks_with_zero_chance(make_game):
    for seed in range(10):
        doors = doors_of_random_levels(make_game, seed, (0.0, 0.0))
        assert doors
        assert not any(d.is_locked for d in doors)


def test_all_chamber_doors_are_locked_with_certain_chance(make_game):
    for seed in range(10):
        doors = doors_of_random_levels(make_game, seed, ALWAYS_LOCK)
        assert doors
        assert all(d.is_locked for d in doors)


def test_deeper_levels_have_more_locked_doors(make_game):
    shallow = deep = 0
    for seed in range(60):
        game = make_game(level_count=5, seed=seed, lock_chance_range=(0.2, 0.9))
        levels = all_levels(game)
        shallow += len(locked_doors_in(levels[0]))
        deep += len(locked_doors_in(levels[-1]))
    assert deep > shallow


# ------------------------------------------------------------ Verteilung der Schlüssel
def test_every_locked_door_has_its_key_in_the_same_or_a_neighbour_level(make_game):
    for seed in range(40):
        game = make_game(level_count=4, seed=seed, lock_chance_range=ALWAYS_LOCK)
        levels = all_levels(game)

        locks = [(level.number, door.lock) for level in levels for door in locked_doors_in(level)]
        keys = [(level.number, key.color) for level in levels for key in keys_in(level)]

        assert locks
        assert sorted(c.hue for _, c in locks) == sorted(c.hue for _, c in keys)  # ein Schlüssel je Schloss
        assert len({c for _, c in locks}) == len(locks)  # jede Farbe nur einmal
        for number, color in locks:
            key_numbers = [n for n, c in keys if c == color]
            assert len(key_numbers) == 1
            assert abs(key_numbers[0] - number) <= 1


def test_keys_lie_on_reachable_floor_cells_of_the_map(make_game):
    for seed in range(20):
        game = make_game(level_count=3, seed=seed, lock_chance_range=ALWAYS_LOCK)
        for level in all_levels(game):
            for key in keys_in(level):
                pos = key.get_position()
                assert 0 < pos.x < 9 and 0 < pos.y < 9  # nicht in der Außenwand
                assert pos != level.start_position


def test_all_offsets_occur(make_game):
    offsets = set()
    for seed in range(60):
        game = make_game(level_count=3, seed=seed, lock_chance_range=ALWAYS_LOCK)
        levels = all_levels(game)
        for level in levels:
            for door in locked_doors_in(level):
                number = next(lv.number for lv in levels for k in keys_in(lv) if k.color == door.lock)
                offsets.add(number - level.number)
    assert offsets == {-1, 0, 1}


def test_key_offset_respects_the_dungeon_borders(make_game):
    factory = make_game(layout("#@.......#"))._dungeon._factory
    draws = lambda number, count: {factory.choose_key_offset(number, count) for _ in range(300)}  # noqa: E731

    assert draws(1, 3) == {0, 1}  # im ersten Level gibt es kein Level davor
    assert draws(3, 3) == {-1, 0}  # im letzten kein Level danach
    assert draws(2, 3) == set(KEY_LEVEL_WEIGHTS)
    assert draws(1, 1) == {0}  # ein einziges Level


def force_offset(monkeypatch, offset):
    """Erzwingt den Offset (wo er möglich ist, sonst 0)."""

    def choose(self, number, level_count):
        return offset if 1 <= number + offset <= level_count else 0

    monkeypatch.setattr(LevelFactory, "choose_key_offset", choose)


def test_key_for_the_next_level_waits_until_it_is_generated(make_game, monkeypatch):
    force_offset(monkeypatch, +1)
    game = make_game(level_count=2, seed=1, lock_chance_range=ALWAYS_LOCK)
    level_1 = game.dungeon.levels[0]
    colors = {d.lock for d in locked_doors_in(level_1)}
    assert colors

    assert keys_in(level_1) == []  # Level 2 existiert noch nicht

    game.change_level(+1)
    level_2 = game.dungeon.levels[1]
    assert colors <= {k.color for k in keys_in(level_2)}


def test_key_for_the_previous_level_is_placed_in_it(make_game, monkeypatch):
    force_offset(monkeypatch, -1)
    game = make_game(level_count=2, seed=1, lock_chance_range=ALWAYS_LOCK)
    level_1 = game.dungeon.levels[0]
    before = len(keys_in(level_1))

    game.change_level(+1)
    level_2 = game.dungeon.levels[1]

    doors_2 = {d.lock for d in locked_doors_in(level_2)}
    assert doors_2
    assert doors_2 <= {k.color for k in keys_in(level_1)}  # im Vorgängerlevel
    assert len(keys_in(level_1)) == before + len(doors_2)
    assert not keys_in(level_2) or not ({k.color for k in keys_in(level_2)} & doors_2)
    # Tiles des nicht sichtbaren Levels reagieren nicht auf Tasten.
    assert all(not k.state.is_subscribed for k in keys_in(level_1))


def test_key_in_visible_level_is_subscribed(make_game):
    game = make_game(level_count=1, seed=2, lock_chance_range=ALWAYS_LOCK)
    keys = keys_in(game.dungeon.current_level())

    assert keys
    assert all(k.state.is_subscribed for k in keys)


def test_place_key_returns_none_without_a_free_floor_cell(make_game):
    # Ein Level ohne freies Bodenfeld: außer dem Startfeld gibt es nur Wände.
    game = make_game(["#@########", *[WALL_ROW] * 9], lock_chance_range=ALWAYS_LOCK)
    level = game.dungeon.current_level()
    factory = game.dungeon._factory

    assert factory.place_key(level, KeyColor(10)) is None


def test_unlock_door_removes_the_lock_of_that_color(make_game):
    game = make_game(LOCKED_WITH_KEY)
    level = game.dungeon.current_level()
    door = door_at(game, 0, 1)

    game.dungeon._factory.unlock_door(level, KeyColor(99))  # andere Farbe: nichts passiert
    assert door.is_locked
    game.dungeon._factory.unlock_door(level, door.lock)

    assert not door.is_locked
    assert door.state.status is TileStatus.CLOSED


def test_dungeon_unlocks_door_when_its_key_cannot_be_placed(make_game, monkeypatch):
    monkeypatch.setattr(LevelFactory, "place_key", lambda self, level, color: None)

    game = make_game(level_count=3, seed=4, lock_chance_range=ALWAYS_LOCK)
    levels = all_levels(game)

    assert not any(locked_doors_in(level) for level in levels)
    assert any(d.state.status is TileStatus.CLOSED for level in levels for d in level.map if isinstance(d, Door))
    assert TileType.KEY not in {t.tile_type for level in levels for t in level.map}
