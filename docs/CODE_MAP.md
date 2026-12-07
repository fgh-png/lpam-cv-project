# Code map for the fixed main method

## Public pipeline

1. `run_project.m`: prepare inputs, call the selected method, evaluate and
   export panorama/masks/metadata. Default is `visibility`; no output folder
   is overwritten. Exported PNGs are clamped to[0,1]; scoring uses the raw
   floating-point frames, matching the reference experiment.
2. `project_setup.m`: project-local upstream/VLFeat initialization and policy
   loading. MATLAB/toolboxes come from the installed licensed environment.
3. `prepare_project_pair.m`: native image decoding, historical VLFeat frontend,
   seed0 RANSAC/homography, warping and initial graph cut. It never loads an H
   or panorama cache. Input file hashes and preparation phase times are saved.
4. `apply_project_method.m`: a single routing point for main/controls/ablations.
   LPAM uses corrected image outputs. Seam-only omits geometry observer work.

## Main selection and geometry

`geometry_visibility_lpam.m` retains the original21-pixel detector/merged
components. Each candidate begins from the same incoming panorama state.
No-change, original-size and valid positive expansions compete. The fixed
core-plus64 ROI denominator avoids diluting cost by choosing a larger patch.

Only source A receives local warps. Its backward sampling-coordinate maps
are composed through overlapping updates. `geometry_map_diagnostics.m`
computes map-derivative singular values and determinant, using a capped scale
hinge and negative/near-singular penalty. These maps start at identity AFTER
global alignment: they measure added local deformation, not homography error
or camera/scene ground truth.

The main cost charges positive risk increase; newly exposed A pixels also
incur their existing risk. Pixels visible before or after the candidate have
weight1; hidden pixels0.1. Utility is seam SSIM gain minus0.1 times cost.
No-change utility is0. Original-size ties within1e-12 are accepted; expansions
require strict improvement above1e-12. This is greedy, not global search.

`realign_context_boundary.m` calls unchanged dense SIFT/SIFT Flow parameters
and applies the original sigmoid plus the ownership taper on positive
expansions. The local cut retains perimeter labels. Zero edge displacement
does not bound interior derivatives or guarantee absence of folds.

## Data conventions

- RGB images are double in nominal[0,1]; interpolation may overshoot before
  export clamping. Masks A/B are exclusive logical arrays.
- Rectangles are MATLAB1-based inclusive `[y_min,y_max,x_min,x_max]`.
- Pixel hashes use decoded uint8 arrays in MATLAB column-major order.
  Masks hash uint8 values0/1, independently of PNG compression/metadata.
- Overlap validity follows filled nonzero-intensity masks. It is not a scene
  correspondence/occlusion ground truth. Positive expansion requires the
  whole rectangle inside initial overlap; this prototype gate can block a
  core that already includes invalid pixels.

## Evaluation and checking

`panorama_seam_ssim_fast.m` reproduces the official independent21x21 patch
scores, including per-patch Gaussian SSIM padding and anomaly rules. The
first metric is mean RGB L2 rather than standard RMSE. Near-zero PSNR values
need the documented numerical sensitivity check.

`run_release_validation.m` recomputes all25 inputs and150 method outputs,
compares H/metrics/pixels/masks and checks dependency paths. Its reference H
is only an oracle for comparison; it is not passed into inference.
`benchmark_release.m` measures the same correction function after warmups and
checks every timed result outside the timed block.

The source algorithms are frozen. Further mask-aware support research belongs
to a new method version and cannot reuse these five inputs as untouched tests.
