# Adaptive support expansion: development v1

This is an implemented development hypothesis, not a validated improvement.
Keep the original 21×21 error detector, connected-component ordering, SIFT
Flow constants and final metric windows. Use the same cached historical
VLFeat global registration for every variant.

For each original detected box B, compute the original LPAM correction and
its displacement Jacobian. Trigger expansion if the 95th percentile of
the displacement-gradient Frobenius norm exceeds 0.5, or the fraction of
nonpositive Jacobian determinants exceeds 0.01. These are prespecified
development values, not empirically established universal constants.

Try margins 8,16,32 pixels in ascending order. For each expanded support R:

1. Reject R if it is not wholly within the initial valid overlap. This
   conservative rule avoids introducing new invalid-image support, but may
   prevent useful corrections near overlap boundaries.
2. Estimate SIFT Flow on R and use the original beta=8 directional sigmoid.
   Apply the earlier ownership-aware smoothstep to zero displacement at
   target-owned outer perimeter pixels. Unlike the earlier context-only
   experiment, R is both estimation support and write-back support.
3. Measure candidate SSIM on the SAME original-box seam points and overlap
   mask, with windows clipped at that original box, for all candidates.
   This core diagnostic is supplementary and is not the global paper scorer.
4. Accept the smallest support whose core SSIM is no worse than the original
   correction within 1e-4, whose core fold fraction does not increase, and
   whose surrounding transition-ring gradient p95 is no greater than the
   original-box gradient p95.
5. Recompute the local cut on R using current perimeter labels. Assert
   perimeter label preservation and zero target-owned perimeter displacement.
   Write R back; if no candidate passes, write the original correction.

Sequential expanded supports may overlap. Log the overlap count and use
current boundary masks for expanded cuts. The original fallback retains the
upstream initial-mask convention so the disabled-extension path reproduces
the original output. Overlap behavior therefore needs explicit inspection;
do not assume independent local corrections.

## Groups

- `original`: instrumented original pipeline; must match cached upstream
  image and mask outputs to 1e-10.
- `fixed`: expand by 16 pixels whenever overlap validity permits, without
  adaptive quality/geometry selection. Same taper and SIFT Flow as candidates.
- `adaptive`: risk trigger plus the three acceptance conditions above.
- `adaptive_no_geometry`: same risk trigger and candidates, but remove the
  two geometric acceptance conditions. This ablates acceptance, not the risk
  trigger; its name must not imply all geometric processing is removed.

## Evaluation and limits

All variants process every detected region in the panorama. Save own-seam
four-metric scores, fixed original-seam SSIM, coverage changes, expansion
decisions, candidate failures and images/masks. Jacobian measurements are
local-field diagnostics; overlapping sequential warps mean these are not a
full composed-panorama deformation analysis.

Logged time includes selection diagnostics inside the wrapper. The original
wrapper performs extra measurements too, so these values are not a clean
runtime comparison with uninstrumented upstream LPAM or paper Table 4.
Matched serial algorithm-stage timing remains a separate required check.

The author dataset has already been inspected. All these runs are development
experiments. Do not select a variant on independent test scores, and do not
claim literature-wide novelty for smoothstep, Jacobian checks or adaptation
alone. The hypothesis concerns their integration into LPAM support selection.
