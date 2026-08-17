# ZBrush Alpha experiment log

This file records human observations and decisions that are not captured by
the machine-generated JSON files. Exact generation settings remain in each
round's `manifest.json`, `generated.json`, and per-variant metadata.

## Shared test setup

- Source: `input/8aae23b2969255fbb8caacd399255a7a.jpg`
- ZBrush: Maxon ZBrush 2026
- Test project: `ZBrushProject.zpr`
- Stroke mode: DragRect
- Recorded stroke: `zbrush_automation/config/alpha_test_stroke.txt`
- Z Intensity: 10
- Export: single-channel 16-bit TIFF Alpha
- Render: BPR from the same project and deterministic stroke for every variant

## Round 01 — method, strength, inversion, and edge fade

Folder: `experiments/fur_round_01/`

Purpose: establish a useful baseline and determine the basic output controls.

Variants:

| ID | Method/settings | Observation |
| --- | --- | --- |
| A | grayscale, strength 1.0, fade 0.08 | Softer and influenced by photographic luminance; not selected. |
| B | detail, strength 0.6, fade 0.08 | Clear but conservative relief. |
| C | detail, strength 0.8, fade 0.08 | Good balance of detail and strength. |
| D | detail, strength 1.0, fade 0.08 | Too aggressive; grooves begin to look etched. |
| E | detail, strength 0.8, inverted, fade 0.08 | Relief direction is reversed. |
| F | detail, strength 0.8, fade 0.15 | Similar central detail to C with a cleaner, softer boundary. |

User decisions:

- Relief direction: **C**, therefore `invert = false`.
- Edge treatment: **F**, therefore `edge_fade = 0.15`.
- Working strength: `0.8`.
- Continue with the `detail` backend; grayscale remains a baseline only.

All six ZBrush jobs completed successfully. See
`fur_round_01/experiment_result.json` for the generated artifact paths.

## Round 02 — multi-scale detail scales and weights

Folder: `experiments/fur_round_02/`

Purpose: keep the Round 01 choices fixed and test whether shifting emphasis
from fine texture toward medium/wider fur detail improves the sculpted result.

Fixed settings:

- `strength = 0.8`
- `invert = false`
- `edge_fade = 0.15`

Variants:

| ID | Scales | Weights | Observation |
| --- | --- | --- | --- |
| A_current | 0.8, 1.8, 4.0 | 0.55, 0.30, 0.15 | Current fur preset baseline. |
| B_balanced | 0.8, 1.8, 4.0 | 0.40, 0.40, 0.20 | Visually almost identical to A. |
| C_less_fine | 0.8, 1.8, 4.0 | 0.25, 0.50, 0.25 | Slight change, but not enough to be a meaningful improvement. |
| D_wider | 1.0, 2.5, 5.0 | 0.35, 0.45, 0.20 | Widest configuration, still visually close to A. |

Measured render differences relative to A, on an 8-bit luminance scale:

| Variant | Mean absolute difference | RMSE | Maximum difference |
| --- | ---: | ---: | ---: |
| B | 0.182 | 0.458 | 5 |
| C | 0.270 | 0.676 | 10 |
| D | 0.279 | 0.693 | 11 |

Conclusion: changing only the multi-scale scales and weights has too little
effect. The unscaled `illumination_removed` signal dominates the combined
height signal, so no Round 02 variant is a meaningful winner.

All four ZBrush jobs completed successfully. See
`fur_round_02/experiment_result.json` for the generated artifact paths.

## Round 03 — base signal versus multi-scale detail

Folder: `experiments/fur_round_03/`

Purpose: determine whether the illumination-removed base signal dominates the
current fur result and whether the multi-scale term adds useful sculpting
information. No production code or preset was changed.

Fixed inputs and settings:

