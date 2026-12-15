"""Hero trifft auf Coins, Traps und Skeletons; Spielende durch Tod oder 'q'."""

from exercises.dungeon_explorer.datatypes import (
    GameStatus,
    Position,
    TileStatus,
    TileType,
)
from helpers import EMPTY_ROW, layout


def test_hero_collects_coin(make_game, press):
    game = make_game(layout("#@$......#"))
    coin = game.current_frame().tile_at(Position(2, 1))

    press(game, "d")

    assert game.hero.coins == 1
    assert game.hero.get_position() == Position(2, 1)
    assert coin.state.status is TileStatus.COLLECTED
    assert game.current_frame().tile_at(Position(2, 1)) is None
    assert coin.state not in game.monitor.observers  # abgemeldet


def test_trap_hurts_hero_who_still_walks_onto_it(make_game, press):
    game = make_game(layout("#@^......#"))
    trap = game.current_frame().tile_at(Position(2, 1))

    press(game, "d")

    assert game.hero.health == game.hero.max_health - 1
    assert game.hero.get_position() == Position(2, 1)
    assert trap.state.status is TileStatus.TRIGGERED


def test_fight_with_skeleton(make_game, press):
    # Das Skelett ist eingemauert und kann nicht ausweichen.
    game = make_game(layout("#@S#.....#", "###......#"))
    skeleton = game.current_frame().tile_at(Position(2, 1))

    # erster Schlag: Skelett überlebt, schlägt zurück und greift im eigenen Zug an
    press(game, "d")
    assert skeleton.is_alive()
    assert game.hero.health == game.hero.max_health - 2
    assert game.hero.get_position() == Position(1, 1)

    press(game, "d")  # zweiter Schlag: Skelett besiegt
    assert not skeleton.is_alive()
    assert skeleton.state.status is TileStatus.DEFEATED
    assert game.current_frame().tile_at(Position(2, 1)) is None
    assert game.hero.health == game.hero.max_health - 2

    press(game, "d")  # das Feld ist jetzt frei
    assert game.hero.get_position() == Position(2, 1)


def test_skeleton_moves_after_each_hero_move(make_game, press):
    game = make_game(layout("#@.......#", EMPTY_ROW, EMPTY_ROW, "#....S...#"))
    skeleton = next(t for t in game.current_frame() if t.tile_type is TileType.SKELETON)
    start = skeleton.get_position()

    press(game, "d")

    moved = skeleton.get_position()
    assert abs(moved.x - start.x) + abs(moved.y - start.y) == 1
    assert game.current_frame().tile_at(moved) is skeleton
    assert game.current_frame().tile_at(start).tile_type is TileType.FLOOR


def test_hero_dies_and_game_is_over(make_game, press):
    game = make_game(layout("#@^......#"))

    press(game, "da" * game.hero.max_health)

    assert not game.hero.is_alive()
    assert game.status is GameStatus.GAME_OVER
    assert "GAME OVER" in game.hud_text()
    press(game, "a")  # nach dem Spielende werden Tasten ignoriert
    assert game.hero.get_position() == Position(2, 1)


def test_q_ends_the_game(make_game, press):
    game = make_game(layout("#@.......#"))

    press(game, "q")

    assert game.status is GameStatus.EXITED
