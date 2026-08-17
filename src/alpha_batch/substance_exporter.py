from __future__ import annotations

import math
import struct
from pathlib import Path

import numpy as np
from PIL import Image

from alpha_batch.models import (
    DEFAULT_SUBSTANCE_FRAME,
    DEFAULT_SUBSTANCE_SIZE,
    SUBSTANCE_SIZES,
    ExportOptions,
    HeightMap,
)


def _resize_float32(height: HeightMap, size: tuple[int, int]) -> HeightMap:
    if (height.shape[1], height.shape[0]) == size:
        return height.copy()
    image = Image.fromarray(height, mode="F")
    resized = image.resize(size, resample=Image.Resampling.LANCZOS)
    return np.asarray(np.clip(np.asarray(resized, dtype=np.float32), 0.0, 1.0), dtype=np.float32)


def frame_height_map(height: HeightMap, size: int, frame: str) -> HeightMap:
    """Frame an already-generated height map for a square Substance Alpha."""
    if height.dtype != np.float32 or height.ndim != 2:
        raise TypeError("Substance framing requires a 2D float32 height map")
    if size not in SUBSTANCE_SIZES:
        raise ValueError("Substance size must be 1024, 2048, or 4096")
    if frame not in {"fit", "crop"}:
        raise ValueError("Substance framing must be 'fit' or 'crop'")

    source_height, source_width = height.shape
    if source_width == 0 or source_height == 0:
        raise ValueError("Height map must not be empty")

    if frame == "fit":
        scale = min(size / source_width, size / source_height)
        resized_width = max(1, min(size, round(source_width * scale)))
        resized_height = max(1, min(size, round(source_height * scale)))
        resized = _resize_float32(height, (resized_width, resized_height))
        canvas = np.zeros((size, size), dtype=np.float32)
        left = (size - resized_width) // 2
        top = (size - resized_height) // 2
        canvas[top : top + resized_height, left : left + resized_width] = resized
        return canvas

    scale = max(size / source_width, size / source_height)
    resized_width = max(size, math.ceil(source_width * scale))
    resized_height = max(size, math.ceil(source_height * scale))
    resized = _resize_float32(height, (resized_width, resized_height))
    left = (resized_width - size) // 2
    top = (resized_height - size) // 2
    return np.asarray(resized[top : top + size, left : left + size], dtype=np.float32)


def save_height_png_16bit(height: HeightMap, path: Path) -> None:
    pixels = np.rint(np.clip(height, 0.0, 1.0) * 65535.0).astype(np.uint16)
    Image.fromarray(pixels).save(path, format="PNG")

    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise OSError(f"Substance export is not a valid PNG: {path}")
    width, height_px, bit_depth, color_type = struct.unpack(">IIBB", data[16:26])
    if (width, height_px) != (pixels.shape[1], pixels.shape[0]):
        raise OSError(f"Substance PNG dimensions do not match the height map: {path}")
    if bit_depth != 16 or color_type != 0:
        raise OSError(f"Substance PNG must be 16-bit grayscale: {path}")

    with Image.open(path) as reopened:
        reopened.load()
        decoded = np.asarray(reopened)
        if len(reopened.getbands()) != 1 or reopened.size != (width, height_px):
            raise OSError(f"Substance PNG verification failed: {path}")
        if not np.array_equal(decoded.astype(np.uint16), pixels):
            raise OSError(f"Substance PNG values changed during encoding: {path}")


class SubstanceExporter:
    extension = ".png"

    def __init__(
        self,
        size: int = DEFAULT_SUBSTANCE_SIZE,
        frame: str = DEFAULT_SUBSTANCE_FRAME,
    ) -> None:
        options = ExportOptions(target="substance", size=size, frame=frame)
        self.size = options.size
        self.frame = options.frame

    def export(self, height: HeightMap, path: Path) -> None:
        framed = frame_height_map(height, self.size, self.frame)
        save_height_png_16bit(framed, path)


def create_exporter(options: ExportOptions):
    if options.target == "zbrush":
        from alpha_batch.exporters import ZBrushExporter

        return ZBrushExporter()
    return SubstanceExporter(size=options.size, frame=options.frame)
