import zipfile

import pytest

from dungeon_explorer.assets import ensure_tiles


def make_archive(path):
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("tiles/floor.png", b"x")


def test_unpacks_missing_tiles(tmp_path):
    archive = tmp_path / "tiles.zip"
    make_archive(archive)
    tile_path = tmp_path / "pkg" / "tiles"

    ensure_tiles(tile_path, archive)

    assert (tile_path / "floor.png").is_file()


def test_keeps_existing_tiles(tmp_path):
    tile_path = tmp_path / "tiles"
    tile_path.mkdir()
    (tile_path / "floor.png").write_bytes(b"own")

    ensure_tiles(tile_path, tmp_path / "missing.zip")  # archive is not needed

    assert (tile_path / "floor.png").read_bytes() == b"own"


def test_missing_archive_raises(tmp_path):
    with pytest.raises(FileNotFoundError, match="Tile images missing"):
        ensure_tiles(tmp_path / "tiles", tmp_path / "missing.zip")
