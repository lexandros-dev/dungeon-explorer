import pytest
from exercises.dungeon_explorer.datatypes import Position, TileType
from helpers import layout


def skeletons(game):
    return [t for t in game.current_frame() if t.tile_type is TileType.SKELETON]


def test_hero_starts_with_ten_firewalls(make_game):
    assert make_game(layout("#@.......#")).hero.firewalls == 10


# Hero immer bei (4,4); das Skeleton steht jeweils in Wurfrichtung.
@pytest.mark.parametrize(
    ("key", "skeleton_at"),
    [
        ("7", (2, 2)),
        ("8", (4, 1)),
        ("9", (6, 2)),
        ("4", (1, 4)),
        ("6", (7, 4)),
        ("1", (2, 6)),
        ("2", (4, 7)),
        ("3", (6, 6)),
    ],
)
def test_throw_hits_skeleton_in_every_direction(make_game, press, key, skeleton_at):
    rows = [list("#........#") for _ in range(8)]
    rows[3][4] = "@"  # Zeile 4 des Frames (Layout beginnt bei Zeile 1)
    x, y = skeleton_at
    rows[y - 1][x] = "S"
    game = make_game(layout(*("".join(r) for r in rows)))
    assert game.hero.get_position() == Position(4, 4)
    skeleton = skeletons(game)[0]

    press(game, key)

    assert skeleton.health == skeleton.max_health - 1
    assert game.hero.firewalls == 9


def test_throw_misses_skeleton_off_the_line(make_game, press):
    game = make_game(layout("#@.......#", "#........#", "#...S....#"))
    skeleton = skeletons(game)[0]

    press(game, "3")  # trifft (2,2), (3,3), ... aber nicht (4,3)

    assert skeleton.health == skeleton.max_health


def test_wall_blocks_firewall(make_game, press):
    game = make_game(layout("#@.#S....#"))
    skeleton = skeletons(game)[0]

    press(game, "6")

    assert skeleton.health == skeleton.max_health
    assert game.hero.firewalls == 9  # der Wurf zählt trotzdem


def test_two_hits_defeat_skeleton(make_game, press):
    game = make_game(layout("#@#......#", "#.#......#", "#S#......#"))
    skeleton = skeletons(game)[0]

    press(game, "2")
    press(game, "2")

    assert not skeleton.is_alive()
    assert skeletons(game) == []


def test_no_throw_without_firewalls(make_game, press):
    game = make_game(layout("#@.S.....#"))
    skeleton = skeletons(game)[0]
    game.hero.add_firewalls(-10)

    press(game, "6")

    assert game.hero.firewalls == 0
    assert skeleton.health == skeleton.max_health


def test_potion_refills_firewalls(make_game, press):
    game = make_game(layout("#@P......#"))

    press(game, "d")

    assert game.hero.firewalls == 13
    assert game.current_frame().tile_at(Position(2, 1)) is None


def test_random_levels_have_one_potion_per_skeleton(make_game):
    game = make_game(level_count=3)
    for _ in range(3):
        frame = game.current_frame()
        count = len(frame.positions_of(TileType.SKELETON))
        assert count > 0
        assert len(frame.positions_of(TileType.POTION)) == count
        if not game.dungeon.is_last():
            game.dungeon.descend()


def test_firewall_range_is_three_tiles(make_game, press):
    game = make_game(layout("#@...S...#"))
    near = make_game(layout("#@..S....#"))
    far_skeleton = skeletons(game)[0]
    near_skeleton = skeletons(near)[0]

    press(game, "6")  # Skeleton bei (5,1): 4 Tiles entfernt
    press(near, "6")  # Skeleton bei (4,1): 3 Tiles entfernt

    assert far_skeleton.health == far_skeleton.max_health
    assert near_skeleton.health == near_skeleton.max_health - 1


def test_firewall_is_animated_and_expires(make_game, press, monkeypatch):
    import exercises.dungeon_explorer.tiles as tiles

    now = [100.0]
    monkeypatch.setattr(tiles.time, "monotonic", lambda: now[0])
    game = make_game(layout("#@.......#"))
    frame = game.current_frame()

    press(game, "6")
    assert game.hero.active_firewalls(frame) == [Position(2, 1)]
    now[0] += tiles.FIREWALL_STEP_TIME * 1.5
    assert game.hero.active_firewalls(frame) == [Position(3, 1)]
    now[0] += 1
    assert game.hero.active_firewalls(frame) == []
