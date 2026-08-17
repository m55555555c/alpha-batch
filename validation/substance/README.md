# Substance Alpha validation assets

These 1024 x 1024 single-channel 16-bit PNG files are fixed manual validation
assets for Adobe Substance 3D Painter:

- `black_background_white_circle.png`: verifies black no-effect padding.
- `gray50_background_white_circle.png`: compares 50% mask influence with black.
- `grayscale_0_to_1_gradient.png`: checks the imported grayscale response and
  whether more than 8-bit precision is retained.

Regenerate them from the project root with:

```powershell
$env:PYTHONPATH = ".\src"
python .\scripts\generate_substance_validation_assets.py
```

These are exporter validation fixtures, not a Fur or Wood experiment.

## Substance V1 manual validation

Manual validation in Substance 3D Painter confirmed:

- The 16-bit PNG precision test passed.
- Black padding behaves as no effect.
- The real Fur Alpha showed no problematic padding or edge halo.
- Both `fit` and `crop` preserve aspect ratio and work correctly.
- `crop` is the recommended V1 default for brush stamps because it makes
  better use of the square brush area and provides a more useful detail scale.
- `fit` remains available when preserving the complete source without cropping
  is more important.

The real Fur validation outputs are in `fur_manual_validation/`. They use the
existing validated Fur backend and unchanged strength, invert, and edge-fade
behavior; they are manual validation assets, not a new experiment.
