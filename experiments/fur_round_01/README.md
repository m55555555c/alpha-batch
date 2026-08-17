# Fur comparison round 01

This experiment compares six Alpha variants from the same short-fur photograph.
All ZBrush renders use the same project, recorded DragRect stroke, and Z
Intensity 10.

Variants:

- A: grayscale baseline, strength 1.0, edge fade 0.08
- B: detail/fur, strength 0.6, edge fade 0.08
- C: detail/fur, strength 0.8, edge fade 0.08
- D: detail/fur, strength 1.0, edge fade 0.08
- E: detail/fur, strength 0.8, inverted, edge fade 0.08
- F: detail/fur, strength 0.8, edge fade 0.15

Run once from the workspace root:

```powershell
powershell -ExecutionPolicy Bypass -File .\experiments\fur_round_01\run_experiment.ps1
```

The experiment is intentionally collision-safe. It refuses to overwrite any
existing Alpha, metadata, render, or result file.
