from pathlib import Path


def prepare_folders(input_dir: Path, output_dir: Path, failed_dir: Path) -> None:
    if input_dir.exists() and not input_dir.is_dir():
        raise ValueError(f"Input path is not a folder: {input_dir}")
    input_dir.mkdir(parents=True, exist_ok=True)

    for folder in (output_dir, failed_dir):
        if folder.exists() and not folder.is_dir():
            raise ValueError(f"Path is not a folder: {folder}")
        folder.mkdir(parents=True, exist_ok=True)
