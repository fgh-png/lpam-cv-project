# Interaction experiment record

Completed 20/20 inspected development pairs. No independent evaluation is included.

| Group | RGB L2 | PSNR | Own-seam SSIM | ZNCC distance | Fixed original-seam SSIM | Accepted expansions |
|---|---:|---:|---:|---:|---:|---:|
| control | 0.09745 | 26.42256 | 0.72075 | 0.12430 | 0.73160 | 5 |
| protect | 0.09784 | 26.40481 | 0.72026 | 0.12478 | 0.73040 | 2 |
| seam | 0.09547 | 26.61980 | 0.72835 | 0.11846 | 0.72819 | 4 |
| both | 0.09597 | 26.59016 | 0.72701 | 0.11897 | 0.72714 | 3 |
| gate_only | 0.09589 | 26.59863 | 0.72777 | 0.11918 | 0.72783 | 0 |

Control matches v1 images and source masks exactly; all four control metrics and fixed-support scores are cross-checked to 1e-10. Batched metric formulas match 40 historical stages within 8e-15. Early slow pilots and interrupted trial folders are excluded from this aggregation.

Post-cut gates optimize own-seam SSIM directly. Score monotonicity against the current state is not independent evidence of better visuals, nor a guarantee above the complete original LPAM output. Compare against gate_only before attributing gains to expansion. Full-image scores, fixed-position scores and geometry can disagree.

The protection policy rejects intersections with previous committed rectangles plus a 10-pixel halo, including original-size fallbacks; it may skip beneficial corrections. It changes support choice as well as overwrite behavior, so it is not definitive causal proof of overwrite damage.

Timing includes selection and full-seam verification; the scorer backend is identical across all completed groups. This is diagnostic implementation timing, not the paper runtime protocol.

Protocol: [INTERACTION_EXPERIMENT.md](INTERACTION_EXPERIMENT.md). Per-pair values and rejection counts are in analysis/interaction_pairs.csv and analysis/interaction_summary.json. No course-report PDF is generated.
