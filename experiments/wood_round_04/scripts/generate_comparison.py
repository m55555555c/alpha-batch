from __future__ import annotations

import json
import sys
from pathlib import Path

from alpha_batch.backends.wood_height import WoodConfig, WoodHeightBackend
from alpha_batch.exporters import save_height_tiff_16bit, validate_height_map
from alpha_batch.image_io import load_image
from alpha_batch.models import AlphaOptions


CONFIGS = {
    "A_current": WoodConfig(
        denoise_sigma=1.3,
        illumination_sigma=80.0,
        detail_scales=(2.0, 6.0, 16.0, 40.0),
        detail_weights=(0.05, 0.15, 0.40, 0.40),
        base_gain=0.70,
        detail_gain=0.9,
    ),
    "B_richer_layers": WoodConfig(
        denoise_sigma=1.2,
        illumination_sigma=80.0,
        detail_scales=(1.5, 5.0, 14.0, 36.0),
        detail_weights=(0.08, 0.22, 0.42, 0.28),
        base_gain=0.65,
        detail_gain=1.05,
    ),
}


def main() -> int:
    experiment_dir = Path(__file__).resolve().parents[1]
    workspace_dir = experiment_dir.parents[1]
    manifest = json.loads((experiment_dir / "manifest.json").read_text(encoding="utf-8"))
    source = workspace_dir / manifest["source_dir"] / manifest["source_name"]
    image = load_image(source)
    values = manifest["options"]
    options = AlphaOptions(
        preset="wood_bark",
        strength=float(values["strength"]),
        invert=bool(values["invert"]),
        edge_fade=float(values["edge_fade"]),
    )
    alpha_dir = experiment_dir / "alphas"
    alpha_dir.mkdir(parents=True, exist_ok=True)
    backend = WoodHeightBackend()
    generated = []
    for label, config in CONFIGS.items():
        item_id = f"13_{source.stem}_{label}"
        alpha_path = alpha_dir / f"{item_id}.tif"
        metadata_path = alpha_dir / f"{item_id}.json"
        for path in (alpha_path, metadata_path):
            if path.exists():
                raise FileExistsError(f"Refusing to overwrite: {path}")
        result = backend.generate_with_config(image, options, config)
        validate_height_map(result.height, image.size)
        save_height_tiff_16bit(result.height, alpha_path)
        record = {
            "id": item_id,
            "source_name": source.name,
            "variant": label,
            "alpha_path": str(alpha_path.resolve()),
            "source_dimensions": list(image.size),
            "parameters": result.parameters,
        }
        metadata_path.write_text(json.dumps(record, indent=2), encoding="utf-8")
        generated.append(record)
        print(f"Generated {item_id}")
    (experiment_dir / "generated.json").write_text(
        json.dumps({"generated": generated}, indent=2), encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
