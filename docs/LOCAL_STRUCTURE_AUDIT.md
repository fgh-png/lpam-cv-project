# Local structure and deformation audit

Five frozen independent pairs and previously identified development failure pair 20.

Diagnostic exports reproduce existing images and masks exactly (LPAM floating-point frames also match within 1e-10). The frozen algorithm is unchanged. All detected cores, plus the largest visible fold cluster if present, are shown with identical crops across methods.

The table uses a shared source-A pixel domain inside the union of committed supports. It avoids comparing different seam-dependent pixel sets. Scale flags mean maximum singular value >2 or minimum <0.5. They indicate strong deformation, not necessarily visible errors.

| Case | Shared pixels | LPAM J<=0 % | Gate J<=0 % | 32 J<=0 % | 64 J<=0 % | LPAM scale flag % | 64 scale flag % |
|---|---:|---:|---:|---:|---:|---:|---:|
| independent_1 | 10413 | 0.663 | 0.663 | 0.605 | 0.605 | 10.112 | 6.934 |
| independent_2 | 23861 | 2.301 | 0.000 | 0.000 | 0.008 | 5.352 | 2.686 |
| independent_3 | 22924 | 1.767 | 1.767 | 1.767 | 1.767 | 4.114 | 3.765 |
| independent_4 | 9073 | 0.143 | 0.000 | 0.000 | 0.000 | 1.279 | 0.000 |
| independent_5 | 30997 | 0.842 | 0.842 | 0.842 | 0.842 | 2.707 | 2.716 |
| development_20 | 24066 | 0.054 | 0.054 | 0.000 | 1.845 | 0.544 | 10.434 |

Backward coordinate maps describe deformation relative to initial aligned source A. No geometric ground truth, perceptual score or duplicate-edge count. Shared domains exclude changes in source ownership; initial domain includes potentially hidden warps. Percentages refer to support pixels, not the entire panorama.

Red marks nonpositive map determinant, including both folds and collapsed/clamped sampling. It must not be interpreted as a count of visible folds. The JSON separates robust negative determinants (<-1e-3) from near-singular maps (absolute determinant <=1e-3). Orange marks strong local scale change; cyan marks the final seam. Source A is a useful structural reference but is not a ground-truth panorama. Straightness and ghosting require inspecting the actual crops. No parameters were retuned.