- Source: `input/8aae23b2969255fbb8caacd399255a7a.jpg` (650 x 1155)
- ZBrush project: `ZBrushProject.zpr`
- Stroke: `zbrush_automation/config/alpha_test_stroke.txt` (recorded DragRect)
- Z Intensity: 10
- Strength: 0.8
- Invert: false
- Edge fade: 0.15
- Denoise sigma: 0.6
- Illumination sigma: 32.0
- Detail scales: 0.8, 1.8, 4.0
- Detail weights: 0.55, 0.30, 0.15
- Robust normalization percentiles: 1.0, 99.0
- Camera, lighting, material, mesh, BPR settings, and postprocessing: unchanged

Controlled variants:

| Variant | Base gain | Detail gain |
| --- | ---: | ---: |
| A | 1.0 | 1.0 |
| B | 0.5 | 2.0 |
| C | 0.25 | 3.0 |
| D | 0.0 | 1.0 |

All intermediate height maps were finite float32 arrays. All four single-channel
16-bit TIFF exports and all four deterministic ZBrush jobs succeeded. The A
Alpha and A render have the same SHA-256 hashes as the Round 02 baseline,
confirming that the baseline and ZBrush setup were reproduced exactly.

Artifacts:

| Variant | Alpha | ZBrush render |
| --- | --- | --- |
| A | `fur_round_03/alphas/A_base100_detail100.tif` | `fur_round_03/renders/A_base100_detail100.png` |
| B | `fur_round_03/alphas/B_base050_detail200.tif` | `fur_round_03/renders/B_base050_detail200.png` |
| C | `fur_round_03/alphas/C_base025_detail300.tif` | `fur_round_03/renders/C_base025_detail300.png` |
| D | `fur_round_03/alphas/D_base000_detail100.tif` | `fur_round_03/renders/D_base000_detail100.png` |

Render differences against A were measured after conversion to 8-bit
luminance, using the same absolute-pixel comparison as Round 02:

| Variant | Mean absolute difference | RMSE | Maximum pixel difference |
| --- | ---: | ---: | ---: |
| A | 0.000 | 0.000 | 0 |
| B | 0.415 | 1.130 | 23 |
| C | 0.690 | 1.999 | 43 |
| D | 0.965 | 2.872 | 62 |

Native 16-bit Alpha differences against A:

| Variant | Mean absolute difference | RMSE | Maximum pixel difference |
| --- | ---: | ---: | ---: |
| A | 0.000 | 0.000 | 0 |
| B | 909.862 | 1246.285 | 5988 |
| C | 1695.593 | 2321.634 | 11132 |
| D | 2487.138 | 3403.330 | 16565 |

Observations:

- A remains the most balanced result. It preserves directional fur flow
  without emphasizing the narrow grooves excessively.
- B is visibly but modestly sharper. It does not reveal a meaningful new
  layer of strand or clump organization.
- C pushes the same existing lines toward thinner, more etched grooves. The
  quantitative change grows, but the artistic information does not grow in
  proportion.
- D proves that the multi-scale term retains substantial directional fur
  information by itself. However, its result is dominated by narrow local
  ridges and grooves rather than more readable fur clumps.

Conclusion: the Round 02 hypothesis is supported. At the current 1:1 blend,
the illumination-removed base dominates enough that changing multi-scale
filters had little practical effect. Making the multi-scale term strong enough
to materially change the sculpt mainly sharpens/etches existing texture; it
does not add convincingly useful strand or clump structure. Detail-only is not
empty, but it is not the best sculpt.

For this fur source, the current multi-scale stage does not demonstrate enough
artistic value to justify its complexity. A simpler illumination-removed
photo-derived pipeline is the better direction to test before retaining the
multi-scale stage. Round 03 did not include a base-only variant, so it does not
prove that raw grayscale is equivalent; Round 01 also showed raw grayscale to
be softer and more affected by photographic luminance. No algorithm change
was made and no Round 04 was created.

Machine-readable measurements: `fur_round_03/comparison.json`.
Execution summary: `fur_round_03/experiment_result.json`.

## Round 04 — fur pipeline simplification

Folder: `experiments/fur_round_04/`

Purpose: identify the simplest fur-processing pipeline that preserves the
useful ZBrush sculpt. Production code and presets were not modified.

