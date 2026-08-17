from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter

from alpha_batch.exporters import save_height_tiff_16bit, validate_height_map
from alpha_batch.image_io import load_image
from alpha_batch.postprocessing import apply_output_controls, robust_normalize
from alpha_batch.preprocessing import denoise_luminance, image_to_luminance
from alpha_batch.presets import get_preset


def main() -> int:
    experiment_dir = Path(__file__).resolve().parents[1]
    workspace_dir = experiment_dir.parents[1]
    manifest = json.loads((experiment_dir / "manifest.json").read_text(encoding="utf-8"))
    source = workspace_dir / manifest["source_path"]
    image = load_image(source)
    preset = get_preset("fur")
    fixed = manifest["fixed_options"]

    luminance = image_to_luminance(image)
    denoised = denoise_luminance(luminance, preset.denoise_sigma)
    illumination = gaussian_filter(denoised, sigma=preset.illumination_sigma, mode="reflect")
    base = np.asarray(denoised - illumination, dtype=np.float32)
    multiscale = np.zeros_like(denoised, dtype=np.float32)
    for scale, weight in zip(preset.detail_scales, preset.detail_weights, strict=True):
        fine = gaussian_filter(denoised, sigma=scale, mode="reflect")
        coarse = gaussian_filter(denoised, sigma=scale * 2.0, mode="reflect")
        multiscale += np.asarray((fine - coarse) * weight, dtype=np.float32)

    alpha_dir = experiment_dir / "alphas"
    alpha_dir.mkdir(parents=True, exist_ok=True)
    generated = []
    for variant in manifest["variants"]:
        variant_id = variant["id"]
        alpha_path = alpha_dir / f"{variant_id}.tif"
        metadata_path = alpha_dir / f"{variant_id}.json"
        for path in (alpha_path, metadata_path):
            if path.exists():
                raise FileExistsError(f"Refusing to overwrite experiment artifact: {path}")
        signal = np.asarray(
            base * float(variant["base_gain"])
            + multiscale * float(variant["detail_gain"]),
            dtype=np.float32,
        )
        height = robust_normalize(signal, preset.percentile_low, preset.percentile_high)
        height = apply_output_controls(
            height, float(fixed["strength"]), bool(fixed["invert"]), float(fixed["edge_fade"])
        )
        validate_height_map(height, image.size)
        save_height_tiff_16bit(height, alpha_path)
        metadata = {
            "variant_id": variant_id,
            "source_path": str(source.resolve()),
            "alpha_path": str(alpha_path.resolve()),
            "source_dimensions": list(image.size),
            "fixed_options": fixed,
            "parameters": {
                "base_gain": float(variant["base_gain"]),
                "detail_gain": float(variant["detail_gain"]),
                "denoise_sigma": preset.denoise_sigma,
                "illumination_sigma": preset.illumination_sigma,
                "detail_scales": preset.detail_scales,
                "detail_weights": preset.detail_weights,
                "percentiles": [preset.percentile_low, preset.percentile_high],
            },
            "height_dtype_before_export": str(height.dtype),
            "height_finite": bool(np.isfinite(height).all()),
            "height_range_before_export": [float(height.min()), float(height.max())],
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        }
        metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        generated.append(metadata)
        print(f"Generated {variant_id}")
    (experiment_dir / "generated.json").write_text(
        json.dumps({"generated": generated}, indent=2), encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
