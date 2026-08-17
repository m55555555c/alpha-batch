# Wood round 01 — baseline

This round applies the existing generic `detail` backend with the existing
`wood` preset to every image in `input/Wood`. It is a baseline only. No fur
parameters or fur experiment artifacts are changed.

Fixed ZBrush conditions: the existing test ZPR, recorded DragRect stroke, and
Z Intensity 10. Generation uses strength 0.8, no inversion, and edge fade 0.15.

```powershell
powershell -ExecutionPolicy Bypass -File .\experiments\wood_round_01\run_experiment.ps1
```

The experiment refuses to overwrite any existing artifacts.
