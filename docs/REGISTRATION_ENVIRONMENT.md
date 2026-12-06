# Initial registration and table-generation environment

## Verified local configuration

- MATLAB R2024b Update 10; Image Processing Toolbox / Computer Vision Toolbox 24.2.
- Historical frontend: VLFeat 0.9.21; grayscale im2double values in [0,1],
  PeakThresh=0, EdgeThresh=500, default vl_ubcmatch. Coordinates are float64.
- Normalized-coordinate RANSAC, 4-point samples, distance threshold 0.01,
  maximum 2000 trials, rng(0). Installed R2024b `ransac.m` defaults to 99%
  confidence; the upstream call does not override it. Its default 1000-trial
  budget is overridden by upstream's 2000, so 1000 is not our effective budget.
- Global DLT H followed by upstream imwarp/projective2d canvas construction.
- Supplied Windows dense SIFT, SIFT Flow and graph-cut MEX binaries. The
  detected MSVC compiler is not evidence these binaries were built locally.
- Fixed 21×21 metric windows, upstream masking/special-value conventions.

## Repeatability and intervention results

All 20 historical H matrices reproduce exactly from re-extracted matches.
The explicit double conversion was a no-op because the original coordinates
are already double; it is not an independent precision experiment. Legacy
svd(A,0) retains the four-point DLT nullspace (residual about 1.7e-15).

Increasing only the RANSAC budget to 20000 changes H on pairs
1,6,8,9,10,13,14,19. Initial mean SSIM falls from 0.68792 to 0.67407, rather
than approaching paper 0.706. The diagnostic setting is not adopted.

Mean-per-pair and seam-pixel-weighted aggregation were both checked; neither
matches all paper metrics. Using old frames with new masks gives final SSIM
0.66933; corrected frames give 0.72046. Neither gives paper 0.742.

## What the paper actually specifies

The paper specifies 35 Parallax, 24 SEAGULL and 20 author pairs; REW for
Tables 1/3; Homo and other aligners for Table 2; beta=8 and 21×21 evaluation.
For timing it states a 3.6 GHz Intel Core i7 and 16 GB RAM, with alignment
excluded. The inspected paper does not identify a MATLAB update, exact CPU
model, RANSAC implementation version, per-pair H files or full aggregation
entry point. Those values must not be invented from our environment.

Author history proves a post-publication SIFT frontend replacement. It does
not prove the remaining runtime exactly equals the publication environment.

## Most useful external evidence

Ask for one input pair's hashes and preprocessing, initial H or aligned
images/masks, initial seam and four reference scores. Equal input but unequal
H locates a registration difference; equal aligned images/seam but unequal
scores locates an evaluation difference. This is more informative than
trying random seeds to fit a dataset mean. Author question draft is local
and has not been sent.

Re-run the audit with `matlab/fingerprint_environment.m`; the full snapshot is
saved locally under `results/environment_forensic/` and should be checked for
machine-specific paths before publication.
