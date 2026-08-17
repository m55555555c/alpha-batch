from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

HeightMap = NDArray[np.float32]
SUBSTANCE_SIZES = (1024, 2048, 4096)
DEFAULT_SUBSTANCE_SIZE = 2048
DEFAULT_SUBSTANCE_FRAME = "crop"


@dataclass(frozen=True)
class AlphaOptions:
    preset: str = "neutral"
    strength: float = 1.0
    invert: bool = False
    edge_fade: float | None = None


@dataclass(frozen=True)
class ExportOptions:
    target: str = "zbrush"
    size: int = DEFAULT_SUBSTANCE_SIZE
    frame: str = DEFAULT_SUBSTANCE_FRAME

    def __post_init__(self) -> None:
        if self.target not in {"zbrush", "substance"}:
            raise ValueError(f"Unknown export target '{self.target}'")
        if self.size not in SUBSTANCE_SIZES:
            raise ValueError("Substance size must be 1024, 2048, or 4096")
        if self.frame not in {"fit", "crop"}:
            raise ValueError("Substance framing must be 'fit' or 'crop'")


@dataclass(frozen=True)
class AlphaResult:
    height: HeightMap
    method: str
    parameters: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class Failure:
    source: Path
    copied_to: Path
    reason: str


@dataclass(frozen=True)
class BatchResult:
    outputs: tuple[Path, ...] = ()
    failures: tuple[Failure, ...] = ()

    @property
    def processed(self) -> int:
        return len(self.outputs)

    @property
    def failed(self) -> int:
        return len(self.failures)
