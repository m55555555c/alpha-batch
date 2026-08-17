from pathlib import Path

from alpha_batch.image_io import find_images, unique_path


def test_finds_only_supported_images_case_insensitively(tmp_path: Path) -> None:
    for name in ("a.JPG", "b.jpeg", "c.png", "notes.txt"):
        (tmp_path / name).touch()

    assert [path.name for path in find_images(tmp_path)] == ["a.JPG", "b.jpeg", "c.png"]


def test_unique_path_adds_numeric_suffix(tmp_path: Path) -> None:
    (tmp_path / "photo.png").touch()
    (tmp_path / "photo_2.png").touch()

    assert unique_path(tmp_path, "photo.png").name == "photo_3.png"
