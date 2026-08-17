from pathlib import Path

import numpy as np
from PIL import Image

from alpha_batch.models import AlphaOptions, AlphaResult
from alpha_batch.pipeline import process_batch
from alpha_batch.substance_exporter import SubstanceExporter


class ConstantBackend:
    name = "constant"

    def generate(self, image: Image.Image, options: AlphaOptions) -> AlphaResult:
        width, height = image.size
        values = np.linspace(0.0, 1.0, width * height, dtype=np.float32)
        return AlphaResult(values.reshape(height, width), self.name)


class FailingBackend:
    name = "failing"

    def generate(self, image: Image.Image, options: AlphaOptions) -> AlphaResult:
        raise RuntimeError("deliberate test failure")


def make_image(path: Path, size: tuple[int, int] = (13, 7)) -> None:
    Image.new("RGB", size, "blue").save(path)


def test_processes_image_as_full_resolution_16bit_grayscale_tiff(
    tmp_path: Path,
) -> None:
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    make_image(input_dir / "sample.jpg", (20, 20))

    result = process_batch(
        input_dir,
        tmp_path / "output",
        tmp_path / "failed",
        ConstantBackend(),
        AlphaOptions(),
    )

    assert result.processed == 1
    assert result.failed == 0
    output_path = tmp_path / "output" / "sample.tif"
    with Image.open(output_path) as output:
        pixels = np.asarray(output)
        assert output.size == (20, 20)
        assert len(output.getbands()) == 1
        assert output.tag_v2[258] == (16,)
        assert pixels.dtype == np.uint16
        assert np.unique(pixels).size > 256


def test_does_not_overwrite_existing_output(tmp_path: Path) -> None:
    input_dir = tmp_path / "input"
    output_dir = tmp_path / "output"
    input_dir.mkdir()
    output_dir.mkdir()
    make_image(input_dir / "sample.png")
    existing = output_dir / "sample.tif"
    existing.write_bytes(b"keep me")

    result = process_batch(
        input_dir,
        output_dir,
        tmp_path / "failed",
        ConstantBackend(),
        AlphaOptions(),
    )

    assert result.outputs == (output_dir / "sample_2.tif",)
    assert existing.read_bytes() == b"keep me"


def test_copies_unchanged_source_and_reports_reason_on_error(tmp_path: Path) -> None:
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    source = input_dir / "broken.jpg"
    make_image(source)
    original_bytes = source.read_bytes()

    result = process_batch(
        input_dir,
        tmp_path / "output",
        tmp_path / "failed",
        FailingBackend(),
        AlphaOptions(),
    )

    assert result.processed == 0
    assert result.failed == 1
    assert "RuntimeError: deliberate test failure" == result.failures[0].reason
    assert source.read_bytes() == original_bytes
    assert (tmp_path / "failed" / "broken.jpg").read_bytes() == original_bytes


def test_substance_framing_happens_after_backend_generation(tmp_path: Path) -> None:
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    make_image(input_dir / "portrait.png", (20, 40))
    backend = ConstantBackend()

    result = process_batch(
        input_dir,
        tmp_path / "output",
        tmp_path / "failed",
        backend,
        AlphaOptions(),
        SubstanceExporter(size=1024, frame="fit"),
    )

    assert result.outputs == (tmp_path / "output" / "portrait.png",)
    with Image.open(result.outputs[0]) as output:
        assert output.size == (1024, 1024)
        pixels = np.asarray(output)
        assert np.all(pixels[:, :256] == 0)
        assert np.all(pixels[:, 768:] == 0)
