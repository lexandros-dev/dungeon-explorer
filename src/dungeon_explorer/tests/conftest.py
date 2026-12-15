"""Gemeinsame Fixtures: ein Spiel mit festen Level-Layouts, ohne Fenster."""

import random

import pytest
from exercises.dungeon_explorer.config import GameConfig
from exercises.dungeon_explorer.game import Game
from helpers import StaticConfigProvider


@pytest.fixture
def make_game():
    """Spiel mit Layouts für Level 1, 2, ...; fehlende Level werden zufällig erzeugt."""

    def _make(*layouts, level_count=None, seed=0, window=None):
        count = level_count or max(len(layouts), 1)
        return Game(
            StaticConfigProvider(GameConfig(level_count=count)),
            window=window,
            rng=random.Random(seed),
            layouts={number: rows for number, rows in enumerate(layouts, start=1)},
        )

    return _make


@pytest.fixture
def press():
    def _press(game, keys):
        for key in keys:
            game.handle_key(key)

    return _press
