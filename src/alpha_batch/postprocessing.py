from __future__ import annotations

import numpy as np

from alpha_batch.models import HeightMap


def robust_normalize(values: HeightMap, low: float, high: float) -> HeightMap:
    if not np.isfinite(values).all():
        raise ValueError("Height map contains NaN or infinite values")
    lower, upper = np.percentile(values, (low, high))
    if not np.isfinite(lower) or not np.isfinite(upper) or upper <= lower:
        return np.full(values.shape, 0.5, dtype=np.float32)
    normalized = (values - np.float32(lower)) / np.float32(upper - lower)
    return np.asarray(np.clip(normalized, 0.0, 1.0), dtype=np.float32)


def apply_output_controls(
    height: HeightMap,
    strength: float,
    invert: bool,
    edge_fade: float,
) -> HeightMap:
    if strength < 0:
        raise ValueError("Strength must be zero or greater")
    if not 0.0 <= edge_fade <= 0.5:
        raise ValueError("Edge fade must be between 0 and 0.5")

    controlled = 0.5 + (height - 0.5) * np.float32(strength)
    controlled = np.clip(controlled, 0.0, 1.0)
    if invert:
        controlled = 1.0 - controlled

    if edge_fade > 0:
        rows, columns = height.shape
        y = np.minimum(np.arange(rows), np.arange(rows)[::-1])[:, None]
        x = np.minimum(np.arange(columns), np.arange(columns)[::-1])[None, :]
        fade_pixels = max(1.0, min(rows, columns) * edge_fade)
        mask = np.clip(np.minimum(y, x) / fade_pixels, 0.0, 1.0).astype(np.float32)
        mask = mask * mask * (3.0 - 2.0 * mask)
        controlled = 0.5 + (controlled - 0.5) * mask

    result = np.asarray(controlled, dtype=np.float32)
    if not np.isfinite(result).all():
        raise ValueError("Post-processing produced NaN or infinite values")
    return result
