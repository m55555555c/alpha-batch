from __future__ import annotations

from pathlib import Path

from alpha_batch.image_io import SUPPORTED_EXTENSIONS
from alpha_batch.models import AlphaOptions, ExportOptions
from alpha_batch.presets import PRESETS

WOOD_PRESETS = ("wood_grain", "wood_balanced", "wood_bark")


def build_export_options(target: str, size_text: str, frame: str) -> ExportOptions:
    try:
        size = int(size_text)
    except ValueError as error:
        raise ValueError("Substance size must be 1024, 2048, or 4096") from error
    return ExportOptions(target=target, size=size, frame=frame)


def validate_selected_files(paths: list[Path]) -> tuple[Path, ...]:
    if not paths:
        raise ValueError("請先選擇至少一張圖片。")
    unsupported = [path.name for path in paths if path.suffix.lower() not in SUPPORTED_EXTENSIONS]
    if unsupported:
        raise ValueError(f"不支援的檔案格式：{', '.join(unsupported)}")
    missing = [path.name for path in paths if not path.is_file()]
    if missing:
        raise ValueError(f"找不到圖片：{', '.join(missing)}")
    return tuple(paths)


def build_options(
    preset: str,
    strength_text: str,
    invert: bool,
    edge_fade_text: str,
) -> AlphaOptions:
    if preset not in PRESETS and preset not in WOOD_PRESETS:
        raise ValueError(f"未知的 preset：{preset}")
    try:
        strength = float(strength_text)
        edge_fade = float(edge_fade_text)
    except ValueError as error:
        raise ValueError("Strength 與 Edge fade 必須是數字。") from error
    if strength < 0:
        raise ValueError("Strength 不可小於 0。")
    if not 0 <= edge_fade <= 0.5:
        raise ValueError("Edge fade 必須介於 0 與 0.5。")
    return AlphaOptions(
        preset=preset,
        strength=strength,
        invert=invert,
        edge_fade=edge_fade,
    )


def preset_choices_for_method(method: str) -> tuple[str, ...]:
    if method == "wood":
        return WOOD_PRESETS
    return tuple(PRESETS)
