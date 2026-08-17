from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from alpha_batch.backends.base import create_backend
from alpha_batch.exporters import save_height_tiff_16bit, validate_height_map
from alpha_batch.image_io import load_image
from alpha_batch.models import AlphaOptions


def main() -> int:
    experiment_dir = Path(__file__).resolve().parents[1]
    manifest_path = experiment_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    workspace_dir = experiment_dir.parents[1]
    source_path = Path(manifest["source_path"])
    if not source_path.is_absolute():
        source_path = workspace_dir / source_path
    image = load_image(source_path)
    alpha_dir = experiment_dir / "alphas"
    alpha_dir.mkdir(parents=True, exist_ok=True)

    generated: list[dict[str, object]] = []
    for variant in manifest["variants"]:
        variant_id = variant["id"]
        alpha_path = alpha_dir / f"{variant_id}.tif"
        metadata_path = alpha_dir / f"{variant_id}.json"
        for path in (alpha_path, metadata_path):
            if path.exists():
                raise FileExistsError(f"Refusing to overwrite experiment artifact: {path}")

        options = AlphaOptions(
            preset=variant["preset"],
            strength=float(variant["strength"]),
            invert=bool(variant["invert"]),
            edge_fade=float(variant["edge_fade"]),
        )
        backend = create_backend(variant["method"])
        result = backend.generate(image, options)
        validate_height_map(result.height, image.size)
        save_height_tiff_16bit(result.height, alpha_path)

        metadata: dict[str, object] = {
            "variant_id": variant_id,
            "source_path": str(source_path.resolve()),
            "alpha_path": str(alpha_path.resolve()),
            "source_dimensions": list(image.size),
            "method": variant["method"],
            "preset": variant["preset"],
            "options": {
                "strength": options.strength,
                "invert": options.invert,
                "edge_fade": options.edge_fade,
            },
            "backend_parameters": result.parameters,
            "height_dtype_before_export": str(result.height.dtype),
            "height_range_before_export": [
                float(result.height.min()),
                float(result.height.max()),
            ],
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        }
        metadata_path.write_text(
            json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        generated.append(metadata)
        print(f"Generated {variant_id}: {alpha_path}")

    summary_path = experiment_dir / "generated.json"
    if summary_path.exists():
        raise FileExistsError(f"Refusing to overwrite experiment summary: {summary_path}")
    summary_path.write_text(
        json.dumps({"generated": generated}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
