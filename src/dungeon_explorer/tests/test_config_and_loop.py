"""Konfiguration über Umgebungsvariablen und der Game-Loop mit einem Test-Fenster."""

import pytest
from exercises.dungeon_explorer.config import (
    DEFAULT_FRAME_SIZE,
    EnvConfigProvider,
    FormConfigProvider,
)
from exercises.dungeon_explorer.datatypes import GameStatus, Position
from helpers import layout


class FakeWindow:
    """Ersetzt GameWindow: liefert vorgegebene Tasten und merkt sich die Aufrufe."""

    def __init__(self, keys):
        self.keys = list(keys)
        self.drawn = []
        self.closed = False

    def draw(self, frame, hero, hud_text=""):
        self.drawn.append((hero.get_position(), hud_text))

    def read_key(self, delay_ms=30):
        return self.keys.pop(0) if self.keys else "q"

    def close(self):
        self.closed = True


def test_frame_size_from_environment(monkeypatch):
    monkeypatch.setenv("FRAME_WIDTH", "800")
    monkeypatch.setenv("FRAME_HEIGHT", "500")

    config = EnvConfigProvider().load()

    assert (config.frame_width, config.frame_height) == (800, 500)
    assert (config.tile_width(), config.tile_height()) == (80, 50)  # 10 x 10 Tiles


def test_default_frame_size_without_environment(monkeypatch):
    monkeypatch.delenv("FRAME_WIDTH", raising=False)
    monkeypatch.delenv("FRAME_HEIGHT", raising=False)

    config = EnvConfigProvider().load()

    assert config.frame_width == config.frame_height == DEFAULT_FRAME_SIZE


@pytest.mark.parametrize("value", ["abc", "0", "-5"])
def test_invalid_frame_size_is_rejected(monkeypatch, value):
    monkeypatch.setenv("FRAME_WIDTH", value)

    with pytest.raises(ValueError, match="FRAME_WIDTH"):
        EnvConfigProvider().load()


def test_form_config_provider_is_planned_for_later():
    with pytest.raises(NotImplementedError):
        FormConfigProvider().load()


def test_game_loop_draws_reads_keys_and_quits(make_game):
    window = FakeWindow(["d", None, "d", "q"])
    game = make_game(layout("#@.......#"), window=window)

    game.run()

    assert game.status is GameStatus.EXITED
    assert game.hero.get_position() == Position(3, 1)
    assert len(window.drawn) == 4
    assert window.drawn[0] == (Position(1, 1), "Level 1/1   HP 5   Coins 0   Firewalls 10")
    assert window.closed
