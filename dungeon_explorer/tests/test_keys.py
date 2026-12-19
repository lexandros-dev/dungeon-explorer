"""DE-19: farbige Schlüssel einsammeln, im Inventar des Heroes tragen und im HUD anzeigen."""

import random

import cv2
import numpy as np
import pytest

from dungeon_explorer.config import GameConfig
from dungeon_explorer.datatypes import HUE_RANGE, KeyColor, Position, TileStatus, TileType
from dungeon_explorer.game import GameWindow, tint_image
from dungeon_explorer.tiles import Key
from dungeon_explorer.world import KEY_CHARS, PALETTE_SIZE, make_palette
from helpers import layout


def test_hero_collects_key(make_game, press):
    game = make_game(layout("#@a......#"))
    key = game.current_frame().tile_at(Position(2, 1))
    assert isinstance(key, Key)

    press(game, "d")

    assert game.hero.keys == {key.color: 1}
    assert game.hero.get_position() == Position(2, 1)
    assert key.state.status is TileStatus.COLLECTED
    assert game.current_frame().tile_at(Position(2, 1)) is None
    assert key.state not in game.monitor.observers  # abgemeldet


def test_keys_are_counted_per_color(make_game, press):
    game = make_game(layout("#@aabc...#"))
    palette = game.dungeon.palette

    press(game, "ddd")

    assert game.hero.keys == {palette[0]: 2, palette[1]: 1}  # 'c' ist noch nicht erreicht
    assert game.hero.has_key(palette[0])
    assert not game.hero.has_key(palette[2])


def test_use_key_consumes_one_key(make_game):
    game = make_game(layout("#@.......#"))
    red, green = KeyColor(0), KeyColor(60)
    game.hero.add_key(red)
    game.hero.add_key(red)

    assert not game.hero.use_key(green)  # falsche Farbe
    assert game.hero.use_key(red)
    assert game.hero.keys == {red: 1}
    assert game.hero.use_key(red)
    assert game.hero.keys == {}  # Farbe ohne Schlüssel verschwindet
    assert not game.hero.use_key(red)


def test_keys_are_kept_on_level_change(make_game, press):
    game = make_game(layout("#@a>.....#"), layout("#<.......#"))

    press(game, "ddd")

    assert game.dungeon.current_level().number == 2
    assert game.hero.keys == {game.dungeon.palette[0]: 1}


def test_layout_chars_map_to_palette_colors(make_game):
    game = make_game(layout("#" + KEY_CHARS[:8] + "#", "#" + KEY_CHARS[8:] + "#"))
    frame = game.current_frame()

    colors = [frame.tile_at(Position(1 + i % 8, 1 + i // 8)).color for i in range(PALETTE_SIZE)]

    assert colors == list(game.dungeon.palette)


def test_palette_has_sixteen_distinct_valid_colors():
    palette = make_palette(random.Random(1))

    assert len(palette) == PALETTE_SIZE == 16
    assert len(set(palette)) == 16
    assert all(0 <= color.hue < HUE_RANGE for color in palette)


def test_palette_differs_between_seeds_but_not_within_a_seed():
    assert make_palette(random.Random(1)) == make_palette(random.Random(1))
    assert make_palette(random.Random(1)) != make_palette(random.Random(2))


def test_invalid_hue_is_rejected():
    with pytest.raises(ValueError, match="Farbton"):
        KeyColor(HUE_RANGE)


def test_tile_factory_needs_a_color_for_keys(make_game):
    game = make_game(layout("#@.......#"))
    factory = game.dungeon._factory._tile_factory

    with pytest.raises(ValueError, match="Farbe"):
        factory.create(TileType.KEY, Position(2, 2))
    assert factory.create(TileType.KEY, Position(2, 2), KeyColor(30)).color == KeyColor(30)


def test_tint_changes_only_the_key_pixels(make_game):
    window = GameWindow(GameConfig())
    original = window._images["key"]
    tinted = tint_image(original, KeyColor(120))  # blau

    hsv_old = cv2.cvtColor(original[..., :3], cv2.COLOR_BGR2HSV)
    hsv_new = cv2.cvtColor(tinted[..., :3], cv2.COLOR_BGR2HSV)
    colorful = hsv_old[..., 1] >= 80
    assert colorful.any()
    assert np.all(np.abs(hsv_new[colorful, 0].astype(int) - 120) <= 2)
    assert np.array_equal(tinted[~colorful], original[~colorful])  # Hintergrund unverändert
    assert np.array_equal(original, window._images["key"])  # Original nicht verändert


def test_key_tiles_with_different_colors_are_drawn_differently(make_game):
    game = make_game(layout("#@ap.....#"))
    window = GameWindow(GameConfig())
    canvas = window.render(game.current_frame(), game.hero)
    tw, th = window._tile_width, window._tile_height

    first = canvas[th : 2 * th, 2 * tw : 3 * tw]
    second = canvas[th : 2 * th, 3 * tw : 4 * tw]

    assert not np.array_equal(first, second)


def test_hud_shows_collected_keys(make_game, press):
    game = make_game(layout("#@a......#"))
    window = GameWindow(GameConfig())
    hud = game.hud_text()
    before = window.render(game.current_frame(), game.hero, hud)[:24].copy()

    press(game, "d")
    after = window.render(game.current_frame(), game.hero, game.hud_text())[:24]

    assert hud == game.hud_text()  # der Text selbst bleibt unverändert
    assert not np.array_equal(before, after)
    # Das Piktogramm steht rechts vom Text und trägt die Farbe des Schlüssels.
    hue = next(iter(game.hero.keys)).hue
    icon = cv2.cvtColor(after, cv2.COLOR_BGR2HSV)
    colorful = (icon[..., 1] >= 80) & (icon[..., 2] > 60)
    assert colorful.any()
    assert np.all(np.abs(icon[colorful, 0].astype(int) - hue) <= 3)
