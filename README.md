# alpha-batch

`alpha-batch` converts JPG and PNG reference photographs into single-channel,
16-bit grayscale TIFF height maps for use as ZBrush sculpting Alphas. It is a
small CPU-only Python application with a command-line interface, a Windows GUI,
and replaceable alpha-generation backends.

The generated maps are artistic height approximations, not measured physical
depth. Lighting, material color, and camera processing in a photograph can all
affect the result.

## Requirements

- Windows
- Python 3.12

## Setup (PowerShell)

From the project folder:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Run

Copy `.jpg`, `.jpeg`, or `.png` images into `input`, then run the default detail
backend:

```powershell
alpha-batch
```

For fur photographs:

```powershell
alpha-batch --method detail --preset fur
```

Available methods:

- `detail` (default): removes low-frequency illumination and combines multiple
  detail scales before robust normalization.
- `wood`: an independent log-domain, multi-scale backend for wood photographs.
  Use `wood_grain` for boards/fibrous grain, `wood_bark` for coarse cracked
  bark, or `wood_balanced` when the material is mixed.
- `grayscale`: direct luminance baseline for comparison.

Available presets are `neutral`, `fur`, `skin`, `rock`, `wood`, and `fabric`.
They select different denoising, illumination-removal, detail-scale, percentile,
and edge-fade parameters.

The independent Wood backend uses its own profiles and does not change the
existing detail/fur preset behavior:

```powershell
alpha-batch --method wood --preset wood_grain --strength 0.8 --edge-fade 0.15
alpha-batch --method wood --preset wood_bark --strength 0.8 --edge-fade 0.15
```

Useful controls:

```powershell
alpha-batch --method detail --preset rock --strength 1.25 --invert --edge-fade 0.08
```

- `--strength`: contrast around neutral gray; must be zero or greater.
- `--invert`: reverses high and low areas.
- `--edge-fade`: blends the outer fraction of the image toward neutral gray;
  valid range is 0 to 0.5. If omitted, the preset value is used.

Custom folders can be supplied:

```powershell
alpha-batch --input .\input --output .\output --failed .\failed
```

The equivalent module command is:

```powershell
python -m alpha_batch --method detail --preset fur
```

## Windows GUI

After activating the virtual environment, start the desktop application:

```powershell
alpha-batch-gui
```

The GUI can select individual JPG/PNG images or all supported images in a
folder. It defaults to the settings selected during the initial fur tests:

- method: `detail`
- preset: `fur`
- strength: `0.8`
- invert: off
- edge fade: `0.15`

Choose `wood` in the method list to reveal the separate `wood_grain`,
`wood_balanced`, and `wood_bark` profiles. These profiles are implemented by a
separate backend and do not modify the fur/detail algorithm.

Choose output and failure folders, then click **生成 Alpha**. The GUI calls the
same backend and processing code as the CLI. It does not launch or require
ZBrush. Existing outputs remain collision-safe and are never overwritten.

## Build the Windows application

Install the packaging dependency once:

```powershell
python -m pip install -e ".[dev,build]"
```

Build the application:

```powershell
powershell -ExecutionPolicy Bypass -File .\build_gui.ps1
```

The runnable application is created at:

```text
dist\alpha-batch\alpha-batch.exe
```

Keep the complete `dist\alpha-batch` folder together when copying the app to
another Windows computer. Python and ZBrush are not required on that computer.

## Output and failure behavior

- Output files are uncompressed, single-channel 16-bit grayscale TIFF files.
- Output dimensions match the EXIF-corrected input dimensions.
- Source images are never changed, moved, or deleted.
- Existing outputs are never overwritten; `_2`, `_3`, and so on are appended.
- A failed source is copied unchanged to `failed`, the reason is printed, and
  processing continues with the next image.

## Detail algorithm

The V0.1 detail backend performs these steps:

1. Convert RGB to float32 luminance.
2. Apply preset-controlled Gaussian denoising.
3. Estimate and subtract low-frequency illumination.
4. Extract and blend several Gaussian difference bands.
5. Normalize using robust low/high percentiles and clamp to 0..1.
6. Apply strength, optional inversion, and edge fade toward neutral gray.
7. Quantize only at export to unsigned 16-bit grayscale TIFF.

## Import into ZBrush

1. Open the **Alpha** palette.
2. Click **Import** and choose a generated `.tif` file from `output`.
3. Select a sculpting brush and assign the imported Alpha.
4. Start with low **Z Intensity** on a sufficiently subdivided mesh.
5. If the relief direction is reversed, rerun with `--invert` or invert the Alpha
   in ZBrush.
6. Adjust **Alpha > Modify > MidValue** if you need a different zero-displacement
   level. The generated edge fade targets neutral 50% gray.

## Test

```powershell
python -m pytest
```

The tests use synthetic images and do not require an AI model or network access.
