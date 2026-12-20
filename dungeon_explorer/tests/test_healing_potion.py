"""DE-27: Heiltränke, die besiegte Monster mit Wahrscheinlichkeit 0,3 hinterlassen."""

import numpy as np
import pytest

from dungeon_explorer.datatypes import KeyColor, Position, TileStatus, TileType
from dungeon_explorer.game import tint_image
from dungeon_explorer.observer import TileState
from dungeon_explorer.tiles import (
    DROP_CHANCE,
    HEAL_TINTS,
    HealingPotion,
    Skeleton,
    TileFactory,
)
from helpers import layout


class FixedRng:
    """Zufallsquelle mit festem Wert für random(); choice() nimmt das erste Element."""

    def __init__(self, value: float) -> None:
        self._value = value

    def random(self) -> float:
        return self._value

    def choice(self, items):
        return items[0]


def add_skeleton(game, pos, roll, damage=1, health_left=1):
    """Setzt ein Skeleton mit festem Würfelwurf ins Frame; es hat noch `health_left` Leben."""
    state = TileState(game.monitor, pos)
    skeleton = Skeleton(
        state,
        game,
        damage=damage,
        rng=FixedRng(roll),
        loot_factory=TileFactory(game.monitor, game, FixedRng(roll)),
    )
    skeleton.take_damage(Skeleton.max_health - health_left)
    game.current_frame().place(skeleton)
    return skeleton


def potion_at(game, pos):
    tile = game.current_frame().tile_at(pos)
    return tile if isinstance(tile, HealingPotion) else None


def test_drop_chance_is_30_percent():
    assert DROP_CHANCE == 0.3


def test_defeated_skeleton_drops_potion_below_chance(make_game, press):
    game = make_game(layout("#@.......#"))
    add_skeleton(game, Position(2, 1), roll=0.29)

    press(game, "d")  # Nahkampf: letzter Treffer

    potion = potion_at(game, Position(2, 1))
    assert potion is not None
    assert potion.heal == 1


def test_no_drop_at_or_above_chance(make_game, press):
    game = make_game(layout("#@.......#"))
    add_skeleton(game, Position(2, 1), roll=0.3)

    press(game, "d")

    assert game.current_frame().tile_at(Position(2, 1)) is None


def test_firewall_kill_also_drops(make_game, press):
    game = make_game(layout("#@.......#"))
    add_skeleton(game, Position(3, 1), roll=0.0)

    press(game, "6")

    assert potion_at(game, Position(3, 1)) is not None


def test_surviving_skeleton_drops_nothing(make_game, press):
    game = make_game(layout("#@.......#"))
    skeleton = add_skeleton(game, Position(2, 1), roll=0.0, health_left=2)

    press(game, "d")

    assert game.current_frame().tile_at(Position(2, 1)) is skeleton


@pytest.mark.parametrize(("damage", "heal"), [(1, 1), (2, 2), (3, 3), (5, 3)])
def test_heal_follows_monster_damage_clamped(make_game, press, damage, heal):
    game = make_game(layout("#@.......#"))
    add_skeleton(game, Position(2, 1), roll=0.0, damage=damage)

    press(game, "d")

    assert potion_at(game, Position(2, 1)).heal == heal


def test_hero_is_healed_and_potion_disappears(make_game, press):
    game = make_game(layout("#@H......#"))
    game.hero.take_damage(3)
    potion = game.current_frame().tile_at(Position(2, 1))
    assert isinstance(potion, HealingPotion)

    press(game, "d")

    assert game.hero.health == 3  # 2 + 1 HP
    assert game.hero.get_position() == Position(2, 1)
    assert potion.state.status is TileStatus.COLLECTED
    assert game.current_frame().tile_at(Position(2, 1)) is None
    assert potion.state not in game.monitor.observers


def test_healing_is_capped_at_max_health(make_game, press):
    game = make_game(layout("#@H......#"))
    assert game.hero.health == game.hero.max_health

    press(game, "d")

    assert game.hero.health == game.hero.max_health


def test_healing_potion_leaves_firewalls_and_coins_alone(make_game, press):
    game = make_game(layout("#@H......#"))
    game.hero.take_damage(2)

    press(game, "d")

    assert game.hero.firewalls == 10
    assert game.hero.coins == 0


