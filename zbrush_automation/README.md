# ZBrush batch automation proof of concept

This isolated proof of concept launches ZBrush 2026 in batch mode, loads a fixed
test project, imports one generated 16-bit TIFF Alpha, applies a deterministic
ZBrush stroke, triggers BPR, exports a PNG, and writes `result.json`.

It does not use MCP, networking, mouse automation, coordinate clicking,
AutoHotkey, pyautogui, or the `alpha_batch` Python package.

## Verified launch syntax

Maxon's ZBrush 2026 Python SDK documents this form:

```powershell
ZBrush.exe -batch -script SCRIPT.py SCRIPT_ARGUMENTS TEST_PROJECT.ZPR
```

The `.ZPR` must be the final argument so ZBrush loads it before the script runs.
The supplied runner follows this rule. Script arguments are positional because
ZBrush handles its own command line before passing values to embedded Python.

## Run

Review `config/test_job.json`, close interactive ZBrush sessions, and run:

```powershell
# From the project root:
powershell -ExecutionPolicy Bypass -File .\zbrush_automation\run_test.ps1
```

The runner refuses to overwrite an existing render or `result.json`. Move or
rename old results before another run.

## Script arguments

The ZBrush-hosted script accepts:

```text
ALPHA_PATH OUTPUT_PATH RESULT_JSON_PATH Z_INTENSITY [STROKE_PATH] TEST_PROJECT.ZPR
```

When `--stroke` is omitted, it uses deterministic stroke data from Maxon's
official Python SDK example. A custom stroke file should contain the text form
of a ZBrush `Stroke`, ideally recorded in the exact test project.

## Fixed test project

Source images, generated Alphas/renders, `.ZPR`, and `.PSD` working files are
intentionally excluded from Git. After cloning, provide the paths referenced
by `config/test_job.json` locally or update that configuration for your machine.

The current configuration expects a local `ZBrushProject.zpr` in the project
root. That file is not versioned, so prepare it locally before running the job.

For meaningful visual evaluation, manually prepare a dedicated project later:

1. Create a high-density subdivided plane or gently curved plane.
2. Enter Edit mode and frame it consistently.
3. Select the Standard brush and a suitable material and light.
4. Save it as a dedicated `.ZPR` outside the ZBrush installation.
5. Record one Python macro stroke in that project and save its `Stroke` string
   to a text file.
6. Update `test_job.json` with those two paths.

No manual preparation is required for the first technical proof run.

## Official interface paths used

The script verifies these paths with `zbrush.commands.exists()` before acting:

```text
Alpha:Import
Render:BPR RenderPass:BPR
Document:Export
Draw:Z Intensity
Stroke:DragRect
Transform:Edit
```

It uses `set_next_filename()` to bypass file dialogs and `canvas_stroke()` for
the sculpting action. It never generates operating-system mouse input.
