from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from alpha_batch.backends.base import create_backend
from alpha_batch.exporters import save_height_tiff_16bit, validate_height_map
from alpha_batch.image_io import find_images, load_image
from alpha_batch.models import AlphaOptions


def main() -> int:
    experiment_dir = Path(__file__).resolve().parents[1]
    workspace_dir = experiment_dir.parents[1]
    manifest = json.loads((experiment_dir / "manifest.json").read_text(encoding="utf-8"))
    source_dir = Path(manifest["source_dir"])
    if not source_dir.is_absolute():
        source_dir = workspace_dir / source_dir
    sources = find_images(source_dir)
    if not sources:
        raise ValueError(f"No supported images in {source_dir}")

    alpha_dir = experiment_dir / "alphas"
    alpha_dir.mkdir(parents=True, exist_ok=True)
    values = manifest["options"]
    options = AlphaOptions(
        preset=manifest["preset"],
        strength=float(values["strength"]),
        invert=bool(values["invert"]),
        edge_fade=float(values["edge_fade"]),
    )
    backend = create_backend(manifest["method"])
    generated: list[dict[str, object]] = []

    for index, source in enumerate(sources, start=1):
        variant_id = f"{index:02d}_{source.stem}"
        alpha_path = alpha_dir / f"{variant_id}.tif"
        metadata_path = alpha_dir / f"{variant_id}.json"
        for path in (alpha_path, metadata_path):
            if path.exists():
                raise FileExistsError(f"Refusing to overwrite: {path}")
        image = load_image(source)
        result = backend.generate(image, options)
        validate_height_map(result.height, image.size)
        save_height_tiff_16bit(result.height, alpha_path)
        record: dict[str, object] = {
            "id": variant_id,
            "source_path": str(source.resolve()),
            "alpha_path": str(alpha_path.resolve()),
            "source_dimensions": list(image.size),
            "method": manifest["method"],
            "preset": manifest["preset"],
            "options": values,
            "backend_parameters": result.parameters,
            "height_dtype_before_export": str(result.height.dtype),
            "height_range_before_export": [float(result.height.min()), float(result.height.max())],
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        }
        metadata_path.write_text(json.dumps(record, indent=2), encoding="utf-8")
        generated.append(record)
        print(f"Generated {variant_id}")

    summary = experiment_dir / "generated.json"
    if summary.exists():
        raise FileExistsError(f"Refusing to overwrite: {summary}")
    summary.write_text(json.dumps({"generated": generated}, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