Fixed inputs and settings:

- Source: `input/8aae23b2969255fbb8caacd399255a7a.jpg` (650 x 1155)
- ZBrush project: `ZBrushProject.zpr`
- Stroke: `zbrush_automation/config/alpha_test_stroke.txt` (recorded DragRect)
- Z Intensity: 10
- Strength: 0.8
- Invert: false
- Edge fade: 0.15
- Camera, lighting, material, mesh, and BPR settings: unchanged
- B/C/D denoise sigma: 0.6
- B/C/D illumination sigma: 32.0
- C/D detail scales: 0.8, 1.8, 4.0
- C/D detail weights: 0.55, 0.30, 0.15
- B/C/D robust normalization percentiles: 1.0, 99.0

Controlled variants:

| Variant | Processing |
| --- | --- |
| A | Existing raw grayscale backend plus shared Strength/invert/edge-fade controls |
| B | Denoise + illumination-removed base, detail gain 0.0 |
| C | Current production expression, base gain 1.0 + detail gain 1.0 |
| D | Base gain 1.0 + detail gain 0.25 |

All intermediate height maps were finite float32 arrays. All four
single-channel 16-bit TIFF exports and deterministic ZBrush BPR tests
succeeded.

Artifacts:

| Variant | Alpha | ZBrush render |
| --- | --- | --- |
| A | `fur_round_04/alphas/A_raw_grayscale.tif` | `fur_round_04/renders/A_raw_grayscale.png` |
| B | `fur_round_04/alphas/B_base_only.tif` | `fur_round_04/renders/B_base_only.png` |
| C | `fur_round_04/alphas/C_current_pipeline.tif` | `fur_round_04/renders/C_current_pipeline.png` |
| D | `fur_round_04/alphas/D_light_detail.tif` | `fur_round_04/renders/D_light_detail.png` |

Render differences use absolute 8-bit luminance pixel differences. Alpha
differences use native 16-bit values.

Render differences against A (raw grayscale):

| Variant | Mean absolute difference | RMSE | Maximum pixel difference |
| --- | ---: | ---: | ---: |
| A | 0.000 | 0.000 | 0 |
| B | 2.013 | 5.569 | 56 |
| C | 2.108 | 5.871 | 62 |
| D | 2.043 | 5.657 | 57 |

16-bit Alpha differences against A:

| Variant | Mean absolute difference | RMSE | Maximum pixel difference |
| --- | ---: | ---: | ---: |
| A | 0.000 | 0.000 | 0 |
| B | 8264.513 | 10783.965 | 34689 |
| C | 8402.186 | 10920.401 | 36893 |
| D | 8298.530 | 10817.251 | 35338 |

The simplification decision depends most directly on differences against B:

| Variant | Render MAD | Render RMSE | Render max | Alpha MAD | Alpha RMSE | Alpha max |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B | 0.000 | 0.000 | 0 | 0.000 | 0.000 | 0 |
| C | 0.298 | 0.781 | 16 | 568.268 | 779.150 | 3768 |
| D | 0.165 | 0.421 | 5 | 162.427 | 223.156 | 1091 |

Visual observations:

- A preserves some fine directional texture, but the relief is substantially
  flatter and softer. Broader photographic luminance remains visible, while
  fur-flow and larger clump transitions are less readable. Illumination
  removal therefore provides clear practical value.
- B gives clear directional fur flow and the same major convergence/clump
  regions seen in C, with slightly softer ridges and less etched fine noise.
- C is marginally sharper and darker in narrow grooves, but no useful strand
  or larger-clump structure was found that B lacks. The extra detail reads
  mainly as fine ridge/groove emphasis.
- D is extremely close to B (render MAD 0.165 and maximum difference 5). Its
  slight sharpening is visible only on close comparison and does not produce
  a clearly useful sculpting improvement.

Conclusion and recommendation:

