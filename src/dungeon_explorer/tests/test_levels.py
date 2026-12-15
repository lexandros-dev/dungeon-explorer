"""Treppen, Levelwechsel und die Regeln für zufällig erzeugte Level."""

from collections import deque

import pytest
from exercises.dungeon_explorer.datatypes import Position, TileType
from helpers import layout

LEVEL_1 = layout("#@>......#")
LEVEL_2 = layout("#<.......#", "#.......>#")


def test_stair_down_leads_to_next_level_and_back(make_game, press):
    game = make_game(LEVEL_1, LEVEL_2, level_count=3)
    level_1 = game.dungeon.current_level()

    press(game, "d")  # auf Stair_Down

    level_2 = game.dungeon.current_level()
    assert level_2.number == 2
    assert game.hero.get_position() == level_2.stair_up.get_position()
    # Nur die Tiles des sichtbaren Levels reagieren auf Tasten.
    observers = set(game.monitor.observers)
    assert all(tile.state not in observers for tile in level_1.map)
    assert all(tile.state in observers for tile in level_2.map)

    press(game, "da")  # von der Treppe weg und wieder darauf

    assert game.dungeon.current_level() is level_1
    assert game.hero.get_position() == level_1.stair_down.get_position()


@pytest.mark.parametrize("seed", range(5))
def test_random_levels_follow_the_stair_rules(make_game, seed):
    game = make_game(level_count=3, seed=seed)
    dungeon = game.dungeon

    first = dungeon.current_level()
    assert first.stair_up is None and first.stair_down is not None

    game.change_level(+1)
    middle = dungeon.current_level()
    assert middle.stair_up is not None and middle.stair_down is not None

    game.change_level(+1)
    last = dungeon.current_level()
    assert last.stair_up is not None and last.stair_down is None
    assert dungeon.is_last()

    game.change_level(+1)  # es gibt kein tieferes Level
    assert dungeon.current_level() is last


@pytest.mark.parametrize("seed", range(10))
def test_random_level_is_fully_connected(make_game, seed):
    game = make_game(level_count=2, seed=seed)
    frame = game.current_frame()
    walkable = {
        Position(x, y)
        for x in range(frame.columns)
        for y in range(frame.rows)
        if frame.tile_at(Position(x, y)).tile_type is not TileType.WALL
    }

    start = game.hero.get_position()
    seen, queue = {start}, deque([start])
    while queue:
        for nxt in queue.popleft().neighbours():
            if nxt in walkable and nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)

    assert seen == walkable


def test_first_level_must_not_have_a_stair_up(make_game):
    with pytest.raises(ValueError, match="Stair_Up"):
        make_game(layout("#@<>.....#"), level_count=2)
