# Exploratory regional pilot

Three previously inspected author-dataset scenes, largest detected rectangle per scene.
The cached alignment is historical VLFeat. These are local crop scores, not full-image or paper-table scores.

| Pair | Mode | Patch SSIM | Max perimeter displacement | Nonpositive Jacobian fraction |
|---|---|---:|---:|---:|
| 1 | original | 0.31848 | 15.37095 | 0.01375 |
| 1 | context | 0.34055 | 12.80389 | 0.00558 |
| 1 | taper | 0.23804 | 0.00000 | 0.01096 |
| 1 | both | 0.25060 | 0.00000 | 0.00369 |
| 1 | context_ownership | 0.34004 | 12.80389 | 0.00727 |
| 10 | original | 0.17012 | 6.21080 | 0.01514 |
| 10 | context | 0.18263 | 7.91725 | 0.00343 |
| 10 | taper | 0.15728 | 0.00000 | 0.01505 |
| 10 | both | 0.17061 | 0.00000 | 0.01276 |
| 10 | context_ownership | 0.16857 | 3.87906 | 0.01276 |
| 18 | original | 0.53928 | 78.56724 | 0.03508 |
| 18 | context | 0.66673 | 6.21080 | 0.03559 |
| 18 | taper | 0.10494 | 0.00000 | 0.02678 |
| 18 | both | 0.36229 | 0.00000 | 0.02407 |
| 18 | context_ownership | 0.66597 | 6.21080 | 0.03559 |

## Interpretation

- Context-only raises local SSIM on all three selected boxes (1: 0.31848→0.34055; 10: 0.17012→0.18263; 18: 0.53928→0.66673). This is a pilot observation, not a generalization claim.
- All-edge taper forces zero perimeter displacement but reduces alignment quality, especially in the narrow box of pair 18. An exact boundary constraint can be too restrictive.
- Context plus source-ownership taper gives SSIM 0.34004, 0.16857, 0.66597. It retains most context gains on pairs 1/18, but is below original on pair 10. Context-only remains stronger on these three SSIM measurements.
- A-owned perimeter displacement is exactly zero in the ownership version. Nonpositive Jacobians remain present; boundary identity alone does not prevent interior foldovers.
- Original-mode output parity with upstream passed on all three crops. Those properties are checked in MATLAB, not inferred from a favorable image.
- No final variant has been selected. Full-image integration, label-preservation checks, fixed-support/visual evaluation, and independent data remain necessary.

Derived images are credited to the LPAM upstream sample dataset.

Post-cut source ownership on all valid perimeter pixels was also checked: zero changed labels on all three ownership-pilot crops.
