from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from alpha_batch.exporters import save_height_tiff_16bit, validate_height_map


def test_validation_rejects_nan_and_infinity() -> None:
    for invalid in (np.nan, np.inf):
        height = np.zeros((3, 4), dtype=np.float32)
        height[0, 0] = invalid
        with pytest.raises(ValueError, match="NaN or infinite"):
            validate_height_map(height, (4, 3))


def test_validation_rejects_non_float32() -> None:
    with pytest.raises(TypeError, match="float32"):
        validate_height_map(np.zeros((3, 4), dtype=np.float64), (4, 3))


def test_zbrush_tiff_export_pixels_remain_unchanged(tmp_path: Path) -> None:
    height = np.array([[0.0, 0.25, 0.5, 0.75, 1.0]], dtype=np.float32)
    path = tmp_path / "zbrush.tif"

    save_height_tiff_16bit(height, path)

    with Image.open(path) as image:
        pixels = np.asarray(image)
        assert image.size == (5, 1)
        assert image.tag_v2[258] == (16,)
        np.testing.assert_array_equal(
            pixels,
            np.rint(height * 65535.0).astype(np.uint16),
        )