def test_heal_must_be_between_one_and_three(make_game):
    game = make_game(layout("#@.......#"))
    factory = TileFactory(game.monitor, game)
    for bad in (0, 4):
        with pytest.raises(ValueError):
            factory.create(TileType.HEALING_POTION, Position(3, 3), heal=bad)


def test_layout_char_h_is_one_hp_potion(make_game):
    game = make_game(layout("#@H......#"))
    potion = game.current_frame().tile_at(Position(2, 1))
    assert potion.tile_type is TileType.HEALING_POTION
    assert potion.heal == 1
    assert potion.get_image_name() == "heart"


def test_random_levels_have_no_free_healing_potions(make_game):
    game = make_game(level_count=1)
    assert game.current_frame().positions_of(TileType.HEALING_POTION) == []


def test_tint_matches_heal_power(make_game):
    game = make_game(layout("#@.......#"))
    factory = TileFactory(game.monitor, game)
    tints = [factory.create(TileType.HEALING_POTION, Position(3, 3), heal=h).get_tint() for h in (1, 2, 3)]
    assert tints == [HEAL_TINTS[1], HEAL_TINTS[2], HEAL_TINTS[3]]


def red_pixel_image() -> np.ndarray:
    image = np.zeros((1, 1, 4), dtype=np.uint8)
    image[0, 0] = (30, 30, 200, 255)  # BGRA: kräftiges Rot
    return image


def test_tint_one_hp_is_white():
    b, g, r, a = tint_image(red_pixel_image(), HEAL_TINTS[1])[0, 0]
    assert b == g == r and r >= 150 and a == 255


def test_tint_two_hp_is_yellow():
    b, g, r, _ = tint_image(red_pixel_image(), HEAL_TINTS[2])[0, 0]
    assert r > 150 and g > 150 and b < 80


def test_tint_three_hp_is_dark_blue():
    b, g, r, _ = tint_image(red_pixel_image(), HEAL_TINTS[3])[0, 0]
    assert b > r and b > g
    assert b < 200  # dunkler als das Original (Wert 200)


def test_key_color_defaults_keep_plain_hue_tint():
    color = KeyColor(60)
    assert (color.saturation, color.value) == (1.0, 1.0)
    original = red_pixel_image()
    b, g, r, _ = tint_image(original, color)[0, 0]
    assert g > r and g > b  # reines Grün, Helligkeit unverändert


def test_key_color_rejects_invalid_scales():
    with pytest.raises(ValueError):
        KeyColor(10, saturation=1.5)
    with pytest.raises(ValueError):
        KeyColor(10, value=-0.1)


def test_skeleton_from_layout_drops_potions_via_factory(make_game, press):
    """Produktionspfad: TileFactory gibt dem Skeleton sich selbst als loot_factory mit."""
    drops = 0
    for seed in range(40):
        game = make_game(layout("#@S......#"), seed=seed)
        press(game, "dd")  # zwei Treffer im Nahkampf: das Skeleton ist besiegt
        if potion_at(game, Position(2, 1)) is not None:
            drops += 1
    assert 0 < drops < 40


def test_skeleton_without_loot_factory_drops_nothing(make_game, press):
    game = make_game(layout("#@.......#"))
    skeleton = Skeleton(TileState(game.monitor, Position(2, 1)), game, rng=FixedRng(0.0))
    skeleton.take_damage(1)
    game.current_frame().place(skeleton)

    press(game, "d")

    assert game.current_frame().tile_at(Position(2, 1)) is None


def test_skeleton_does_not_step_onto_potion(make_game, press):
    game = make_game(layout("########.#", "#H.S##..@#", "##.#####.#"))
    potion = game.current_frame().tile_at(Position(1, 2))
    skeleton = next(t for t in game.current_frame() if t.tile_type is TileType.SKELETON)

    press(game, "wwww")  # Hero weit weg: das Skeleton läuft zufällig

    assert game.current_frame().tile_at(Position(1, 2)) is potion
    assert skeleton.get_position() != Position(1, 2)
