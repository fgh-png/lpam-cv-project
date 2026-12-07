# Geometry-aware development experiment

The development plan is in GEOMETRY_DEVELOPMENT_PLAN.md. No course report/PDF was generated. The first four pilot weights all failed the joint development criteria. A follow-up probe at 0.1 was declared after examining utility-line crossings; it passed on the three pilots, retaining 87.2% of expansion gain above gate-only while reducing pair20 strong-scale risk by 76.3%. This is development tuning, not independent evidence.

Weight 0.1 and algorithm hashes were then frozen before all20 outputs. All 20 development pairs completed two groups (40 runs). Zero-weight parity matches the existing best64 metrics, masks and composite PNGs. The three pilot outputs also repeat exactly.

| Method | RGB L2 down | PSNR up | SSIM up | ZNCC distance down |
|---|---:|---:|---:|---:|
| LPAM | 0.09785 | 26.40258 | 0.72046 | 0.12484 |
| Original-size gate only | 0.09589 | 26.59863 | 0.72777 | 0.11918 |
| Seam-only multiscale | 0.09358 | 26.84140 | 0.73946 | 0.11167 |
| Geometry penalty 0.1 | 0.09408 | 26.81517 | 0.73710 | 0.11172 |

Full20 retention of the summed SSIM expansion gain above gate-only: 79.8%. Unlike the pilot, this is a broader development check and is not used to retune the weight.

| Diagnostic | Seam only | Geometry penalty |
|---|---:|---:|
| Mean common-domain strong-scale fraction | 5.621% | 4.534% |
| Mean common-domain negative determinant fraction | 0.413% | 0.291% |
| Fixed initial-seam SSIM | 0.73485 | 0.73254 |
| Expanded region choices | 31 | 24 |
| Skipped region choices | 7 | 15 |
| Lost coverage pixels | 0 | 0 |
| Single serial mean seconds, geometry included | 8.301 | 8.250 |

The paired mean strong-scale fraction decreases by 19.3%; the paired mean robust negative-determinant fraction decreases by 29.6%. Domains are identical across these two methods within each pair, intersecting their final source-A ownership and the union of committed supports. They are not entire panoramas. Full initially valid source-A support diagnostics are retained in JSON as a check against hiding distortion through seam changes. Fractions are averaged per pair, not pooled across pixels.

On the fixed initially valid source-A support domain (including pixels hidden by the final seam), the paired mean strong-scale fraction also decreases from 8.395% to 5.743%, and robust negative determinants from 1.095% to 0.517%. Thus the reduction is not solely an effect of changing final source ownership. These domains still do not supply ground-truth scene geometry.

SSIM losses versus seam-only: [1, 2, 4, 6, 9, 11, 12, 14, 15, 16, 17, 20]. Wins: [19]. Losses versus gate-only: [9]; versus original LPAM: [9]. All are retained, not filtered.

## Pairwise tradeoffs

| Pair | SSIM change vs seam-only | Common scale %: old / new | Common negative %: old / new |
|---|---:|---:|---:|
| 1 | -0.01002 | 0.211 / 0.136 | 0.000 / 0.000 |
| 2 | -0.00796 | 1.172 / 1.172 | 0.682 / 0.682 |
| 3 | +0.00000 | 0.514 / 0.514 | 0.000 / 0.000 |
| 4 | -0.01161 | 1.556 / 0.160 | 0.090 / 0.000 |
| 5 | +0.00000 | 6.062 / 6.062 | 1.024 / 1.024 |
| 6 | -0.00221 | 2.633 / 2.601 | 0.150 / 0.150 |
| 7 | +0.00000 | 5.814 / 5.814 | 0.952 / 0.952 |
| 8 | +0.00000 | 0.000 / 0.000 | 0.000 / 0.000 |
| 9 | -0.00589 | 7.967 / 0.739 | 0.032 / 0.353 |
| 10 | +0.00000 | 0.000 / 0.000 | 0.000 / 0.000 |
| 11 | -0.00137 | 2.392 / 0.000 | 0.728 / 0.000 |
| 12 | -0.00120 | 0.819 / 0.793 | 0.005 / 0.000 |
| 13 | +0.00000 | 0.000 / 0.000 | 0.000 / 0.000 |
| 14 | -0.00137 | 0.969 / 0.141 | 0.060 / 0.025 |
| 15 | -0.00146 | 2.873 / 2.616 | 0.252 / 0.201 |
| 16 | -0.00008 | 8.808 / 8.808 | 0.888 / 0.888 |
| 17 | -0.00196 | 2.986 / 2.830 | 0.005 / 0.005 |
| 18 | +0.00000 | 55.275 / 55.275 | 1.534 / 1.534 |
| 19 | +0.00039 | 1.858 / 0.536 | 0.016 / 0.000 |
| 20 | -0.00245 | 10.515 / 2.491 | 1.840 / 0.000 |

The method changes candidate ranking, not SIFT Flow or graph-cut optimization. It measures added damage on a fixed core-plus64 initially valid source-A domain, including pixels a later seam could hide. Positive per-pixel increases are penalized; improvements elsewhere cannot cancel newly introduced damage. No blanket earlier-region protection, structure weights or new hard topology veto was added.

Map singular values and determinants are diagnostics without geometric ground truth. Their reduction is not proof of improved straightness or perceptual quality. Higher own-seam SSIM is not an independent quality measure because it participates in selection. Runtime includes geometry bookkeeping and is a single serial observation, not a repeated speed benchmark.

## Remaining checks

Local comparisons were inspected for pair20, the largest SSIM regressions (1/2/4), the below-LPAM case9, and the only SSIM win case19. In pair20 the conspicuous car-window/mirror stretch is reduced, but the output is not established as distortion-free. Pair2 illustrates a limit: the candidate changes from margin16 to64 and loses SSIM while the common-visible-domain scale/negative fractions stay unchanged; the selector also penalizes hidden initially valid source-A pixels. Pair4 skips the fifth correction and retains a visible curb discontinuity that the seam-only correction improves. Pair9 trades much lower scale flags for a higher negative-determinant fraction, and is worse in SSIM than LPAM. These failures show that the scalar cost and visible structural quality are not interchangeable. No automatic edge-duplication or straightness ground truth was available.

Do not tune on these full20 outcomes while presenting the same run as validation. The earlier five independent inputs informed this proposal, so a fresh frozen-input validation is still required. Geometry penalties do not establish literature-wide novelty or solve the paper-baseline reproduction gap. Further work should isolate visible versus hidden map penalties and added topology cost before adding structure weights or changing flow smoothing.

Evidence: `analysis/geometry_selection_full20_v1_summary.json`, `analysis/geometry_full20_validation.json`, `configs/geometry_selection_full20_frozen_v1.json`, and `assets/geometry_selection_full20_v1/`.
