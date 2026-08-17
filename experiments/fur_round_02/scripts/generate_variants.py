from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from alpha_batch.backends.detail_height import DetailHeightBackend
from alpha_batch.exporters import save_height_tiff_16bit, validate_height_map
from alpha_batch.image_io import load_image
from alpha_batch.models import AlphaOptions
from alpha_batch.presets import DetailPreset, get_preset


def main() -> int:
    experiment_dir = Path(__file__).resolve().parents[1]
    manifest = json.loads((experiment_dir / "manifest.json").read_text(encoding="utf-8"))
    workspace_dir = experiment_dir.parents[1]
    source_path = Path(manifest["source_path"])
    if not source_path.is_absolute():
        source_path = workspace_dir / source_path
    image = load_image(source_path)
    alpha_dir = experiment_dir / "alphas"
    alpha_dir.mkdir(parents=True, exist_ok=True)
    base = get_preset("fur")
    fixed = manifest["fixed_options"]
    options = AlphaOptions(
        preset="fur",
        strength=float(fixed["strength"]),
        invert=bool(fixed["invert"]),
        edge_fade=float(fixed["edge_fade"]),
    )
    backend = DetailHeightBackend()
    generated: list[dict[str, object]] = []

    for variant in manifest["variants"]:
        variant_id = variant["id"]
        alpha_path = alpha_dir / f"{variant_id}.tif"
        metadata_path = alpha_dir / f"{variant_id}.json"
        for path in (alpha_path, metadata_path):
            if path.exists():
                raise FileExistsError(f"Refusing to overwrite experiment artifact: {path}")

        preset = DetailPreset(
            denoise_sigma=base.denoise_sigma,
            illumination_sigma=base.illumination_sigma,
            detail_scales=tuple(float(value) for value in variant["detail_scales"]),
            detail_weights=tuple(float(value) for value in variant["detail_weights"]),
            percentile_low=base.percentile_low,
            percentile_high=base.percentile_high,
            edge_fade=base.edge_fade,
        )
        result = backend.generate_with_preset(image, options, preset)
        validate_height_map(result.height, image.size)
        save_height_tiff_16bit(result.height, alpha_path)
        metadata: dict[str, object] = {
            "variant_id": variant_id,
            "source_path": str(source_path.resolve()),
            "alpha_path": str(alpha_path.resolve()),
            "source_dimensions": list(image.size),
            "fixed_options": fixed,
            "backend_parameters": result.parameters,
            "height_dtype_before_export": str(result.height.dtype),
            "height_range_before_export": [float(result.height.min()), float(result.height.max())],
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        }
        metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        generated.append(metadata)
        print(f"Generated {variant_id}: {alpha_path}")

    summary_path = experiment_dir / "generated.json"
    if summary_path.exists():
        raise FileExistsError(f"Refusing to overwrite experiment summary: {summary_path}")
    summary_path.write_text(json.dumps({"generated": generated}, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
