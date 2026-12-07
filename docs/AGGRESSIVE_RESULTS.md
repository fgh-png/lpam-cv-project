# Aggressive expansion experiment record

Completed 20/20 development pairs. Partial means are not the complete dataset.

| Group | RGB L2 | PSNR | SSIM | ZNCC distance | Fixed original-seam SSIM | Losses vs LPAM |
|---|---:|---:|---:|---:|---:|---|
| fixed16 | 0.09750 | 26.46682 | 0.72510 | 0.11982 | 0.73324 | [1, 14] |
| fixed32 | 0.09716 | 26.47425 | 0.72197 | 0.12234 | 0.73392 | [1, 4, 9, 12, 20] |
| fixed64 | 0.09729 | 26.42188 | 0.72388 | 0.12047 | 0.73727 | [1, 2, 12, 14, 16] |
| best0 | 0.09589 | 26.59863 | 0.72777 | 0.11918 | 0.72783 | [] |
| best32 | 0.09428 | 26.79649 | 0.73673 | 0.11253 | 0.73165 | [] |
| best64 | 0.09358 | 26.84140 | 0.73946 | 0.11167 | 0.73485 | [] |

Selection directly maximizes own-seam SSIM. Check fixed-position scores, other metrics, images and geometry before claiming improvement. Whole-support fold rates vary with support size and are not global deformation maps.

Protocol: [AGGRESSIVE_EXPERIMENT.md](AGGRESSIVE_EXPERIMENT.md). No course report/PDF is generated.
