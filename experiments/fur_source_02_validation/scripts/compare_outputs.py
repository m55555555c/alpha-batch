from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image


def metrics(candidate: np.ndarray, reference: np.ndarray) -> dict[str, float | int]:
    difference = np.abs(candidate.astype(np.float64) - reference.astype(np.float64))
    return {
        "mean_absolute_difference": float(difference.mean()),
        "rmse": float(np.sqrt(np.mean(difference * difference))),
        "maximum_pixel_difference": int(difference.max()),
    }


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    workspace = root.parents[1]
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    baseline = manifest["existing_baseline"]
    paths = {
        "A_raw_grayscale": (root / "alphas/A_raw_grayscale.tif", root / "renders/A_raw_grayscale.png"),
        "B_base_only": (root / "alphas/B_base_only.tif", root / "renders/B_base_only.png"),
        baseline["id"]: (workspace / baseline["alpha_path"], workspace / baseline["render_path"]),
    }
    alphas = {key: np.asarray(Image.open(value[0]), dtype=np.uint16) for key, value in paths.items()}
    renders = {key: np.asarray(Image.open(value[1]).convert("L"), dtype=np.uint8) for key, value in paths.items()}
    ids = list(paths)
    report = {
        "method": {
            "renders": "absolute pixel difference after conversion to 8-bit luminance",
            "alphas": "absolute native 16-bit single-channel pixel difference",
            "references": [ids[0], ids[1]],
        },
        "paths": {key: {"alpha": str(value[0].resolve()), "render": str(value[1].resolve())} for key, value in paths.items()},
        "renders_8bit_luminance": {
            f"against_{reference}": {item: metrics(renders[item], renders[reference]) for item in ids}
            for reference in (ids[0], ids[1])
        },
        "alphas_16bit": {
            f"against_{reference}": {item: metrics(alphas[item], alphas[reference]) for item in ids}
            for reference in (ids[0], ids[1])
        },
    }
    (root / "comparison.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