- Simplest acceptable pipeline: B, illumination-removed base only.
- Reason: B is artistically equivalent to C for fur-flow and larger-clump
  readability on the controlled sculpt, while being slightly cleaner and
  avoiding unnecessary etched detail. D does not clear the requirement of a
  clearly visible useful improvement over B.
- What can be removed: the multi-scale Difference-of-Gaussians accumulation
  from the fur-processing path.
- What should remain: grayscale luminance conversion, light denoising,
  low-frequency illumination removal, robust percentile normalization,
  Strength/invert controls, edge fade, float32 intermediates, and 16-bit TIFF
  export.
- Raw grayscale is not close enough: A is materially different from B in both
  measurements and appearance, and loses useful relief/readability. The
  illumination-removal stage should remain.

Machine-readable measurements: `fur_round_04/comparison.json`.
Execution summary: `fur_round_04/experiment_result.json`.

No production code or preset was changed, and no subsequent round was created.

## Source 02 baseline — curled wool

Folder: `experiments/fur_source_02/`

- Source: `input/11109395f64cba0b4e8c791fd5fb2494.jpg`
- Dimensions: 900 x 1200
- Method/preset: `detail` / `fur`
- Strength: 0.8
- Invert: false
- Edge fade: 0.15
- ZBrush test: same ZPR, DragRect stroke, and Z Intensity 10
- Result: generation and ZBrush BPR both succeeded

Observation: the current preset captures the larger curled-wool clumps, but
also retains photographic highlights and fine surface noise. The central
relief is somewhat busy. This image should be used as the coarse/curled-fur
case when testing stronger separation between the base signal and controllable
multi-scale detail. No parameter decision was made from this baseline alone.

## Source 02 simplification validation — curled wool

Folder: `experiments/fur_source_02_validation/`

Purpose: test whether the Round 04 base-only winner generalizes from the first
fur photograph to the existing coarse/curled-wool source. No fur or wood
production code was changed.

Fixed inputs and settings:

- Source: `input/11109395f64cba0b4e8c791fd5fb2494.jpg` (900 x 1200)
- ZBrush project: `ZBrushProject.zpr`
- Stroke: `zbrush_automation/config/alpha_test_stroke.txt` (recorded DragRect)
- Z Intensity: 10
- Strength: 0.8
- Invert: false
- Edge fade: 0.15
- Camera, lighting, material, mesh, and BPR settings: unchanged
- B/C denoise sigma: 0.6
- B/C illumination sigma: 32.0
- B/C robust normalization percentiles: 1.0, 99.0
- C detail scales: 0.8, 1.8, 4.0
- C detail weights: 0.55, 0.30, 0.15

Variants:

| Variant | Processing and artifact paths |
| --- | --- |
| A | Raw grayscale; `fur_source_02_validation/alphas/A_raw_grayscale.tif`, `fur_source_02_validation/renders/A_raw_grayscale.png` |
| B | Denoise + illumination-removed base + normalization, no multi-scale detail; `fur_source_02_validation/alphas/B_base_only.tif`, `fur_source_02_validation/renders/B_base_only.png` |
| C | Previously generated full fur pipeline baseline; `fur_source_02/alphas/detail_fur_s080_fade015.tif`, `fur_source_02/renders/detail_fur_s080_fade015.png` |

A and B were newly generated and passed the deterministic ZBrush test. C was
the preserved production baseline generated on 2026-08-13; its result JSON
records the same ZPR, stroke, Z Intensity 10, ZBrush 2026, success true, and no
error. All Alpha maps are single-channel 16-bit TIFF at 900 x 1200, and all
new intermediate maps were finite float32 arrays.

Render differences use absolute 8-bit luminance pixel differences:

| Comparison | Mean absolute difference | RMSE | Maximum pixel difference |
| --- | ---: | ---: | ---: |
| B vs A | 0.960 | 2.757 | 30 |
| C vs A | 1.064 | 3.077 | 35 |
| C vs B | 0.264 | 0.664 | 14 |

Native 16-bit Alpha differences:

