"""Tiles: die abstrakte Klasse Tile, alle konkreten Tiles und die TileFactory."""

from __future__ import annotations

import random
import time
from abc import ABC, abstractmethod
from collections import Counter
from typing import TYPE_CHECKING, ClassVar

from .datatypes import KeyColor, Position, TileStatus, TileType, UserAction
from .observer import Observable, TileState

if TYPE_CHECKING:
    from .game import GameContext
    from .world import Chamber, Frame


INITIAL_FIREWALLS = 10  # Würfe zu Spielbeginn
POTION_FIREWALLS = 3  # Würfe, die eine Energy-Potion auffüllt
FIREWALL_DAMAGE = 1
DROP_CHANCE = 0.3  # Wahrscheinlichkeit, dass ein besiegtes Monster einen Heiltrank hinterlässt
MIN_HEAL = 1
MAX_HEAL = 3
# Färbung des Herz-Bildes je Heilkraft: 1 HP weiß, 2 HP gelb, 3 HP dunkelblau
HEAL_TINTS: dict[int, KeyColor] = {
    1: KeyColor(0, saturation=0.0),
    2: KeyColor(30),
    3: KeyColor(120, value=0.6),
}
FIREWALL_RANGE = 3  # maximale Reichweite in Tiles
FIREWALL_STEP_TIME = 0.06  # Sekunden, die die Animation pro Tile braucht


class FirewallFlight:
    """Animation einer geworfenen Firewall (rein visuell, der Treffer ist sofort gewertet)."""

    def __init__(self, frame: Frame, path: list[Position]) -> None:
        self.frame = frame
        self.path = path
        self._start = time.monotonic()

    def current_position(self) -> Position | None:
        """Aktuelle Position der Firewall oder None, wenn der Flug beendet ist."""
        index = int((time.monotonic() - self._start) / FIREWALL_STEP_TIME)
        return self.path[index] if index < len(self.path) else None


class Tile(ABC):
    """Basisklasse aller Tiles. Der TileState wird per Konstruktor injiziert (DI)."""

    tile_type: ClassVar[TileType]
    image_name: ClassVar[str]

    def __init__(self, state: TileState, context: GameContext) -> None:
        self._state = state
        self._context = context
        state.bind(self)

    @property
    def state(self) -> TileState:
        return self._state

    def get_position(self) -> Position:
        return self._state.position

    def get_image_name(self) -> str:
        return self.image_name

    def get_tint(self) -> KeyColor | None:
        """Farbe, in die das Bild eingefärbt wird (None = Originalbild)."""
        return None

    def is_visible(self) -> bool:
        """Soll das Tile jetzt gezeichnet werden? (Creatures blinken nach einem Treffer.)"""
        return True

    @abstractmethod
    def is_passable(self) -> bool:
        """Kann ein Hero dieses Feld grundsätzlich betreten?"""

    @abstractmethod
    def interact(self, hero: Hero) -> bool:
        """Der Hero will das Feld betreten. True = er darf es betreten."""

    def on_user_action(self, action: UserAction) -> None:  # noqa: B027
        """Hook für Reaktionen auf Tastendrücke. Standard: keine Reaktion."""

    def remove(self) -> None:
        """Entfernt das Tile aus dem aktuellen Frame und meldet es ab."""
        self._context.current_frame().remove(self)
        self._state.unsubscribe()

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.get_position()})"


class Floor(Tile):
    tile_type = TileType.FLOOR
    image_name = "floor"

    def is_passable(self) -> bool:
        return True

    def interact(self, hero: Hero) -> bool:
        return True


class Wall(Tile):
    tile_type = TileType.WALL
    image_name = "wall"

    def is_passable(self) -> bool:
        return False

    def interact(self, hero: Hero) -> bool:
        return False


