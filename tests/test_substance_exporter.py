from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from alpha_batch.substance_exporter import (
    SubstanceExporter,
    frame_height_map,
    save_height_png_16bit,
)


def circle_height(shape: tuple[int, int], radius: float) -> np.ndarray:
    rows, columns = shape
    y, x = np.ogrid[:rows, :columns]
    mask = (x - (columns - 1) / 2) ** 2 + (y - (rows - 1) / 2) ** 2 <= radius**2
    return mask.astype(np.float32)


def active_bounds(height: np.ndarray) -> tuple[int, int]:
    rows, columns = np.where(height > 0.5)
    return columns.max() - columns.min() + 1, rows.max() - rows.min() + 1


@pytest.mark.parametrize("shape", [(80, 40), (40, 80), (64, 64)])
@pytest.mark.parametrize("frame", ["fit", "crop"])
def test_framing_outputs_requested_square_without_distorting_circle(
    shape: tuple[int, int], frame: str
) -> None:
    source = circle_height(shape, radius=min(shape) / 4)

    framed = frame_height_map(source, 1024, frame)

    width, height = active_bounds(framed)
    assert framed.dtype == np.float32
    assert framed.shape == (1024, 1024)
    assert abs(width - height) <= 2


def test_fit_preserves_portrait_and_landscape_with_black_centered_padding() -> None:
    portrait = np.ones((80, 40), dtype=np.float32)
    landscape = np.ones((40, 80), dtype=np.float32)

    portrait_fit = frame_height_map(portrait, 1024, "fit")
    landscape_fit = frame_height_map(landscape, 1024, "fit")

    assert np.all(portrait_fit[:, :256] == 0.0)
    assert np.all(portrait_fit[:, 768:] == 0.0)
    assert np.all(portrait_fit[:, 256:768] == 1.0)
    assert np.all(landscape_fit[:256, :] == 0.0)
    assert np.all(landscape_fit[768:, :] == 0.0)
    assert np.all(landscape_fit[256:768, :] == 1.0)


def test_fit_padding_is_black_and_is_not_derived_from_content_values() -> None:
    for content_value in (0.0, 0.5, 1.0):
        source = np.full((80, 40), content_value, dtype=np.float32)
        framed = frame_height_map(source, 1024, "fit")
        assert framed[0, 0] == 0.0
        assert framed[512, 512] == pytest.approx(content_value, abs=1e-6)


@pytest.mark.parametrize("frame", ["fit", "crop"])
def test_square_height_at_requested_size_keeps_float32_pixels(frame: str) -> None:
    source = np.tile(
        np.linspace(0.0, 1.0, 1024, dtype=np.float32), (1024, 1)
    )

    framed = frame_height_map(source, 1024, frame)

    assert framed.dtype == np.float32
    np.testing.assert_array_equal(framed, source)


def test_crop_fills_canvas_and_center_crops() -> None:
    source = np.zeros((80, 40), dtype=np.float32)
    source[30:50, 10:30] = 1.0

    cropped = frame_height_map(source, 1024, "crop")

    assert cropped.shape == (1024, 1024)
    width, height = active_bounds(cropped)
    assert abs(width - height) <= 2
    assert 450 <= width <= 550


def test_writes_real_single_channel_16bit_png_and_reopens_it(tmp_path: Path) -> None:
    height = np.tile(np.linspace(0.0, 1.0, 1024, dtype=np.float32), (1024, 1))
    path = tmp_path / "gradient.png"

    save_height_png_16bit(height, path)

    data = path.read_bytes()
    assert data[24] == 16  # IHDR bit depth
    assert data[25] == 0  # IHDR grayscale color type
    with Image.open(path) as image:
        pixels = np.asarray(image)
        assert image.size == (1024, 1024)
        assert len(image.getbands()) == 1
        assert int(pixels.max()) == 65535
        assert np.unique(pixels).size > 256


def test_substance_exporter_defaults_to_crop() -> None:
    exporter = SubstanceExporter()
    assert exporter.size == 2048
    assert exporter.frame == "crop"


@pytest.mark.parametrize("size", [1024, 2048, 4096])
def test_substance_exporter_uses_requested_resolution(tmp_path: Path, size: int) -> None:
    path = tmp_path / f"alpha_{size}.png"
    SubstanceExporter(size=size, frame="fit").export(
        np.ones((2, 1), dtype=np.float32), path
    )

    with Image.open(path) as image:
        assert image.size == (size, size)
