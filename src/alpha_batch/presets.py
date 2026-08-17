from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DetailPreset:
    denoise_sigma: float
    illumination_sigma: float
    detail_scales: tuple[float, ...]
    detail_weights: tuple[float, ...]
    percentile_low: float
    percentile_high: float
    edge_fade: float


PRESETS: dict[str, DetailPreset] = {
    "neutral": DetailPreset(0.7, 28.0, (1.0, 2.5, 6.0), (0.45, 0.35, 0.20), 1.0, 99.0, 0.08),
    "fur": DetailPreset(0.6, 32.0, (0.8, 1.8, 4.0), (0.55, 0.30, 0.15), 1.0, 99.0, 0.08),
    "skin": DetailPreset(0.8, 24.0, (0.7, 1.4, 3.0), (0.60, 0.30, 0.10), 2.0, 98.0, 0.10),
    "rock": DetailPreset(0.9, 48.0, (1.5, 4.0, 10.0), (0.20, 0.35, 0.45), 1.0, 99.0, 0.06),
    "wood": DetailPreset(0.8, 40.0, (1.0, 3.0, 8.0), (0.25, 0.45, 0.30), 1.0, 99.0, 0.05),
    "fabric": DetailPreset(0.7, 24.0, (0.7, 1.5, 3.5), (0.50, 0.35, 0.15), 2.0, 98.0, 0.10),
}


def get_preset(name: str) -> DetailPreset:
    try:
        return PRESETS[name]
    except KeyError as error:
        choices = ", ".join(PRESETS)
        raise ValueError(f"Unknown preset '{name}'. Choose from: {choices}") from error
