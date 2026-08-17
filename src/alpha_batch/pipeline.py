from __future__ import annotations

import shutil
from pathlib import Path
from collections.abc import Iterable

from alpha_batch.backends.base import AlphaBackend
from alpha_batch.exporters import AlphaExporter, ZBrushExporter, validate_height_map
from alpha_batch.image_io import find_images, load_image, unique_path
from alpha_batch.models import AlphaOptions, BatchResult, Failure
from alpha_batch.validation import prepare_folders


def process_batch(
    input_dir: Path,
    output_dir: Path,
    failed_dir: Path,
    backend: AlphaBackend,
    options: AlphaOptions,
    exporter: AlphaExporter | None = None,
) -> BatchResult:
    prepare_folders(input_dir, output_dir, failed_dir)
    return process_files(
        find_images(input_dir), output_dir, failed_dir, backend, options, exporter
    )


def process_files(
    sources: Iterable[Path],
    output_dir: Path,
    failed_dir: Path,
    backend: AlphaBackend,
    options: AlphaOptions,
    exporter: AlphaExporter | None = None,
) -> BatchResult:
    output_dir.mkdir(parents=True, exist_ok=True)
    failed_dir.mkdir(parents=True, exist_ok=True)
    outputs: list[Path] = []
    failures: list[Failure] = []
    selected_exporter = exporter or ZBrushExporter()

    for source in sources:
        try:
            original = load_image(source)
            result = backend.generate(original, options)
            validate_height_map(result.height, original.size)
            destination = unique_path(
                output_dir, f"{source.stem}{selected_exporter.extension}"
            )
            selected_exporter.export(result.height, destination)
            outputs.append(destination)
        except Exception as error:
            failed_destination = unique_path(failed_dir, source.name)
            shutil.copy2(source, failed_destination)
            failures.append(
                Failure(
                    source=source,
                    copied_to=failed_destination,
                    reason=f"{type(error).__name__}: {error}",
                )
            )

    return BatchResult(outputs=tuple(outputs), failures=tuple(failures))
