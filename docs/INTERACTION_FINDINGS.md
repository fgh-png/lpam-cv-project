# Interaction experiment findings

All 20 development pairs and five groups completed: 100 full-panorama runs.
The same cached initial alignments and fixed v1 parameters were used. Control
images/masks match v1 exactly. All original/batched slow pilot outputs match;
upstream source hashes are unchanged. See `INTERACTION_RESULTS.md` and the
per-pair CSV/JSON for all metrics, failures and acceptance counts.

## Main results

| Method | Own-seam SSIM | Fixed original-seam SSIM |
|---|---:|---:|
| Original LPAM reference | 0.72046 | 0.73066 |
| v1 adaptive control | 0.72075 | 0.73160 |
| Protection only | 0.72026 | 0.73040 |
| Post-cut check only | 0.72835 | 0.72819 |
| Protection plus post-cut check | 0.72701 | 0.72714 |
| Post-cut gate, no expansion | 0.72777 | 0.72783 |

The post-cut group also improves mean RGB L2, PSNR and ZNCC relative to
original LPAM. However, the gate directly optimizes own-seam SSIM; this is
not independent proof of better alignment or visual quality. Fixed original
positions show lower consistency, so a claim of general registration
improvement is unsupported. No held-out evaluation has been conducted.

## Conclusions supported by these runs

1. Hard protection with a 10-pixel halo is overly conservative in this
   implementation. It rejects beneficial changes and reduces the mean.
   It resolves pair 4's expansion regression but introduces a loss on pair 17.
   Protection is not established as a generally useful final component.
2. Most own-seam SSIM gain is obtainable without expansion. Post-cut check
   plus expansion exceeds the gate-only mean by approximately 0.00058;
   the combined protection variant is below gate-only. Do not attribute the
   full gain to adaptive support selection or claim a successful innovation.
3. Post-cut monotonicity relative to the current state does not guarantee
   superiority over the original-size correction, or the complete LPAM run.

## One-step counterfactual on pair 20

At region 2, keep the same prior image/mask state and evaluate two candidates:

- Before either correction: SSIM 0.75521219.
- Original-size correction: SSIM 0.76750358.
- Expanded correction: SSIM 0.76691252.

The expanded candidate passes a current-state check while being worse than
the available original-size candidate. This directly demonstrates a missing
comparison in the acceptance rule. It does not imply that correcting this
one comparison will solve every interaction or visual artifact.

## Next experimental revision, not implemented here

Compare an expanded candidate with both the current state and an admissible
original-size candidate before committing. Evaluate the complete affected
region, including old supports and a scorer halo, rather than adopting a
blanket no-overlap rule. Test these changes as separate factors. Keep the
gate-only baseline, fixed-position metrics, geometry and visual checks.
Do not freeze the present combined policy for independent evaluation.

The diagnostic crop figure shows that local seam/boundary issues are not
reliably eliminated by a higher own-seam score. It is an illustration, not
a substitute for quantitative geometric annotation.

No final course report or PDF was generated for this experiment.
