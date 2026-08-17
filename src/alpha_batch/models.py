from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

HeightMap = NDArray[np.float32]


@dataclass(frozen=True)
class AlphaOptions:
    preset: str = "neutral"
    strength: float = 1.0
    invert: bool = False
    edge_fade: float | None = None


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
