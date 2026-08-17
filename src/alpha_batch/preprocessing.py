from __future__ import annotations

import numpy as np
from numpy.typing import NDArray
from PIL import Image
from scipy.ndimage import gaussian_filter

from alpha_batch.models import HeightMap


def image_to_luminance(image: Image.Image) -> HeightMap:
    rgb: NDArray[np.float32] = np.asarray(image.convert("RGB"), dtype=np.float32) / 255.0
    luminance = rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722
    return np.asarray(luminance, dtype=np.float32)


def denoise_luminance(luminance: HeightMap, sigma: float) -> HeightMap:
    if sigma <= 0:
        return luminance.copy()
    return np.asarray(gaussian_filter(luminance, sigma=sigma, mode="reflect"), dtype=np.float32)
