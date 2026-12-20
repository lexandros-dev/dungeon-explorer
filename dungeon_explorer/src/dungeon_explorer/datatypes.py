"""Gemeinsame Datentypen des Dungeon Explorers (Paket "Datentypen" im UML-Diagramm).

Das Modul heißt ``datatypes`` statt ``types``, damit es nicht das gleichnamige
Modul der Standardbibliothek verdeckt.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


class UserAction(Enum):
    """Aktion des Spielers. Wert = (Taste, dx, dy)."""

    MOVE_UP = ("w", 0, -1)
    MOVE_LEFT = ("a", -1, 0)
    MOVE_DOWN = ("s", 0, 1)
    MOVE_RIGHT = ("d", 1, 0)
    THROW_UP_LEFT = ("7", -1, -1)
    THROW_UP = ("8", 0, -1)
    THROW_UP_RIGHT = ("9", 1, -1)
    THROW_LEFT = ("4", -1, 0)
    THROW_RIGHT = ("6", 1, 0)
    THROW_DOWN_LEFT = ("1", -1, 1)
    THROW_DOWN = ("2", 0, 1)
    THROW_DOWN_RIGHT = ("3", 1, 1)
    QUIT = ("q", 0, 0)

    def __init__(self, key: str, dx: int, dy: int) -> None:
        self.key = key
        self.dx = dx
        self.dy = dy

    @property
    def is_move(self) -> bool:
        return self in UserAction.moves()

    @property
    def is_throw(self) -> bool:
        return self.name.startswith("THROW_")

    @property
    def takes_turn(self) -> bool:
        """Zug des Spielers (Bewegung oder Wurf): danach sind die Gegner dran."""
        return self is not UserAction.QUIT

    @classmethod
    def moves(cls) -> tuple[UserAction, ...]:
        return (cls.MOVE_UP, cls.MOVE_LEFT, cls.MOVE_DOWN, cls.MOVE_RIGHT)


class TileStatus(Enum):
    ACTIVE = auto()
    CLOSED = auto()
    LOCKED = auto()
    OPEN = auto()
    TRIGGERED = auto()
    COLLECTED = auto()
    DEFEATED = auto()


class TileType(Enum):
    FLOOR = auto()
    WALL = auto()
    DOOR = auto()
    STAIR_UP = auto()
    STAIR_DOWN = auto()
    TRAP = auto()
    COIN = auto()
    POTION = auto()
    HEALING_POTION = auto()
    KEY = auto()
    SKELETON = auto()
    HERO = auto()


class GameStatus(Enum):
    RUNNING = auto()
    GAME_OVER = auto()
    EXITED = auto()


HUE_RANGE = 180  # OpenCV: Farbton 0..179


@dataclass(frozen=True)
class KeyColor:
    """Farbe eines Schlüssels (später auch einer Tür), als OpenCV-Farbton 0..179."""

    hue: int
    saturation: float = 1.0  # Faktor auf die Sättigung der gefärbten Pixel (0 = weiß/grau)
    value: float = 1.0  # Faktor auf die Helligkeit der gefärbten Pixel

    def __post_init__(self) -> None:
        if not 0 <= self.hue < HUE_RANGE:
            raise ValueError(f"Farbton {self.hue} liegt nicht in 0..{HUE_RANGE - 1}")
        if not 0.0 <= self.saturation <= 1.0:
            raise ValueError(f"Sättigungsfaktor {self.saturation} liegt nicht in 0..1")
        if not 0.0 <= self.value <= 1.0:
            raise ValueError(f"Helligkeitsfaktor {self.value} liegt nicht in 0..1")


@dataclass(frozen=True)
class Position:
    """Position eines Tiles im Frame, gemessen in Tiles (nicht in Pixeln)."""

    x: int
    y: int

    def moved(self, action: UserAction) -> Position:
        return Position(self.x + action.dx, self.y + action.dy)

    def neighbours(self) -> list[Position]:
        return [self.moved(action) for action in UserAction.moves()]
