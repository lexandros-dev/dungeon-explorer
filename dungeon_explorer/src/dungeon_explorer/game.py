"""Spielsteuerung: GameContext, Game (Game-Loop) und GameWindow (OpenCV)."""

from __future__ import annotations

import random
from abc import ABC, abstractmethod
from collections.abc import Mapping, Sequence
from pathlib import Path

import cv2
import numpy as np

from .assets import TILE_PATH, ensure_tiles
from .config import ConfigProvider, GameConfig
from .datatypes import GameStatus, Position, TileType, UserAction
from .observer import Observable, Observer, UserActionsMonitor
from .tiles import Door, Hero, TileFactory
from .world import Dungeon, Frame, LevelFactory

GAME_TITLE = "Dungeon Explorer"
REQUIRED_IMAGES = frozenset(
    {
        "floor",
        "wall",
        "closed_door",
        "open_door",
        "stairs_up",
        "stairs_down",
        "trap",
        "coin",
        "fireball",
        "potion",
        "skeleton",
        "player",
    }
)


class GameContext(ABC):
    """Schmale Schnittstelle, über die Tiles das Spiel beeinflussen."""

    @abstractmethod
    def current_frame(self) -> Frame: ...

    @abstractmethod
    def change_level(self, step: int) -> None: ...

    @abstractmethod
    def enter_chamber(self, door: Door) -> None: ...

    @abstractmethod
    def leave_chamber(self) -> None: ...

    @abstractmethod
    def end_game(self, status: GameStatus) -> None: ...

    @abstractmethod
    def get_hero(self) -> Hero: ...


class Game(Observer, GameContext):
    def __init__(
        self,
        provider: ConfigProvider,
        window: GameWindow | None = None,
        rng: random.Random | None = None,
        layouts: Mapping[int, Sequence[str]] | None = None,
    ) -> None:
        self._config = provider.load()
        self._window = window
        self._status = GameStatus.RUNNING
        self._return_position: Position | None = None

        self._monitor = UserActionsMonitor()
        self._monitor.attach(self)  # für QUIT
        rng = rng or random.Random()
        tile_factory = TileFactory(self._monitor, self, rng)
        # Der Hero meldet sich vor den Level-Tiles an und zieht daher als Erster.
        hero = tile_factory.create(TileType.HERO, Position(0, 0))
        assert isinstance(hero, Hero)
        self._hero = hero
        level_factory = LevelFactory(
            tile_factory, rng, self._config.columns, self._config.rows, layouts
        )
        self._dungeon = Dungeon(level_factory, self._config.level_count)
        self._hero.move_to(self._dungeon.current_level().start_position)

    @property
    def config(self) -> GameConfig:
        return self._config

    @property
    def monitor(self) -> UserActionsMonitor:
        return self._monitor

    @property
    def dungeon(self) -> Dungeon:
        return self._dungeon

    @property
    def hero(self) -> Hero:
        return self._hero

    @property
    def status(self) -> GameStatus:
        return self._status

    # ------------------------------------------------------------ Game-Loop
    def run(self) -> None:
        window = self._window or GameWindow(self._config)
        self._window = window
        try:
            while self._status is GameStatus.RUNNING:
                window.draw(self.current_frame(), self._hero, self.hud_text())
                key = window.read_key()
                if key:
                    self.handle_key(key)
            if self._status is GameStatus.GAME_OVER:
                window.draw(self.current_frame(), self._hero, self.hud_text())
                window.read_key(2000)
        finally:
            window.close()

    def handle_key(self, key: str) -> None:
        if self._status is not GameStatus.RUNNING:
            return
        self._monitor.on_key_pressed(key)
        if self._status is GameStatus.RUNNING and not self._hero.is_alive():
            self.end_game(GameStatus.GAME_OVER)

    def hud_text(self) -> str:
        text = (
            f"Level {self._dungeon.current_level().number}/{self._dungeon.level_count}"
            f"   HP {self._hero.health}   Coins {self._hero.coins}"
            f"   Firewalls {self._hero.firewalls}"
        )
        if self._status is GameStatus.GAME_OVER:
            text += "   GAME OVER"
        return text

    # ------------------------------------------------------------ Observer
    def update(self, observable: Observable) -> None:
        if (
            isinstance(observable, UserActionsMonitor)
            and observable.get_last_action() is UserAction.QUIT
        ):
            self.end_game(GameStatus.EXITED)

    # ------------------------------------------------------------ GameContext
    def current_frame(self) -> Frame:
        return self._dungeon.current_level().get_active_frame()

    def change_level(self, step: int) -> None:
        if step > 0 and not self._dungeon.is_last():
            level = self._dungeon.descend()
            arrival = level.stair_up
        elif step < 0 and not self._dungeon.is_first():
            level = self._dungeon.ascend()
            arrival = level.stair_down
        else:
            return
        # Der Hero steht nach dem Wechsel auf der Gegen-Treppe des neuen Levels.
        self._hero.move_to(arrival.get_position() if arrival else level.start_position)

    def enter_chamber(self, door: Door) -> None:
        if door.chamber is None:
            return
        self._return_position = self._hero.get_position()
        self._dungeon.current_level().enter_chamber(door)
        self._hero.move_to(door.chamber.entry_position())

    def leave_chamber(self) -> None:
        self._dungeon.current_level().leave_chamber()
        if self._return_position is not None:
            self._hero.move_to(self._return_position)
            self._return_position = None

    def end_game(self, status: GameStatus) -> None:
        self._status = status

    def get_hero(self) -> Hero:
        return self._hero


