# Frozen independent validation record

Completed 5/5; failed 0; uncompleted 0. All failures are retained. Means use only the same fully completed pairs for all groups.

| Group | RGB L2 | PSNR | SSIM | ZNCC distance | Fixed original-seam SSIM |
|---|---:|---:|---:|---:|---:|
| fixed16 | 0.06483 | 30.63405 | 0.81559 | 0.04753 | 0.83978 |
| fixed32 | 0.06329 | 30.72054 | 0.82216 | 0.04728 | 0.84005 |
| fixed64 | 0.06283 | 30.69838 | 0.82507 | 0.04555 | 0.84199 |
| best0 | 0.06133 | 31.24394 | 0.83120 | 0.04834 | 0.83159 |
| best32 | 0.05961 | 31.42221 | 0.83763 | 0.04594 | 0.83329 |
| best64 | 0.05968 | 31.41454 | 0.83810 | 0.04580 | 0.83419 |

Configuration and algorithm hashes were frozen before outputs. The input list was selected by a fixed acquisition order, duplicate checks and input-only scene review. Known paper illustrations 003/007 were excluded before this test.

The target-image source coordinate map is composed through all committed local warps, and fold fraction is measured at valid source-A interior pixels relative to the initial aligned canvas. This is a geometric diagnostic, not a true scene-correspondence or perceptual ground truth. Pixel domains can differ as the seam changes. Observer parity on nine development outputs passed.

Own-seam SSIM is the selection objective, so its increase is not independent visual evidence. No parameters are changed from these results. The sample is small. No course report/PDF is generated.
