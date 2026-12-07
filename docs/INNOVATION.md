# Main method: visibility-aware local support selection

The course main method is fixed as **visibility**, release `course-main-v1`.
Public entry: `run_project(left,right,output_dir,'visibility')`.
It retains the prospectively designated primary method from the frozen
fresh-input protocol, without changing its algorithm after validation.
No variant met every strict development condition; the course main choice
is a documented quality/geometry tradeoff, not a reversal of that finding.

## Problem and contribution

LPAM already uses variable correction boxes and ablates quality-window size.
We claim neither as new. Our extension evaluates no change, original-size
correction and valid expansions of8/16/32/64 pixels from the SAME incoming
panorama state. SIFT Flow, the21x21 quality window and local graph cut remain.

Seam SSIM can select a distorted correction (development20). Uniform geometry
penalties can suppress useful changes in pixels hidden by the seam
(development9). An already distorted hidden pixel can become visible without
increasing map distortion. We therefore account for source ownership.

## Fixed algorithm

1. Keep the original detector/merged regions and use a fixed core-plus64 ROI.
2. Evaluate no-change, original-size and valid expansion alternatives. Positive
   expansions retain source-owned zero-displacement taper and cut perimeter
   labels. Every candidate starts from the same incoming images/maps.
3. Compose backward coordinate maps through committed warps. Derive singular
   values and determinant of the cumulative map derivative.
4. Use capped excess log scale plus negative/near-zero determinant cost:
   scale limit2, determinant epsilon0.001, topology coefficient2, scale cap4.
5. Charge positive per-pixel risk increase. Newly exposed source-A pixels
   incur their existing candidate risk too. Pixels visible before OR after
   the candidate have weight1; hidden pixels have weight0.1. Average over the
   SAME fixed initial-valid ROI denominator, avoiding candidate-size dilution.
6. Maximize `SSIM gain - 0.1 * added weighted geometry cost`, with no-change
   utility0 and nondecreasing seam SSIM. This is sequential greedy selection,
   not a global optimum or perceptual-quality oracle.

Implementation: `matlab/geometry_visibility_lpam.m`. Parameters:
`configs/main_method_v1.json`, `geometry_selection_v1.json`,
`geometry_visibility_v2.json`. No training, neural network, blanket previous
rectangle protection or new hard topology veto is introduced.

## Controls and ablations

| Method | Purpose |
|---|---|
| lpam | Original LPAM corrected-frame assembly |
| seam_only | Finite support competition by seam SSIM alone |
| legacy | Uniform geometry penalty, topology coefficient2 |
| visibility | Main: ownership weighting plus exposure accounting |
| topology | Uniform weighting, topology coefficient10 |
| combined | Ownership/exposure plus topology coefficient10 |

Visibility includes weighting and exposure accounting; these subcomponents
have not been separately ablated. All20 development pairs use identical
VLFeat alignments per input. Five later inputs were frozen before outputs.

## Evidence and limits

See [experiments](VISIBILITY_TOPOLOGY_RESULTS.md),
[score support](SCORE_SUPPORT_AUDIT_V2.md),
and [delivery verification](DELIVERY_VERIFICATION.md).
Visibility keeps almost all seam-only development gain and reduces distortion
relative to seam-only; it permits more scaling than the conservative legacy
penalty. Source015 car duplication remains. Our complete-overlap expansion
gate blocks partially invalid cores; this is our prototype constraint and
is not attributed to the paper.

No literature-wide novelty, exact paper-table match, ground-truth panorama
quality or uniform visual improvement is claimed. The earlier context proposal
is retained as [exploratory history](EXPLORATORY_CONTEXT_PROPOSAL.md).