class GameWindow:
    """Zeichnet einen Frame mit OpenCV und liest die Tastatur."""

    def __init__(
        self, config: GameConfig, title: str = GAME_TITLE, tile_path: Path = TILE_PATH
    ) -> None:
        self._title = title
        self._width = config.frame_width
        self._height = config.frame_height
        self._tile_width = config.tile_width()
        self._tile_height = config.tile_height()
        self._images: dict[str, np.ndarray] = {}
        self._was_visible = False
        if tile_path == TILE_PATH:
            ensure_tiles(tile_path)
        self._load_images(tile_path)

    def render(self, frame: Frame, hero: Hero, hud_text: str = "") -> np.ndarray:
        canvas = np.zeros((self._height, self._width, 3), np.uint8)
        for y in range(frame.rows):
            for x in range(frame.columns):
                self._blit(canvas, Position(x, y), "floor")
        for tile in frame:
            if tile.is_visible():
                self._blit(canvas, tile.get_position(), tile.get_image_name())
        if hero.is_visible():
            self._blit(canvas, hero.get_position(), hero.get_image_name())
        for pos in hero.active_firewalls(frame):
            self._blit(canvas, pos, "fireball")
        if hud_text:  # halbtransparente Statuszeile
            bar = canvas[0:24]
            bar[:] = (bar * 0.35).astype(np.uint8)
            cv2.putText(
                canvas,
                hud_text,
                (8, 17),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1,
                cv2.LINE_AA,
            )
        return canvas

    def draw(self, frame: Frame, hero: Hero, hud_text: str = "") -> None:
        cv2.imshow(self._title, self.render(frame, hero, hud_text))

    def read_key(self, delay_ms: int = 30) -> str | None:
        code = cv2.waitKey(delay_ms)
        if self._window_closed():
            return UserAction.QUIT.key  # Fenster per Klick geschlossen
        if code == -1:
            return None
        return chr(code & 0xFF)

    def close(self) -> None:
        cv2.destroyAllWindows()

    def _window_closed(self) -> bool:
        # Nur auswerten, wenn das Backend die Eigenschaft unterstützt (einmal sichtbar war).
        try:
            visible = cv2.getWindowProperty(self._title, cv2.WND_PROP_VISIBLE)
        except cv2.error:
            return self._was_visible
        if visible >= 1:
            self._was_visible = True
            return False
        return self._was_visible

    def _load_images(self, path: Path) -> None:
        size = (self._tile_width, self._tile_height)
        for name in REQUIRED_IMAGES:
            image = cv2.imread(str(path / f"{name}.png"), cv2.IMREAD_UNCHANGED)
            if image is None:
                raise FileNotFoundError(f"Bild fehlt: {path / (name + '.png')}")
            if image.ndim == 2:
                image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGRA)
            elif image.shape[2] == 3:
                image = cv2.cvtColor(image, cv2.COLOR_BGR2BGRA)
            self._images[name] = cv2.resize(
                image, size, interpolation=cv2.INTER_NEAREST
            )

    def _blit(self, canvas: np.ndarray, pos: Position, name: str) -> None:
        image = self._images[name]
        x0, y0 = pos.x * self._tile_width, pos.y * self._tile_height
        region = canvas[y0 : y0 + self._tile_height, x0 : x0 + self._tile_width]
        alpha = image[..., 3:4].astype(np.float32) / 255.0
        region[:] = (image[..., :3] * alpha + region * (1.0 - alpha)).astype(np.uint8)
