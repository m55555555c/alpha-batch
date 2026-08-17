from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from alpha_batch.backends.base import create_backend
from alpha_batch.models import (
    DEFAULT_SUBSTANCE_FRAME,
    DEFAULT_SUBSTANCE_SIZE,
    SUBSTANCE_SIZES,
    AlphaOptions,
    ExportOptions,
)
from alpha_batch.pipeline import process_batch
from alpha_batch.presets import PRESETS
from alpha_batch.gui_logic import WOOD_PRESETS
from alpha_batch.substance_exporter import create_exporter


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="alpha-batch",
        description="Generate 16-bit sculpting alphas from JPG and PNG files.",
    )
    parser.add_argument("--input", type=Path, default=Path("input"))
    parser.add_argument("--output", type=Path, default=Path("output"))
    parser.add_argument("--failed", type=Path, default=Path("failed"))
    parser.add_argument(
        "--method", choices=("detail", "wood", "grayscale"), default="detail"
    )
    parser.add_argument(
        "--preset", choices=tuple(PRESETS) + WOOD_PRESETS, default="neutral"
    )
    parser.add_argument("--strength", type=float, default=1.0)
    parser.add_argument("--invert", action="store_true")
    parser.add_argument(
        "--edge-fade",
        type=float,
        default=None,
        metavar="FRACTION",
        help="edge fade width from 0 to 0.5; defaults to the preset value",
    )
    parser.add_argument(
        "--target", choices=("zbrush", "substance"), default="zbrush"
    )
    parser.add_argument(
        "--size",
        type=int,
        choices=SUBSTANCE_SIZES,
        default=None,
        help="Substance output size; defaults to 2048",
    )
    parser.add_argument(
        "--frame",
        choices=("fit", "crop"),
        default=None,
        help="Substance framing mode; defaults to crop",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.target == "zbrush" and (args.size is not None or args.frame is not None):
            raise ValueError("--size and --frame are only valid with --target substance")
        export_options = ExportOptions(
            target=args.target,
            size=DEFAULT_SUBSTANCE_SIZE if args.size is None else args.size,
            frame=DEFAULT_SUBSTANCE_FRAME if args.frame is None else args.frame,
        )
        options = AlphaOptions(
            preset=args.preset,
            strength=args.strength,
            invert=args.invert,
            edge_fade=args.edge_fade,
        )
        result = process_batch(
            args.input,
            args.output,
            args.failed,
            create_backend(args.method),
            options,
            create_exporter(export_options),
        )
    except (OSError, ValueError) as error:
        print(f"Error: {error}")
        return 2

    for failure in result.failures:
        print(f"Failed: {failure.source.name}: {failure.reason}")
    print(f"Processed: {result.processed}; failed: {result.failed}")
    return 1 if result.failed else 0
