from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image


def metrics(candidate: np.ndarray, baseline: np.ndarray) -> dict[str, float | int]:
    difference = np.abs(candidate.astype(np.float64) - baseline.astype(np.float64))
    return {
        "mean_absolute_difference": float(difference.mean()),
        "rmse": float(np.sqrt(np.mean(difference * difference))),
        "maximum_pixel_difference": int(difference.max()),
    }


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    ids = [
        "A_base100_detail100", "B_base050_detail200",
        "C_base025_detail300", "D_base000_detail100",
    ]
    render_arrays = {
        item: np.asarray(Image.open(root / "renders" / f"{item}.png").convert("L"), dtype=np.uint8)
        for item in ids
    }
    alpha_arrays = {
        item: np.asarray(Image.open(root / "alphas" / f"{item}.tif"), dtype=np.uint16)
        for item in ids
    }
    report = {
        "method": {
            "renders": "absolute pixel difference after conversion to 8-bit luminance, matching Round 02",
            "alphas": "absolute native 16-bit single-channel pixel difference",
            "baseline": ids[0],
        },
        "renders_8bit_luminance": {item: metrics(render_arrays[item], render_arrays[ids[0]]) for item in ids},
        "alphas_16bit": {item: metrics(alpha_arrays[item], alpha_arrays[ids[0]]) for item in ids},
    }
    (root / "comparison.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