| Comparison | Mean absolute difference | RMSE | Maximum pixel difference |
| --- | ---: | ---: | ---: |
| B vs A | 7160.949 | 9530.454 | 25950 |
| C vs A | 7220.280 | 9564.506 | 26497 |
| C vs B | 506.172 | 708.693 | 4128 |

Visual observations:

- A retains the photographed curls but produces a flatter, lower-contrast
  sculpt. Curled clump boundaries and overlaps are less readable, and broad
  photographic brightness remains more influential.
- B restores strong separation between the larger curled clumps while keeping
  their flow and overlap readable. Highlight/illumination contamination is
  reduced relative to A, and the result avoids unnecessary fine etching.
- C is extremely close to B in all useful coarse structure. It adds slight
  edge sharpening and fine local roughness, but no curled clump, flow change,
  or sculpting structure was identified that is present in C and absent in B.
  The added signal tends toward photographic fine texture/grooves rather than
  improved clump construction.

Conclusion: yes, the simplified illumination-removed pipeline remains
artistically equivalent to, and slightly cleaner than, the full multi-scale
pipeline on this curled/coarse-fur source. Together with Round 04, this is
evidence across two materially different fur photographs. The multi-scale fur
stage is now marked as a **candidate for removal from production**. This is a
recorded recommendation only; the production backend and presets were not
modified in this validation.

Machine-readable measurements:
`fur_source_02_validation/comparison.json`.
Execution summary: `fur_source_02_validation/experiment_result.json`.

No subsequent experiment was created automatically.

## Wood development — 13-image batch

Source folder: `input/Wood/`

### Wood Round 01

Folder: `experiments/wood_round_01/`

All 13 photographs were processed with the legacy generic `detail` backend and
`wood` preset. All Alpha exports and ZBrush BPR tests succeeded. Fine grain was
generally usable, but coarse bark often retained only crack edges while broad
plates were flattened. Strong side lighting could also enter the height map.

### Wood Round 02

Folder: `experiments/wood_round_02/`

An independent `wood` backend was introduced. It uses log-domain local
contrast to reduce broad multiplicative illumination and has its own
multi-scale configurations. Four representative sources compared three
profiles: grain, balanced, and bark. All 12 ZBrush tests succeeded.

Decision:

- `wood_grain`: fine fibers, boards, narrow scratches, and shallow cracks.
- `wood_bark`: coarse bark plates and wide/deep crack structures.
- `wood_balanced`: retained as a mixed-material fallback.

The new backend does not modify the existing `detail` backend or fur presets.

### Wood Round 03

Folder: `experiments/wood_round_03/`

All 13 images were classified and rerun with either `wood_grain` or
`wood_bark`. All 13 Alpha generations and deterministic ZBrush BPR tests
succeeded. The classification was visually checked image by image. Grain
sources retained directional detail, while bark sources were cleaner and less
dominated by high-frequency fragments.

Known limitation: a single photograph cannot distinguish material color and
cast shadows from physical depth with certainty. Strongly side-lit bark still
requires artistic review. The Round 03 outputs are finalists pending user
confirmation, not measured ground-truth depth.

### Wood Round 04

Folder: `experiments/wood_round_04/`

Source 13 (`dce77e7ae7ffb48cdfbf58d41ea8e283.jpg`) was used for a controlled
A/B test of the coarse-bark profile. Both variants used Strength 0.8, edge
fade 0.15, the fixed ZBrush project, the same DragRect stroke, and Z Intensity
10. Both Alpha generation and ZBrush BPR tests succeeded.

- A retained the Round 03 `wood_bark` parameters.
- B shifted weight from the coarsest band into fine/medium bands, reduced the
  base contribution slightly, and increased the multi-scale detail gain.

Decision: B adds a small amount of layering to cracks and mid-sized bark
structure without merely increasing total sculpting strength or noticeably
amplifying broad side-light relief. B is now the official `wood_bark` profile.
The `wood_grain` and fur/detail configurations were not changed. Overall
output Strength remains a user control in the CLI and desktop application.
