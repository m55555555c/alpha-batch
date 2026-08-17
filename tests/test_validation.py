from pathlib import Path

import pytest

from alpha_batch.validation import prepare_folders


def test_prepare_folders_creates_all_directories(tmp_path: Path) -> None:
    folders = tuple(tmp_path / name for name in ("input", "output", "failed"))

    prepare_folders(*folders)

    assert all(folder.is_dir() for folder in folders)


def test_prepare_folders_rejects_file_as_input(tmp_path: Path) -> None:
    input_path = tmp_path / "input"
    input_path.touch()

    with pytest.raises(ValueError, match="not a folder"):
        prepare_folders(input_path, tmp_path / "output", tmp_path / "failed")
