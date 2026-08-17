import pytest

from alpha_batch.presets import PRESETS, get_preset


EXPECTED_PRESETS = {"neutral", "fur", "skin", "rock", "wood", "fabric"}


def test_all_required_presets_load() -> None:
    assert set(PRESETS) == EXPECTED_PRESETS
    for name in EXPECTED_PRESETS:
        preset = get_preset(name)
        assert len(preset.detail_scales) == len(preset.detail_weights)
        assert all(scale > 0 for scale in preset.detail_scales)
        assert sum(preset.detail_weights) == pytest.approx(1.0)


def test_unknown_preset_is_rejected() -> None:
    with pytest.raises(ValueError, match="Unknown preset"):
        get_preset("unknown")
