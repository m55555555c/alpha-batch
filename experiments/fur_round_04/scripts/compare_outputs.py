from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image


IDS = ["A_raw_grayscale", "B_base_only", "C_current_pipeline", "D_light_detail"]


def metrics(candidate: np.ndarray, reference: np.ndarray) -> dict[str, float | int]:
    difference = np.abs(candidate.astype(np.float64) - reference.astype(np.float64))
    return {
        "mean_absolute_difference": float(difference.mean()),
        "rmse": float(np.sqrt(np.mean(difference * difference))),
        "maximum_pixel_difference": int(difference.max()),
    }


def comparisons(arrays: dict[str, np.ndarray]) -> dict[str, dict[str, dict[str, float | int]]]:
    return {
        f"against_{reference}": {item: metrics(arrays[item], arrays[reference]) for item in IDS}
        for reference in (IDS[0], IDS[1])
    }


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    renders = {item: np.asarray(Image.open(root / "renders" / f"{item}.png").convert("L"), dtype=np.uint8) for item in IDS}
    alphas = {item: np.asarray(Image.open(root / "alphas" / f"{item}.tif"), dtype=np.uint16) for item in IDS}
    report = {
        "method": {
            "renders": "absolute pixel difference after conversion to 8-bit luminance",
            "alphas": "absolute native 16-bit single-channel pixel difference",
            "references": [IDS[0], IDS[1]],
        },
        "renders_8bit_luminance": comparisons(renders),
        "alphas_16bit": comparisons(alphas),
    }
    (root / "comparison.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