class Door(Tile):
    """Tür zu einer Kammer. Eine Tür ohne Kammer führt zurück zur Level-Karte.

    Eine Tür mit ``lock`` ist verschlossen (Status LOCKED) und öffnet sich nur mit einem
    Schlüssel derselben Farbe, der dabei verbraucht wird.
    """

    tile_type = TileType.DOOR
    image_name = "closed_door"

    def __init__(
        self,
        state: TileState,
        context: GameContext,
        chamber: Chamber | None = None,
        lock: KeyColor | None = None,
    ) -> None:
        super().__init__(state, context)
        self._chamber = chamber
        self._lock = lock
        if state.status is TileStatus.ACTIVE:
            state.status = TileStatus.CLOSED if lock is None else TileStatus.LOCKED

    @property
    def lock(self) -> KeyColor | None:
        return self._lock

    @property
    def is_locked(self) -> bool:
        return self._state.status is TileStatus.LOCKED

    def remove_lock(self) -> None:
        """Macht aus der verschlossenen Tür eine normale geschlossene Tür."""
        self._lock = None
        if self.is_locked:
            self._state.status = TileStatus.CLOSED

    def get_tint(self) -> KeyColor | None:
        return self._lock if self.is_locked else None

    @property
    def chamber(self) -> Chamber | None:
        return self._chamber

    @chamber.setter
    def chamber(self, chamber: Chamber | None) -> None:
        self._chamber = chamber

    def open(self) -> None:
        self._state.status = TileStatus.OPEN

    def get_image_name(self) -> str:
        return "open_door" if self._state.status is TileStatus.OPEN else "closed_door"

    def is_passable(self) -> bool:
        return self._state.status is TileStatus.OPEN

    def interact(self, hero: Hero) -> bool:
        if self._lock is not None and self.is_locked:
            if hero.use_key(self._lock):  # der passende Schlüssel wird verbraucht
                self.open()
        elif self._state.status is not TileStatus.OPEN:
            self.open()
        elif self._chamber is not None:
            self._context.enter_chamber(self)
        else:
            self._context.leave_chamber()
        # Der Hero bleibt stehen bzw. wird vom Spiel in den neuen Frame gesetzt.
        return False


class StairUp(Tile):
    tile_type = TileType.STAIR_UP
    image_name = "stairs_up"

    def is_passable(self) -> bool:
        return True

    def interact(self, hero: Hero) -> bool:
        self._context.change_level(-1)
        return False


class StairDown(Tile):
    tile_type = TileType.STAIR_DOWN
    image_name = "stairs_down"

    def is_passable(self) -> bool:
        return True

    def interact(self, hero: Hero) -> bool:
        self._context.change_level(+1)
        return False


class Trap(Tile):
    tile_type = TileType.TRAP
    image_name = "trap"

    def __init__(self, state: TileState, context: GameContext, damage: int = 1) -> None:
        super().__init__(state, context)
        self._damage = damage

    @property
    def damage(self) -> int:
        return self._damage

    def is_passable(self) -> bool:
        return True

    def interact(self, hero: Hero) -> bool:
        hero.take_damage(self._damage)
        self._state.status = TileStatus.TRIGGERED
        return True


class Potion(Tile):
    """Energy-Potion: füllt den Vorrat an Firewalls des Heroes auf."""

    tile_type = TileType.POTION
    image_name = "potion"

    def __init__(
        self,
        state: TileState,
        context: GameContext,
        firewalls: int = POTION_FIREWALLS,
    ) -> None:
        super().__init__(state, context)
        self._firewalls = firewalls

    @property
    def firewalls(self) -> int:
        return self._firewalls

    def is_passable(self) -> bool:
        return True

    def interact(self, hero: Hero) -> bool:
        hero.add_firewalls(self._firewalls)
        self._state.status = TileStatus.COLLECTED
        self.remove()
        return True


class Coin(Tile):
    tile_type = TileType.COIN
    image_name = "coin"

    def __init__(self, state: TileState, context: GameContext, value: int = 1) -> None:
        super().__init__(state, context)
        self._value = value

    @property
    def value(self) -> int:
        return self._value

    def is_passable(self) -> bool:
        return True

    def interact(self, hero: Hero) -> bool:
        hero.add_coins(self._value)
        self._state.status = TileStatus.COLLECTED
        self.remove()
        return True


class HealingPotion(Tile):
    """Heiltrank (Herz): stellt Lebenspunkte des Heroes wieder her; die Farbe zeigt die Heilkraft."""

    tile_type = TileType.HEALING_POTION
    image_name = "heart"

    def __init__(self, state: TileState, context: GameContext, heal: int = MIN_HEAL) -> None:
        super().__init__(state, context)
        if not MIN_HEAL <= heal <= MAX_HEAL:
            raise ValueError(f"Heilkraft {heal} liegt nicht in {MIN_HEAL}..{MAX_HEAL}")
        self._heal = heal

    @property
    def heal(self) -> int:
        return self._heal

    def get_tint(self) -> KeyColor:
        return HEAL_TINTS[self._heal]

    def is_passable(self) -> bool:
        return True

    def interact(self, hero: Hero) -> bool:
        hero.heal(self._heal)
        self._state.status = TileStatus.COLLECTED
        self.remove()
        return True


class Key(Tile):
    """Schlüssel einer bestimmten Farbe; der Hero trägt ihn in seinem Inventar."""

    tile_type = TileType.KEY
    image_name = "key"

    def __init__(self, state: TileState, context: GameContext, color: KeyColor) -> None:
        super().__init__(state, context)
        self._color = color

    @property
    def color(self) -> KeyColor:
        return self._color

    def get_tint(self) -> KeyColor:
        return self._color

    def is_passable(self) -> bool:
        return True

    def interact(self, hero: Hero) -> bool:
        hero.add_key(self._color)
        self._state.status = TileStatus.COLLECTED
        self.remove()
        return True


