import numpy as np
import pytest
from PIL import Image

from alpha_batch.backends.detail_height import DetailHeightBackend
from alpha_batch.backends.grayscale import GrayscaleBackend
from alpha_batch.backends.wood_height import WoodHeightBackend
from alpha_batch.models import AlphaOptions


@pytest.mark.parametrize(
    "backend", [GrayscaleBackend(), DetailHeightBackend(), WoodHeightBackend()]
)
def test_backends_return_finite_float32_single_channel_height_maps(backend) -> None:
    image = Image.new("RGB", (17, 11), "gray")

    result = backend.generate(image, AlphaOptions(edge_fade=0.0))

    assert result.height.dtype == np.float32
    assert result.height.shape == (11, 17)
    assert np.isfinite(result.height).all()
    assert float(result.height.min()) >= 0.0
    assert float(result.height.max()) <= 1.0


def test_detail_backend_preserves_nonconstant_detail() -> None:
    pixels = np.indices((32, 48)).sum(axis=0) % 2
    image = Image.fromarray((pixels * 255).astype(np.uint8), mode="L")

    result = DetailHeightBackend().generate(
        image, AlphaOptions(preset="fabric", edge_fade=0.0)
    )

    assert float(result.height.std()) > 0.05
