from __future__ import annotations

from typing import Protocol

from PIL import Image

from alpha_batch.models import AlphaOptions, AlphaResult


class AlphaBackend(Protocol):
    name: str

    def generate(self, image: Image.Image, options: AlphaOptions) -> AlphaResult:
        """Generate a normalized float32 height map."""


def create_backend(method: str) -> AlphaBackend:
    if method == "grayscale":
        from alpha_batch.backends.grayscale import GrayscaleBackend

        return GrayscaleBackend()
    if method == "detail":
        from alpha_batch.backends.detail_height import DetailHeightBackend

        return DetailHeightBackend()
    if method == "wood":
        from alpha_batch.backends.wood_height import WoodHeightBackend

        return WoodHeightBackend()
    raise ValueError(f"Unknown method '{method}'")
