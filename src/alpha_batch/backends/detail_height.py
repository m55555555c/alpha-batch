from __future__ import annotations

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

from alpha_batch.models import AlphaOptions, AlphaResult, HeightMap
from alpha_batch.postprocessing import apply_output_controls, robust_normalize
from alpha_batch.preprocessing import denoise_luminance, image_to_luminance
from alpha_batch.presets import DetailPreset, get_preset


class DetailHeightBackend:
    name = "detail"

    def generate(self, image: Image.Image, options: AlphaOptions) -> AlphaResult:
        preset = get_preset(options.preset)
        return self.generate_with_preset(image, options, preset)

    def generate_with_preset(
        self, image: Image.Image, options: AlphaOptions, preset: DetailPreset
    ) -> AlphaResult:
        luminance = image_to_luminance(image)
        denoised = denoise_luminance(luminance, preset.denoise_sigma)

        illumination = gaussian_filter(
            denoised, sigma=preset.illumination_sigma, mode="reflect"
        )
        illumination_removed = denoised - illumination

        combined = np.zeros_like(denoised, dtype=np.float32)
        for scale, weight in zip(
            preset.detail_scales, preset.detail_weights, strict=True
        ):
            fine = gaussian_filter(denoised, sigma=scale, mode="reflect")
            coarse = gaussian_filter(denoised, sigma=scale * 2.0, mode="reflect")
            combined += np.asarray((fine - coarse) * weight, dtype=np.float32)

        detail: HeightMap = np.asarray(illumination_removed + combined, dtype=np.float32)
        height = robust_normalize(
            detail, preset.percentile_low, preset.percentile_high
        )
        edge_fade = preset.edge_fade if options.edge_fade is None else options.edge_fade
        height = apply_output_controls(
            height, options.strength, options.invert, edge_fade
        )

        parameters: dict[str, object] = {
            "denoise_sigma": preset.denoise_sigma,
            "illumination_sigma": preset.illumination_sigma,
            "detail_scales": preset.detail_scales,
            "detail_weights": preset.detail_weights,
            "percentiles": (preset.percentile_low, preset.percentile_high),
            "edge_fade": edge_fade,
            "strength": options.strength,
            "invert": options.invert,
        }
        return AlphaResult(height=height, method=self.name, parameters=parameters)
