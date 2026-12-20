"""Der Tile-Katalog design/tiles.md muss zum Code passen (Klassen, Typen, Layout-Zeichen, Bilder)."""

import inspect
from pathlib import Path

import pytest

from dungeon_explorer.datatypes import TileType
from dungeon_explorer.game import REQUIRED_IMAGES
from dungeon_explorer.tiles import Tile
from dungeon_explorer.world import HERO_CHAR, LAYOUT_CHARS

CATALOGUE = Path(__file__).parents[1] / "design" / "tiles.md"
HINT = "design/tiles.md ist nicht aktuell: bitte den Katalog ergänzen oder korrigieren."


def concrete_tile_classes() -> set[type[Tile]]:
    found: set[type[Tile]] = set()
    todo = list(Tile.__subclasses__())
    while todo:
        cls = todo.pop()
        todo.extend(cls.__subclasses__())
        if not inspect.isabstract(cls):
            found.add(cls)
    return found


@pytest.fixture(scope="module")
def catalogue() -> str:
    return CATALOGUE.read_text(encoding="utf-8")


def test_every_tile_class_is_listed(catalogue):
    missing = sorted(cls.__name__ for cls in concrete_tile_classes() if f"`{cls.__name__}`" not in catalogue)
    assert not missing, f"{HINT} Fehlende Klassen: {missing}"


def test_every_tile_type_is_listed(catalogue):
    missing = sorted(t.name for t in TileType if f"`{t.name}`" not in catalogue)
    assert not missing, f"{HINT} Fehlende TileTypes: {missing}"


def test_every_layout_char_is_listed(catalogue):
    missing = sorted(c for c in [*LAYOUT_CHARS, HERO_CHAR] if f"`{c}`" not in catalogue)
    assert not missing, f"{HINT} Fehlende Layout-Zeichen: {missing}"


def test_every_required_image_is_listed(catalogue):
    missing = sorted(name for name in REQUIRED_IMAGES if f"`{name}`" not in catalogue)
    assert not missing, f"{HINT} Fehlende Bilder: {missing}"
