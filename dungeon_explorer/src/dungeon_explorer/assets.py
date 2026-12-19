"""Tile images: unpack them from the archive on first start.

The images are not part of the Git repository; only the archive
``assets/tiles.zip`` is. It contains a top-level folder ``tiles/``.
"""

from __future__ import annotations

import zipfile
from pathlib import Path

PACKAGE_DIR = Path(__file__).parent
TILE_PATH = PACKAGE_DIR / "tiles"
TILE_ARCHIVE = PACKAGE_DIR.parents[1] / "assets" / "tiles.zip"


def ensure_tiles(tile_path: Path = TILE_PATH, archive: Path = TILE_ARCHIVE) -> None:
    """Unpack the archive next to ``tile_path`` if the tile folder is missing."""
    if tile_path.is_dir() and any(tile_path.glob("*.png")):
        return
    if not archive.is_file():
        raise FileNotFoundError(
            f"Tile images missing: {tile_path} does not exist and the archive "
            f"{archive} was not found."
        )
    with zipfile.ZipFile(archive) as zf:
        zf.extractall(tile_path.parent)
