"""Konfiguration: Größe des Frames aus Umgebungsvariablen (später per Formular)."""

from __future__ import annotations

import os
from abc import ABC, abstractmethod
from dataclasses import dataclass

DEFAULT_FRAME_SIZE = 640  # Pixel


@dataclass(frozen=True)
class GameConfig:
    frame_width: int = DEFAULT_FRAME_SIZE  # Pixel
    frame_height: int = DEFAULT_FRAME_SIZE  # Pixel
    columns: int = 10  # Tiles
    rows: int = 10  # Tiles
    level_count: int = 5

    def __post_init__(self) -> None:
        for name in ("columns", "rows", "level_count"):
            if getattr(self, name) < 1:
                raise ValueError(f"{name} muss mindestens 1 sein")
        if self.frame_width < self.columns or self.frame_height < self.rows:
            raise ValueError(
                f"Frame {self.frame_width}x{self.frame_height} px ist zu klein "
                f"für {self.columns}x{self.rows} Tiles"
            )

    def tile_width(self) -> int:
        return self.frame_width // self.columns

    def tile_height(self) -> int:
        return self.frame_height // self.rows


class ConfigProvider(ABC):
    @abstractmethod
    def load(self) -> GameConfig: ...


class EnvConfigProvider(ConfigProvider):
    """Liest FRAME_WIDTH und FRAME_HEIGHT (in Pixeln) aus der Umgebung."""

    def __init__(self, default_size: int = DEFAULT_FRAME_SIZE) -> None:
        self._default_size = default_size

    def load(self) -> GameConfig:
        return GameConfig(
            frame_width=self._read("FRAME_WIDTH"),
            frame_height=self._read("FRAME_HEIGHT"),
        )

    def _read(self, name: str) -> int:
        raw = os.environ.get(name, "").strip()
        if not raw:
            return self._default_size
        try:
            value = int(raw)
        except ValueError:
            raise ValueError(
                f"{name} muss eine ganze Zahl sein, nicht {raw!r}"
            ) from None
        if value <= 0:
            raise ValueError(f"{name} muss positiv sein, nicht {value}")
        return value


class FormConfigProvider(ConfigProvider):
    """Geplant: Größe über ein Formular beim Spielstart (spätere Projektphase)."""

    def load(self) -> GameConfig:
        raise NotImplementedError(
            "FormConfigProvider ist für eine spätere Projektphase geplant"
        )
