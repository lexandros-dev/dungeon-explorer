"""Hilfsfunktionen für die Tests (Level-Layouts, feste Konfiguration)."""

from exercises.dungeon_explorer.config import ConfigProvider, GameConfig

WALL_ROW = "##########"
EMPTY_ROW = "#........#"


class StaticConfigProvider(ConfigProvider):
    def __init__(self, config: GameConfig) -> None:
        self._config = config

    def load(self) -> GameConfig:
        return self._config


def layout(*rows: str) -> list[str]:
    """Ergänzt die angegebenen Zeilen zu einem 10x10-Level mit Außenwand."""
    body = list(rows) + [EMPTY_ROW] * (8 - len(rows))
    return [WALL_ROW, *body, WALL_ROW]
