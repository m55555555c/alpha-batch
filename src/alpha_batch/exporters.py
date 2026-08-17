from __future__ import annotations

from pathlib import Path
from typing import Protocol

import numpy as np
from PIL import Image

from alpha_batch.models import HeightMap


class AlphaExporter(Protocol):
    extension: str

    def export(self, height: HeightMap, path: Path) -> None:
        """Write a normalized float32 height map to a target-specific file."""


def validate_height_map(height: HeightMap, expected_size: tuple[int, int]) -> None:
    if height.dtype != np.float32:
        raise TypeError(f"Height map must be float32, got {height.dtype}")
    if height.ndim != 2:
        raise ValueError("Height map must be single-channel")
    if height.shape != (expected_size[1], expected_size[0]):
        raise ValueError("Alpha backend changed image dimensions")
    if not np.isfinite(height).all():
        raise ValueError("Height map contains NaN or infinite values")
    if height.size and (float(height.min()) < 0.0 or float(height.max()) > 1.0):
        raise ValueError("Height map values must be between 0 and 1")


def save_height_tiff_16bit(height: HeightMap, path: Path) -> None:
    pixels = np.rint(np.clip(height, 0.0, 1.0) * 65535.0).astype(np.uint16)
    image = Image.fromarray(pixels)
    image.save(path, format="TIFF", compression="raw")


class ZBrushExporter:
    extension = ".tif"

    def export(self, height: HeightMap, path: Path) -> None:
        save_height_tiff_16bit(height, path)
