from __future__ import annotations

from PIL import Image

from alpha_batch.models import AlphaOptions, AlphaResult
from alpha_batch.postprocessing import apply_output_controls
from alpha_batch.preprocessing import image_to_luminance
from alpha_batch.presets import get_preset


class GrayscaleBackend:
    name = "grayscale"

    def generate(self, image: Image.Image, options: AlphaOptions) -> AlphaResult:
        preset = get_preset(options.preset)
        edge_fade = preset.edge_fade if options.edge_fade is None else options.edge_fade
        height = apply_output_controls(
            image_to_luminance(image), options.strength, options.invert, edge_fade
        )
        return AlphaResult(
            height=height,
            method=self.name,
            parameters={"edge_fade": edge_fade},
        )
