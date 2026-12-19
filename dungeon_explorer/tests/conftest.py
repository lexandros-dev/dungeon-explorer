"""Gemeinsame Fixtures: ein Spiel mit festen Level-Layouts, ohne Fenster."""

import random

import pytest

from dungeon_explorer.config import GameConfig
from dungeon_explorer.game import Game
from helpers import StaticConfigProvider


@pytest.fixture
def make_game():
    """Spiel mit Layouts für Level 1, 2, ...; fehlende Level werden zufällig erzeugt."""

    def _make(*layouts, level_count=None, seed=0, window=None, lock_chance_range=(0.0, 0.0)):
        count = level_count or max(len(layouts), 1)
        return Game(
            StaticConfigProvider(GameConfig(level_count=count)),
            window=window,
            rng=random.Random(seed),
            layouts=dict(enumerate(layouts, start=1)),
            lock_chance_range=lock_chance_range,  # Standard: keine zufällig verschlossenen Türen
        )

    return _make


@pytest.fixture
def press():
    def _press(game, keys):
        for key in keys:
            game.handle_key(key)

    return _press
