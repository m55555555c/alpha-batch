from pathlib import Path

import numpy as np
import pytest

from alpha_batch.exporters import validate_height_map


def test_validation_rejects_nan_and_infinity() -> None:
    for invalid in (np.nan, np.inf):
        height = np.zeros((3, 4), dtype=np.float32)
        height[0, 0] = invalid
        with pytest.raises(ValueError, match="NaN or infinite"):
            validate_height_map(height, (4, 3))


def test_validation_rejects_non_float32() -> None:
    with pytest.raises(TypeError, match="float32"):
        validate_height_map(np.zeros((3, 4), dtype=np.float64), (4, 3))
