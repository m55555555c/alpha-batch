from __future__ import annotations

from pathlib import Path

import numpy as np

from alpha_batch.substance_exporter import save_height_png_16bit


SIZE = 1024


def circle_mask() -> np.ndarray:
    y, x = np.ogrid[:SIZE, :SIZE]
    center = (SIZE - 1) / 2
    radius = SIZE * 0.3
    return (x - center) ** 2 + (y - center) ** 2 <= radius**2


def generate(output_dir: Path) -> tuple[Path, ...]:
    output_dir.mkdir(parents=True, exist_ok=True)
    circle = circle_mask()

    black_circle = np.zeros((SIZE, SIZE), dtype=np.float32)
    black_circle[circle] = 1.0

    gray_circle = np.full((SIZE, SIZE), 0.5, dtype=np.float32)
    gray_circle[circle] = 1.0

    gradient = np.tile(
        np.linspace(0.0, 1.0, SIZE, dtype=np.float32), (SIZE, 1)
    )

    assets = (
        ("black_background_white_circle.png", black_circle),
        ("gray50_background_white_circle.png", gray_circle),
        ("grayscale_0_to_1_gradient.png", gradient),
    )
    paths: list[Path] = []
    for filename, height in assets:
        path = output_dir / filename
        save_height_png_16bit(height, path)
        paths.append(path)
    return tuple(paths)


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[1]
    for generated in generate(project_root / "validation" / "substance"):
        print(generated)
