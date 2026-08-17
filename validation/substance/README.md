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
