from pathlib import Path

import numpy as np
from PIL import Image

from alpha_batch.cli import build_parser, main


def test_cli_defaults_to_zbrush() -> None:
    args = build_parser().parse_args([])
    assert args.target == "zbrush"
    assert args.size is None
    assert args.frame is None


def test_cli_accepts_substance_options() -> None:
    for frame in ("fit", "crop"):
        args = build_parser().parse_args(
            ["--target", "substance", "--size", "4096", "--frame", frame]
        )
        assert args.target == "substance"
        assert args.size == 4096
        assert args.frame == frame


def test_cli_rejects_substance_only_options_for_zbrush(capsys) -> None:
    assert main(["--target", "zbrush", "--size", "1024"]) == 2
    assert "only valid with --target substance" in capsys.readouterr().out


def test_cli_substance_target_defaults_to_crop(tmp_path: Path) -> None:
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    Image.new("L", (10, 20), 255).save(input_dir / "portrait.png")

    assert main(
        [
            "--input", str(input_dir),
            "--output", str(tmp_path / "output"),
            "--failed", str(tmp_path / "failed"),
            "--method", "grayscale",
            "--edge-fade", "0",
            "--target", "substance",
            "--size", "1024",
        ]
    ) == 0

    with Image.open(tmp_path / "output" / "portrait.png") as output:
        pixels = np.asarray(output)
        assert output.size == (1024, 1024)
        assert np.all(pixels == 65535)
