"""Türen öffnen, Kammern betreten und wieder verlassen."""

import pytest
from exercises.dungeon_explorer.datatypes import Position, TileStatus, TileType
from exercises.dungeon_explorer.world import Chamber
from helpers import layout


def test_enter_and_leave_a_chamber(make_game, press):
    game = make_game(layout("#@D......#"))
    level = game.dungeon.current_level()
    door = game.current_frame().tile_at(Position(2, 1))

    press(game, "d")  # die geschlossene Tür geht auf, der Hero bleibt stehen
    assert door.state.status is TileStatus.OPEN
    assert game.hero.get_position() == Position(1, 1)
    assert game.current_frame() is level.map

    press(game, "d")  # durch die offene Tür in die Kammer
    chamber = game.current_frame()
    assert isinstance(chamber, Chamber)
    assert chamber is door.chamber
    assert game.hero.get_position() == chamber.entry_position()
    observers = set(game.monitor.observers)
    assert all(tile.state in observers for tile in chamber)
    assert all(tile.state not in observers for tile in level.map)

    press(game, "s")  # auf die Ausgangstür -> zurück auf die Karte
    assert game.current_frame() is level.map
    assert game.hero.get_position() == Position(1, 1)


@pytest.mark.parametrize("seed", range(8))
def test_chambers_are_centered_rooms_of_3_to_6_tiles(make_game, seed):
    game = make_game(layout("#@D......#", "#D.......#"), seed=seed)

    for chamber in game.dungeon.current_level().chambers:
        assert 3 <= chamber.room_width <= 6
        assert 3 <= chamber.room_height <= 6
        origin = chamber.room_origin()
        assert origin.x == (chamber.columns - chamber.room_width) // 2
        assert origin.y == (chamber.rows - chamber.room_height) // 2
        for tile in chamber:
            pos = tile.get_position()
            if tile is chamber.exit_door:
                assert not chamber.in_room(pos)
            elif not chamber.in_room(pos):
                assert tile.tile_type is TileType.WALL
        assert chamber.positions_of(TileType.COIN)  # mindestens ein Schatz
