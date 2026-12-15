"""Tastendruck -> UserActionsMonitor -> TileState -> Hero bewegt sich im Frame."""

import pytest
from exercises.dungeon_explorer.datatypes import Position
from helpers import EMPTY_ROW, layout


@pytest.mark.parametrize(
    ("key", "expected"),
    [
        ("w", Position(4, 2)),
        ("a", Position(3, 3)),
        ("s", Position(4, 4)),
        ("d", Position(5, 3)),
    ],
)
def test_wasd_moves_hero_one_tile(make_game, key, expected):
    game = make_game(layout(EMPTY_ROW, EMPTY_ROW, "#...@....#"))

    game.handle_key(key)

    assert game.hero.get_position() == expected


def test_uppercase_keys_work_too(make_game, press):
    game = make_game(layout("#@.......#"))

    press(game, "DD")

    assert game.hero.get_position() == Position(3, 1)


def test_wall_blocks_hero(make_game, press):
    game = make_game(layout("#..#@....#"))

    press(game, "a")

    assert game.hero.get_position() == Position(4, 1)


def test_hero_cannot_leave_the_frame(make_game, press):
    open_level = ["@........."] + [".........."] * 9
    game = make_game(open_level)

    press(game, "wa")
    assert game.hero.get_position() == Position(0, 0)

    press(game, "d" * 20)
    assert game.hero.get_position() == Position(9, 0)


def test_unknown_key_is_ignored(make_game, press):
    game = make_game(layout("#@.......#"))

    press(game, "x5 ")

    assert game.monitor.get_last_action() is None
    assert game.hero.get_position() == Position(1, 1)
