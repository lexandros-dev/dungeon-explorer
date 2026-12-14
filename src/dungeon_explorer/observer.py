"""Observer-Pattern: Tastendrücke werden an die Zustände der Tiles verteilt."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from .datatypes import Position, TileStatus, UserAction

if TYPE_CHECKING:
    from .tiles import Tile


class Observer(ABC):
    @abstractmethod
    def update(self, observable: Observable) -> None:
        """Wird vom Observable bei jeder Zustandsänderung aufgerufen."""


class Observable(ABC):
    @abstractmethod
    def attach(self, observer: Observer) -> None: ...

    @abstractmethod
    def detach(self, observer: Observer) -> None: ...

    @abstractmethod
    def notify(self) -> None: ...


DEFAULT_KEY_MAP: dict[str, UserAction] = {action.key: action for action in UserAction}


class UserActionsMonitor(Observable):
    """Übersetzt Tasten in UserActions und benachrichtigt alle Observer."""

    def __init__(self, key_map: dict[str, UserAction] | None = None) -> None:
        self._observers: list[Observer] = []
        self._key_map = dict(DEFAULT_KEY_MAP if key_map is None else key_map)
        self._last_action: UserAction | None = None

    @property
    def observers(self) -> tuple[Observer, ...]:
        return tuple(self._observers)

    def attach(self, observer: Observer) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: Observer) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self) -> None:
        # Über eine Kopie iterieren: Observer melden sich während der
        # Benachrichtigung an oder ab (z. B. eingesammelte Coins, Levelwechsel).
        for observer in list(self._observers):
            if observer in self._observers:  # inzwischen abgemeldet -> überspringen
                observer.update(self)

    def on_key_pressed(self, key: str) -> None:
        action = self._key_map.get(key.lower())
        if action is None:
            return
        self._last_action = action
        self.notify()

    def get_last_action(self) -> UserAction | None:
        return self._last_action


class TileState(Observer):
    """Veränderlicher Zustand eines Tiles; hängt per Komposition am Tile."""

    def __init__(
        self,
        monitor: Observable,
        position: Position,
        status: TileStatus = TileStatus.ACTIVE,
    ) -> None:
        self._owner: Tile | None = None
        self._monitor = monitor
        self._subscribed = False
        self.position = position
        self.status = status
        self.subscribe()

    @property
    def owner(self) -> Tile | None:
        return self._owner

    @property
    def monitor(self) -> Observable:
        return self._monitor

    @property
    def is_subscribed(self) -> bool:
        return self._subscribed

    def bind(self, owner: Tile) -> None:
        self._owner = owner

    def update(self, observable: Observable) -> None:
        if self._owner is None or not isinstance(observable, UserActionsMonitor):
            return
        action = observable.get_last_action()
        if action is not None:
            self._owner.on_user_action(action)

    def subscribe(self) -> None:
        self._monitor.attach(self)
        self._subscribed = True

    def unsubscribe(self) -> None:
        self._monitor.detach(self)
        self._subscribed = False
