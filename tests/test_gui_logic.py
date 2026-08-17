from pathlib import Path

import pytest

from alpha_batch.gui_logic import (
    build_export_options,
    build_options,
    preset_choices_for_method,
    validate_selected_files,
)


def test_gui_defaults_build_expected_fur_options() -> None:
    options = build_options("fur", "0.8", False, "0.15")
    assert options.preset == "fur"
    assert options.strength == 0.8
    assert options.invert is False
    assert options.edge_fade == 0.15


@pytest.mark.parametrize("edge_fade", ["-0.01", "0.51", "invalid"])
def test_gui_rejects_invalid_edge_fade(edge_fade: str) -> None:
    with pytest.raises(ValueError):
        build_options("fur", "0.8", False, edge_fade)


def test_gui_validates_selected_images(tmp_path: Path) -> None:
    image = tmp_path / "sample.JPG"
    image.write_bytes(b"not opened during selection validation")
    assert validate_selected_files([image]) == (image,)


def test_gui_requires_at_least_one_image() -> None:
    with pytest.raises(ValueError, match="至少一張"):
        validate_selected_files([])


def test_wood_method_has_independent_presets() -> None:
    assert preset_choices_for_method("wood") == (
        "wood_grain",
        "wood_balanced",
        "wood_bark",
    )
    assert build_options("wood_bark", "0.8", False, "0.15").preset == "wood_bark"


def test_gui_builds_substance_export_options() -> None:
    options = build_export_options("substance", "2048", "crop")
    assert options.target == "substance"
    assert options.size == 2048
    assert options.frame == "crop"


@pytest.mark.parametrize("size", ["512", "invalid"])
def test_gui_rejects_invalid_substance_size(size: str) -> None:
    with pytest.raises(ValueError):
        build_export_options("substance", size, "fit")