FLASH_DURATION = 0.4  # Sekunden, die eine Figur nach einem Treffer blinkt
FLASH_INTERVAL = 0.1  # Dauer einer Blinkphase (aus/an)


class Creature(Tile, ABC):
    """Gemeinsame Basis für bewegliche Figuren mit Lebenspunkten."""

    max_health: ClassVar[int] = 1

    def __init__(self, state: TileState, context: GameContext, health: int | None = None) -> None:
        super().__init__(state, context)
        self._health = self.max_health if health is None else health
        self._flash_start: float | None = None

    def flash(self) -> None:
        """Lässt die Figur kurz blinken (Rückmeldung bei einem Angriff)."""
        self._flash_start = time.monotonic()

    def is_visible(self) -> bool:
        if self._flash_start is None:
            return True
        elapsed = time.monotonic() - self._flash_start
        if elapsed >= FLASH_DURATION:
            self._flash_start = None
            return True
        return int(elapsed / FLASH_INTERVAL) % 2 == 1  # erst aus, dann an, ...

    @property
    def health(self) -> int:
        return self._health

    def move_to(self, target: Position) -> None:
        self._state.position = target

    def take_damage(self, amount: int) -> None:
        if amount < 0:
            raise ValueError("Schaden darf nicht negativ sein")
        self._health = max(0, self._health - amount)
        if self._health == 0:
            self._state.status = TileStatus.DEFEATED

    def heal(self, amount: int) -> None:
        """Stellt Lebenspunkte wieder her, höchstens bis max_health."""
        if amount < 0:
            raise ValueError("Heilung darf nicht negativ sein")
        self._health = min(self.max_health, self._health + amount)

    def is_alive(self) -> bool:
        return self._health > 0

    def is_passable(self) -> bool:
        return False


class Hero(Creature):
    tile_type = TileType.HERO
    image_name = "player"
    max_health = 5

    def __init__(
        self,
        state: TileState,
        context: GameContext,
        health: int | None = None,
        firewalls: int = INITIAL_FIREWALLS,
    ) -> None:
        super().__init__(state, context, health)
        self._coins = 0
        self._keys: Counter[KeyColor] = Counter()
        self._firewalls = firewalls
        self._flights: list[FirewallFlight] = []

    def active_firewalls(self, frame: Frame) -> list[Position]:
        """Positionen der gerade fliegenden Firewalls im gegebenen Frame."""
        positions = [(f, f.current_position()) for f in self._flights]
        self._flights = [f for f, pos in positions if pos is not None]
        return [pos for f, pos in positions if pos is not None and f.frame is frame]

    @property
    def firewalls(self) -> int:
        return self._firewalls

    def add_firewalls(self, amount: int) -> None:
        self._firewalls += amount

    def throw_firewall(self, action: UserAction) -> bool:
        """Wirft eine Firewall in Richtung der Aktion; True, wenn geworfen wurde.

        Die Firewall fliegt höchstens FIREWALL_RANGE Tiles geradeaus über begehbare
        Felder und trifft das erste Skeleton auf ihrem Weg; Wände, Türen usw.
        halten sie auf.
        """
        if self._firewalls <= 0:
            return False
        self._firewalls -= 1
        frame = self._context.current_frame()
        pos = self.get_position()
        path: list[Position] = []
        for _ in range(FIREWALL_RANGE):
            pos = Position(pos.x + action.dx, pos.y + action.dy)
            if not frame.is_inside(pos):
                break
            tile = frame.tile_at(pos)
            if isinstance(tile, Skeleton):
                path.append(pos)
                tile.hit_by_firewall()
                break
            if tile is not None and not tile.is_passable():
                break
            path.append(pos)
        if path:
            self._flights.append(FirewallFlight(frame, path))
        return True

    @property
    def coins(self) -> int:
        return self._coins

    def add_coins(self, amount: int) -> None:
        self._coins += amount

    @property
    def keys(self) -> dict[KeyColor, int]:
        """Gehaltene Schlüssel je Farbe (Kopie, in der Reihenfolge des Einsammelns)."""
        return dict(self._keys)

    def add_key(self, color: KeyColor) -> None:
        self._keys[color] += 1

    def has_key(self, color: KeyColor) -> bool:
        return self._keys[color] > 0

    def use_key(self, color: KeyColor) -> bool:
        """Verbraucht einen Schlüssel der Farbe; False, wenn keiner vorhanden ist."""
        if not self.has_key(color):
            return False
        self._keys[color] -= 1
        if self._keys[color] == 0:
            del self._keys[color]
        return True

    def on_user_action(self, action: UserAction) -> None:
        if not self.is_alive():
            return
        if action.is_throw:
            self.throw_firewall(action)
            return
        if not action.is_move:
            return
        frame = self._context.current_frame()
        target = self.get_position().moved(action)
        if not frame.is_inside(target):
            return  # der Hero bleibt im Rahmen des Frames
        tile = frame.tile_at(target)
        if tile is None or tile.interact(self):
            self.move_to(target)

    def interact(self, hero: Hero) -> bool:
        return False


