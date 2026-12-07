# Independent validation: tradeoffs

All five frozen input pairs completed all six groups (30 runs). No failed pairs were removed. Frozen algorithm/input hashes, mask exclusivity and greedy-score checks passed. Original-size observer outputs also match the original LPAM images and masks within 1e-10 on all five pairs.

| Source | Own-seam SSIM delta vs LPAM | Delta vs gate-only | Fixed original-seam SSIM delta | LPAM fold % | best64 fold % |
|---|---:|---:|---:|---:|---:|
| 001 | +0.00465 | +0.00465 | +0.00063 | 0.03681 | 0.02624 |
| 005 | +0.00991 | +0.00537 | -0.01829 | 0.28038 | 0.00069 |
| 009 | +0.01313 | +0.01313 | -0.00105 | 0.08533 | 0.08490 |
| 011 | +0.02979 | +0.00000 | -0.02958 | 0.00353 | 0.00000 |
| 013 | +0.01134 | +0.01134 | +0.01438 | 0.05069 | 0.05064 |

The mean own-seam SSIM rises from 0.82433 to 0.83810; PSNR rises from 30.77798 to 31.41454 dB. Relative to gate-only (0.83120), expansion contributes +0.00690 SSIM, with four wins and one tie. best64 exceeds best32 by only 0.00047 on this sample.

The fixed original-seam SSIM instead changes from 0.84097 to 0.83419. ZNCC distance increases from 0.04402 to 0.04580 (worse). The results support an improvement in the selected seam objective, not a claim of uniformly improved alignment or perceptual quality.

Fixed expansion is unreliable: fixed16 loses on sources 005/009, while fixed32/fixed64 lose on 001/009. Source 011 gains through rejecting an original-size update; expansion adds no benefit there. The overview comparison shows broadly similar panoramas, so metric changes should not be described as dramatic visual improvements.

Fold fractions use composed source-coordinate maps relative to the initial aligned canvas. Their evaluation domains depend on the final seam, so lower fractions alone cannot prove better geometry. Added/lost coverage is relative to the original LPAM output, not scene ground truth. All five best64 outputs lose zero coverage pixels; source 013 adds 84 pixels.

This is a small public-data validation sample, not a full benchmark. Parameters remain frozen. Any algorithm changes based on these outcomes require a fresh test set. The earlier development source 20 remains a geometry failure example. No course report/PDF was generated.
