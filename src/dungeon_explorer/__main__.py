"""Startet den Dungeon Explorer.

Aufruf aus dem Ordner ``src``:  ``uv run python -m exercises.dungeon_explorer``
Fenstergröße (Pixel):           ``FRAME_WIDTH=800 FRAME_HEIGHT=800 uv run python -m ...``
Steuerung: w / a / s / d bewegen den Hero, q beendet das Spiel.
"""

from .config import EnvConfigProvider
from .game import Game


def main() -> None:
    Game(EnvConfigProvider()).run()


if __name__ == "__main__":
    main()
