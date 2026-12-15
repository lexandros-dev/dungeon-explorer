"""Observer-Pattern: An- und Abmelden beim UserActionsMonitor."""

from exercises.dungeon_explorer.datatypes import UserAction
from exercises.dungeon_explorer.observer import Observer, UserActionsMonitor
from helpers import layout


class Recorder(Observer):
    def __init__(self):
        self.actions = []

    def update(self, observable):
        self.actions.append(observable.get_last_action())


class Detacher(Observer):
    """Meldet während der Benachrichtigung einen anderen Observer ab."""

    def __init__(self, victim):
        self.victim = victim

    def update(self, observable):
        observable.detach(self.victim)


def test_all_tiles_of_the_level_map_observe_the_monitor(make_game):
    game = make_game(layout("#@D......#"))
    observers = set(game.monitor.observers)

    assert game in observers  # für 'q'
    assert game.hero.state in observers
    assert all(tile.state in observers for tile in game.current_frame())
    chamber = game.dungeon.current_level().chambers[0]
    assert all(tile.state not in observers for tile in chamber)


def test_monitor_maps_keys_and_notifies_observers():
    monitor = UserActionsMonitor()
    recorder = Recorder()
    monitor.attach(recorder)
    monitor.attach(recorder)  # doppelt anmelden hat keine Wirkung

    for key in "wasdq":
        monitor.on_key_pressed(key)
    monitor.detach(recorder)
    monitor.on_key_pressed("w")

    assert recorder.actions == [
        UserAction.MOVE_UP,
        UserAction.MOVE_LEFT,
        UserAction.MOVE_DOWN,
        UserAction.MOVE_RIGHT,
        UserAction.QUIT,
    ]


def test_observer_detached_during_notify_is_not_called():
    monitor = UserActionsMonitor()
    late = Recorder()
    monitor.attach(Detacher(victim=late))
    monitor.attach(late)

    monitor.on_key_pressed("d")

    assert late.actions == []
    assert late not in monitor.observers
