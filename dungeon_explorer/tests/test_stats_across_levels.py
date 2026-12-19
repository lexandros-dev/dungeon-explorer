"""DE-25: HP, Coins und Firewalls bleiben bei einem Levelwechsel erhalten."""

from dungeon_explorer.datatypes import Position
from helpers import layout

# Level 1: Trap (-1 HP), Coin, danach die Treppe nach unten.
LEVEL_1 = layout("#@^$>....#")
# Level 2: Treppe hoch, ein weiterer Coin und eine Treppe nach unten.
LEVEL_2 = layout("#<$.....>#")
LEVEL_3 = layout("#<.......#")


def stats(game):
    hero = game.hero
    return hero.health, hero.coins, hero.firewalls


def test_stats_carry_over_when_descending(make_game, press):
    game = make_game(LEVEL_1, LEVEL_2, LEVEL_3)
    hero = game.hero
    press(game, "2")  # Firewall nach Süden werfen: 10 -> 9
    press(game, "ddd")  # Trap, Coin, Stair_Down
    expected = (hero.max_health - 1, 1, 9)
    assert stats(game) == expected  # Vorbedingung vor dem Wechsel
    assert game.dungeon.current_level().number == 2

    assert game.hero is hero  # dieselbe Hero-Instanz
    assert stats(game) == expected


def test_stats_carry_over_back_and_forth(make_game, press):
    game = make_game(LEVEL_1, LEVEL_2, LEVEL_3)
    press(game, "2ddd")  # -> Level 2 (HP 4, Coins 1, Firewalls 9)
    press(game, "d")  # Coin in Level 2 einsammeln
    expected = (game.hero.max_health - 1, 2, 9)
    assert stats(game) == expected

    press(game, "a")  # zurück auf Stair_Up -> Level 1
    assert game.dungeon.current_level().number == 1
    assert game.hero.get_position() == Position(4, 1)
    assert stats(game) == expected

    press(game, "ad")  # von der Treppe weg und wieder darauf -> Level 2
    assert game.dungeon.current_level().number == 2
    assert stats(game) == expected


def test_stats_carry_over_through_change_level(make_game):
    game = make_game(LEVEL_1, LEVEL_2, LEVEL_3)
    game.hero.add_coins(7)
    game.hero.add_firewalls(2)
    game.hero.take_damage(2)
    expected = (game.hero.max_health - 2, 7, 12)

    game.change_level(+1)
    game.change_level(+1)
    assert game.dungeon.current_level().number == 3
    assert stats(game) == expected

    game.change_level(-1)
    assert stats(game) == expected
