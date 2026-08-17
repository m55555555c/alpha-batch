from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

from alpha_batch.models import AlphaOptions, AlphaResult, HeightMap
from alpha_batch.postprocessing import apply_output_controls, robust_normalize
from alpha_batch.preprocessing import image_to_luminance


@dataclass(frozen=True)
class WoodConfig:
    denoise_sigma: float = 1.0
    illumination_sigma: float = 56.0
    detail_scales: tuple[float, ...] = (1.5, 4.0, 10.0, 24.0)
    detail_weights: tuple[float, ...] = (0.10, 0.25, 0.35, 0.30)
    base_gain: float = 0.45
    detail_gain: float = 1.0
    percentile_low: float = 1.5
    percentile_high: float = 98.5
    edge_fade: float = 0.15


WOOD_CONFIGS: dict[str, WoodConfig] = {
    "wood_grain": WoodConfig(
        denoise_sigma=0.8,
        illumination_sigma=40.0,
        detail_scales=(1.0, 2.5, 6.0, 14.0),
        detail_weights=(0.20, 0.35, 0.30, 0.15),
        base_gain=0.35,
        detail_gain=1.2,
    ),
    "wood_balanced": WoodConfig(),
    "wood_bark": WoodConfig(
        denoise_sigma=1.2,
        illumination_sigma=80.0,
        detail_scales=(1.5, 5.0, 14.0, 36.0),
        detail_weights=(0.08, 0.22, 0.42, 0.28),
        base_gain=0.65,
        detail_gain=1.05,
    ),
}
DEFAULT_WOOD_CONFIG = WOOD_CONFIGS["wood_balanced"]


class WoodHeightBackend:
    """Photo-to-height backend tuned independently for wood and bark."""

    name = "wood"

    def generate(self, image: Image.Image, options: AlphaOptions) -> AlphaResult:
        config = WOOD_CONFIGS.get(options.preset, DEFAULT_WOOD_CONFIG)
        return self.generate_with_config(image, options, config)

    def generate_with_config(
        self, image: Image.Image, options: AlphaOptions, config: WoodConfig
    ) -> AlphaResult:
        luminance = image_to_luminance(image)
        denoised = np.asarray(
            gaussian_filter(luminance, sigma=config.denoise_sigma, mode="reflect"),
            dtype=np.float32,
        )
        log_luminance = np.log(np.clip(denoised, 1e-4, 1.0)).astype(np.float32)
        illumination = gaussian_filter(
            log_luminance, sigma=config.illumination_sigma, mode="reflect"
        )
        base = np.asarray(log_luminance - illumination, dtype=np.float32)

        detail = np.zeros_like(base, dtype=np.float32)
        for scale, weight in zip(
            config.detail_scales, config.detail_weights, strict=True
        ):
            fine = gaussian_filter(log_luminance, sigma=scale, mode="reflect")
            coarse = gaussian_filter(log_luminance, sigma=scale * 2.5, mode="reflect")
            detail += np.asarray((fine - coarse) * weight, dtype=np.float32)

        signal: HeightMap = np.asarray(
            base * config.base_gain + detail * config.detail_gain,
            dtype=np.float32,
        )
        height = robust_normalize(
            signal, config.percentile_low, config.percentile_high
        )
        edge_fade = config.edge_fade if options.edge_fade is None else options.edge_fade
        height = apply_output_controls(
            height, options.strength, options.invert, edge_fade
        )
        return AlphaResult(
            height=height,
            method=self.name,
            parameters={
                "denoise_sigma": config.denoise_sigma,
                "illumination_sigma": config.illumination_sigma,
                "detail_scales": config.detail_scales,
                "detail_weights": config.detail_weights,
                "base_gain": config.base_gain,
                "detail_gain": config.detail_gain,
                "percentiles": (config.percentile_low, config.percentile_high),
                "edge_fade": edge_fade,
                "strength": options.strength,
                "invert": options.invert,
            },
        )
