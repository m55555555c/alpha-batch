from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from alpha_batch.backends.base import create_backend
from alpha_batch.models import AlphaOptions
from alpha_batch.pipeline import process_batch
from alpha_batch.presets import PRESETS
from alpha_batch.gui_logic import WOOD_PRESETS


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="alpha-batch",
        description="Generate 16-bit ZBrush sculpting alphas from JPG and PNG files.",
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
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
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
        )
    except (OSError, ValueError) as error:
        print(f"Error: {error}")
        return 2

    for failure in result.failures:
        print(f"Failed: {failure.source.name}: {failure.reason}")
    print(f"Processed: {result.processed}; failed: {result.failed}")
    return 1 if result.failed else 0
