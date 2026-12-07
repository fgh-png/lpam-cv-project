# Interaction and post-cut validation experiment

## Question and fixed protocol

Does conservative protection of previously committed correction support,
and/or checking the actually recomputed seam, reduce the v1 regressions?
Use identical historical VLFeat alignment caches, native resolution and all
detected regions. Keep the v1 trigger, margins [8,16,32], core and geometry
conditions fixed. No neural model or new threshold sweep is introduced.

Pilot cases 4 and 20 were chosen because v1 regressed on them. They are
diagnostic development cases, not independent tests. Run the unchanged
protocol on all 20 cases after implementation checks.

| Group | Protect previous support | Post-cut full-seam SSIM check |
|---|---|---|
| control | no | no |
| protect | yes | no |
| seam | no | yes |
| both | yes | yes |
| gate_only | no | yes, but no expansion candidates |

The first four form a 2×2 factorial ablation. `gate_only` is essential: any
gain could come from rejecting bad original corrections, rather than from
adaptive expansion. Compare with cached unmodified LPAM and fixed expansion
as additional references. A checkpoint assertion requires control images
and source masks to match the previous v1 adaptive outputs exactly.

## Protection

Protect each committed rectangle plus a 10-pixel halo for the 21×21 scorer.
Reject any later candidate touching it. The original-size fallback must
obey the same protection; when it conflicts, skip the correction rather than
silently overwriting protected work. Protection therefore changes more than
the expansion stage and may reject beneficial original LPAM corrections.

This is an intentionally conservative diagnostic policy. It does not isolate
pixel overwrite from changed cut geometry perfectly: rejecting an expansion
also changes its size and seam. Do not describe an improvement as definitive
causal proof of overwrite damage. A softer joint optimization would require
additional experiments.

## Post-cut check and transaction

Generate the candidate alignment and local graph cut before checking seam
quality. Assemble it in temporary panorama arrays and evaluate the complete
new seam with the unchanged released scorer. Accept only finite SSIM no
lower than the current panorama (tolerance 1e-12 for arithmetic). Otherwise
try the next candidate; also check the original-size fallback. A failed
fallback leaves the current state unchanged. This is distinct from checking
against the baseline correction, and does not guarantee a final score above
the complete unmodified LPAM pipeline.

The check directly optimizes the reported own-seam SSIM. Its monotonicity
is an implementation property, not independent evidence of visual quality.
Measure all four final metrics, fixed original-seam SSIM, coverage and images.
Geometric diagnostics remain local-field proxies, not ground-truth geometry.

## Recorded outcomes

- Per-pair metrics and paired differences against original LPAM, v1 control,
  and gate_only. Report wins/losses, not only averages.
- Proposed/accepted expansions; skipped fallbacks; protection conflicts;
  candidate/fallback seam rejections; before/after transaction SSIM.
- Source mask exclusivity, coverage changes, finite image values and exact
  control parity. Preserve failures and their logs.
- Wall time includes full-seam evaluation inside selection. Report its
  overhead explicitly; do not compare with paper timing as if scoring were
  excluded.

## Decision rules

If both does not outperform gate_only, do not attribute improvements to
adaptive support. If protection reduces mean quality, retain that negative
result and investigate conservatism. If own-seam and fixed-support scores
disagree, inspect seam relocation and image geometry before declaring an
improvement. No new report/PDF generation is part of this experiment.