class Skeleton(Creature):
    tile_type = TileType.SKELETON
    image_name = "skeleton"
    max_health = 2

    def __init__(
        self,
        state: TileState,
        context: GameContext,
        damage: int = 1,
        rng: random.Random | None = None,
        loot_factory: TileFactory | None = None,
    ) -> None:
        super().__init__(state, context)
        self._damage = damage
        self._rng = rng or random.Random()
        self._loot_factory = loot_factory

    @property
    def damage(self) -> int:
        return self._damage

    def _defeated(self) -> None:
        """Entfernt das Skeleton; mit Wahrscheinlichkeit DROP_CHANCE bleibt ein Heiltrank liegen."""
        position = self.get_position()
        frame = self._context.current_frame()
        self.remove()
        if self._loot_factory is not None and self._rng.random() < DROP_CHANCE:
            heal = max(MIN_HEAL, min(MAX_HEAL, self._damage))  # stärkere Monster: mehr Heilung
            frame.place(self._loot_factory.create(TileType.HEALING_POTION, position, heal=heal))

    def hit_by_firewall(self) -> None:
        self.take_damage(FIREWALL_DAMAGE)
        if self.is_alive():
            self.flash()
        else:
            self._defeated()

    def interact(self, hero: Hero) -> bool:
        """Kampf: der Hero schlägt zu, ein überlebendes Skelett schlägt zurück."""
        self.take_damage(1)
        if self.is_alive():
            self.flash()
            hero.take_damage(self._damage)
            hero.flash()
        else:
            self._defeated()
        return False

    def on_user_action(self, action: UserAction) -> None:
        """Nach jedem Zug ein Schritt auf ein zufälliges freies Nachbarfeld."""
        if not action.takes_turn or not self.is_alive():
            return
        frame = self._context.current_frame()
        if frame.tile_at(self.get_position()) is not self:
            return  # nicht im sichtbaren Frame
        hero = self._context.get_hero()
        hero_position = hero.get_position()
        own_position = self.get_position()
        # Chebyshev-Distanz: auch diagonal angrenzende Felder gelten als "direkt daneben"
        distance = max(
            abs(hero_position.x - own_position.x),
            abs(hero_position.y - own_position.y),
        )
        free = [p for p in own_position.neighbours() if frame.is_free(p)]
        if distance <= 1:
            hero.take_damage(self._damage)  # Hero steht direkt daneben: angreifen
            hero.flash()
        elif 2 <= distance <= 3 and free:
            # Auf den Hero zulaufen: das freie Nachbarfeld mit der kürzesten Distanz
            def dist_to_hero(p: Position) -> int:
                return abs(hero_position.x - p.x) + abs(hero_position.y - p.y)

            best = min(dist_to_hero(p) for p in free)
            frame.move(self, self._rng.choice([p for p in free if dist_to_hero(p) == best]))
        elif free:
            frame.move(self, self._rng.choice(free))


class TileFactory:
    """Erzeugt Tiles samt TileState und injiziert den Zustand (DI)."""

    _TYPES: ClassVar[dict[TileType, type[Tile]]] = {
        TileType.FLOOR: Floor,
        TileType.WALL: Wall,
        TileType.DOOR: Door,
        TileType.STAIR_UP: StairUp,
        TileType.STAIR_DOWN: StairDown,
        TileType.TRAP: Trap,
        TileType.COIN: Coin,
        TileType.POTION: Potion,
        TileType.HERO: Hero,
    }

    def __init__(
        self,
        monitor: Observable,
        context: GameContext,
        rng: random.Random | None = None,
    ) -> None:
        self._monitor = monitor
        self._context = context
        self._rng = rng or random.Random()

    def create(
        self,
        kind: TileType,
        position: Position,
        color: KeyColor | None = None,
        heal: int = MIN_HEAL,
    ) -> Tile:
        state = TileState(self._monitor, position)  # meldet sich beim Monitor an
        if kind is TileType.KEY:
            if color is None:
                state.unsubscribe()
                raise ValueError("Ein Key braucht eine Farbe")
            return Key(state, self._context, color)
        if kind is TileType.DOOR:
            return Door(state, self._context, lock=color)
        if kind is TileType.SKELETON:
            return Skeleton(state, self._context, rng=self._rng, loot_factory=self)
        if kind is TileType.HEALING_POTION:
            try:
                return HealingPotion(state, self._context, heal)
            except ValueError:
                state.unsubscribe()  # der TileState hat sich schon beim Monitor angemeldet
                raise
        return self._TYPES[kind](state, self._context)
