from __future__ import annotations

import json
import sys
from pathlib import Path

from alpha_batch.backends.wood_height import WoodConfig, WoodHeightBackend
from alpha_batch.exporters import save_height_tiff_16bit, validate_height_map
from alpha_batch.image_io import load_image
from alpha_batch.models import AlphaOptions


def main() -> int:
    experiment_dir = Path(__file__).resolve().parents[1]
    workspace_dir = experiment_dir.parents[1]
    manifest = json.loads((experiment_dir / "manifest.json").read_text(encoding="utf-8"))
    source_dir = workspace_dir / manifest["source_dir"]
    alpha_dir = experiment_dir / "alphas"
    alpha_dir.mkdir(parents=True, exist_ok=True)
    values = manifest["options"]
    options = AlphaOptions(
        preset="wood",
        strength=float(values["strength"]),
        invert=bool(values["invert"]),
        edge_fade=float(values["edge_fade"]),
    )
    backend = WoodHeightBackend()
    generated: list[dict[str, object]] = []
    for source_name in manifest["source_names"]:
        source = source_dir / source_name
        image = load_image(source)
        for profile in manifest["profiles"]:
            item_id = f"{source.stem}_{profile['id']}"
            alpha_path = alpha_dir / f"{item_id}.tif"
            metadata_path = alpha_dir / f"{item_id}.json"
            for path in (alpha_path, metadata_path):
                if path.exists():
                    raise FileExistsError(f"Refusing to overwrite: {path}")
            config = WoodConfig(
                denoise_sigma=float(profile["denoise_sigma"]),
                illumination_sigma=float(profile["illumination_sigma"]),
                detail_scales=tuple(float(v) for v in profile["detail_scales"]),
                detail_weights=tuple(float(v) for v in profile["detail_weights"]),
                base_gain=float(profile["base_gain"]),
                detail_gain=float(profile["detail_gain"]),
            )
            result = backend.generate_with_config(image, options, config)
            validate_height_map(result.height, image.size)
            save_height_tiff_16bit(result.height, alpha_path)
            record = {
                "id": item_id,
                "source_name": source_name,
                "profile": profile["id"],
                "alpha_path": str(alpha_path.resolve()),
                "source_dimensions": list(image.size),
                "parameters": result.parameters,
            }
            metadata_path.write_text(json.dumps(record, indent=2), encoding="utf-8")
            generated.append(record)
            print(f"Generated {item_id}")
    summary = experiment_dir / "generated.json"
    if summary.exists():
        raise FileExistsError(f"Refusing to overwrite: {summary}")
    summary.write_text(json.dumps({"generated": generated}, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
