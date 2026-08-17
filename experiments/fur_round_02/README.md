# Fur comparison round 02

This round fixes the choices from round 01: strength 0.8, no inversion, edge
fade 0.15. It compares only multi-scale detail scales and weights.

- A: current fur preset, weights biased toward fine detail
- B: same scales, balanced fine/medium detail
- C: same scales, strongly biased toward medium detail
- D: wider scales, targeting fur clumps instead of pixel-level texture

All ZBrush renders use the same project, DragRect stroke, and Z Intensity 10.
The experiment refuses to overwrite existing artifacts.

```powershell
powershell -ExecutionPolicy Bypass -File .\experiments\fur_round_02\run_experiment.ps1
```
