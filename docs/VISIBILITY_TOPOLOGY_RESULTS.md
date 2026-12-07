# Visibility/topology development and fresh-input validation

This cycle continued through the full development factorial and a frozen fresh-input comparison. No course report/PDF was generated. Development: all20 previously inspected pairs, four groups, 80 runs. Fresh inputs: public Parallax sources015/017/019/021/023, selected in fixed order using input-only duplicate and scene checks, before any method outputs. No replacement based on scores.

## Mechanism

The visibility factor keeps a fixed ROI denominator, weights currently-or-candidate-visible A pixels at1 and hidden pixels at0.1, and charges existing map risk when newly exposed. The topology factor increases its coefficient from2 to10. Lambda remains0.1. No changes to SIFT Flow, margin candidates, graph cuts or taper. The visibility module combines weighting and exposure accounting; these two subcomponents have not been separately ablated.

## All20 development

| Mode | RGB L2 down | PSNR up | SSIM up | ZNCC distance down | Shared scale % | Shared negative % |
|---|---:|---:|---:|---:|---:|---:|
| seam_only | 0.09358 | 26.84140 | 0.73946 | 0.11167 | 5.588 | 0.408 |
| legacy | 0.09408 | 26.81517 | 0.73710 | 0.11172 | 4.505 | 0.287 |
| visible | 0.09382 | 26.84769 | 0.73936 | 0.11061 | 5.142 | 0.297 |
| topology | 0.09531 | 26.68849 | 0.73324 | 0.11377 | 3.934 | 0.212 |
| combined | 0.09391 | 26.83590 | 0.73861 | 0.11109 | 5.043 | 0.249 |

Predeclared development selection: **None**. A null/None result means no mode met every condition; it must not be relabeled successful because it performs well on one case. All ablations are retained.

- visible: conditions={'mean_quality': True, 'mean_negative': False, 'mean_scale': False, 'pair9_quality': True, 'pair9_negative': True, 'pair20_scale': True, 'expansion': True}
- topology: conditions={'mean_quality': False, 'mean_negative': True, 'mean_scale': True, 'pair9_quality': True, 'pair9_negative': False, 'pair20_scale': True, 'expansion': True}
- combined: conditions={'mean_quality': True, 'mean_negative': True, 'mean_scale': False, 'pair9_quality': True, 'pair9_negative': True, 'pair20_scale': True, 'expansion': True}

Geometry domains are shared across seam-only and all four modes within each pair, intersecting final source-A ownership and the union of committed supports. Means are per-pair averages, not whole-panorama damaged-pixel fractions. The initially valid source-A support domain is also retained in JSON, including hidden pixels. Domain definitions differ from earlier two-mode studies, so compare geometry percentages within this table.

## Frozen fresh-input comparison

Completed 5/5; failures 0. Every failure is retained. Means use the same fully completed pairs for every mode. Primary hypothesis was visibility-only versus legacy, with seam-only as tradeoff reference; secondary modes cannot be selected retrospectively as the final method on these inputs.

| Mode | RGB L2 down | PSNR up | SSIM up | ZNCC distance down | Shared scale % | Shared negative % |
|---|---:|---:|---:|---:|---:|---:|
| seam_only | 0.05546 | 36.35842 | 0.78162 | 0.14182 | 8.230 | 0.975 |
| legacy | 0.05681 | 32.53698 | 0.77257 | 0.15553 | 3.682 | 0.451 |
| visible | 0.05608 | 33.44150 | 0.77973 | 0.14757 | 5.027 | 0.447 |
| topology | 0.06123 | 32.10519 | 0.76299 | 0.16463 | 1.407 | 0.235 |
| combined | 0.05608 | 33.44150 | 0.77973 | 0.14757 | 5.027 | 0.447 |

Visibility SSIM wins versus legacy: ['015', '019', '021', '023']; losses: []. Visibility SSIM losses versus original LPAM: [].

| Source | LPAM SSIM | Seam-only SSIM | Legacy SSIM | Visibility SSIM | Topology SSIM | Combined SSIM |
|---|---:|---:|---:|---:|---:|---:|
| 015 | 0.76005 | 0.78311 | 0.77768 | 0.78142 | 0.77232 | 0.78142 |
| 017 | 0.89175 | 0.90950 | 0.90950 | 0.90950 | 0.90950 | 0.90950 |
| 019 | 0.53052 | 0.55655 | 0.53658 | 0.55585 | 0.53658 | 0.55585 |
| 021 | 0.79906 | 0.84640 | 0.83631 | 0.84640 | 0.80211 | 0.84640 |
| 023 | 0.79655 | 0.81253 | 0.80279 | 0.80547 | 0.79443 | 0.80547 |

| Source | Shared pixels | Scale %: seam / visibility | Negative %: seam / visibility |
|---|---:|---:|---:|
| 015 | 19249 | 9.393 / 0.857 | 1.751 / 0.078 |
| 017 | 20219 | 2.705 / 2.705 | 0.707 / 0.707 |
| 019 | 32899 | 10.204 / 6.204 | 0.611 / 0.149 |
| 021 | 11093 | 14.505 / 14.505 | 1.289 / 1.289 |
| 023 | 52916 | 4.341 / 0.864 | 0.518 / 0.009 |

## Inspection and remaining bottleneck

Overview and targeted local crops across all five fresh scenes were inspected. Source015 retains a conspicuous doubled car wheel/body contour across all methods. Source019 still contains difficult occlusion/foreground structure; source021 visibility improves a leaf/junction that the legacy penalty leaves discontinuous, but does not establish general structure preservation. No automated ground-truth straightness or duplicate-edge count is available.

The support-feasibility audit identifies a concrete limitation: 8 of25 detected cores already contain pixels outside the initial overlap. For source015 region1,82 of3936 core pixels lie outside overlap. Every positive symmetric expansion is rejected, and no one-sided rectangle containing that unchanged core can satisfy complete-overlap validity. This full-overlap gate was introduced in our expanded-support prototype; it is not attributed to the original paper. The original-size correction lowers seam SSIM and is also rejected, leaving the doubled car uncorrected. Three other cores with fully valid interiors permit one-sided expansion despite having no valid symmetric expansion. Thus continued lambda tuning alone cannot address these blocked cases. A future separate development study should consider validity-mask-aware support/correspondence and validity-constrained cutting, preserving the current frozen comparison. This is not implemented in this cycle.

## Score-support audit

All30 fresh outputs were rerun for score reconstruction. Filtering to centers inside overlap with at least90% window overlap retains the primary four wins/one tie: visibility mean SSIM0.77957 versus legacy0.77084 and seam-only0.78157. See SCORE_SUPPORT_AUDIT_V2.md. Source015 official PSNR is sensitive to finite near-zero errors above300dB; a uniform100dB cap changes the seam-only mean from55.57 to42.93dB. Official results remain unchanged, and this PSNR difference is not evidence of a comparable visual improvement.

## Limits

The sample is five public pairs, not a new dataset, complete benchmark or statistically established superiority. Initial registration on017/019/021 emits a maximum-RANSAC-trials warning under the unchanged historical2000-trial setting. Outputs were retained and every method reads the same cached alignment; no seed, threshold or trial-count tuning was performed. Low quality can therefore also reflect the initial alignment. The scalar selection objective includes SSIM, so own-seam SSIM is not independent perceptual evidence. Coordinate-map scale and determinant diagnostics do not supply scene ground truth or count visible duplicated edges. Inspect actual crops for ghosting and bent structures. Fresh results were not used to tune the tested methods; any next revision must treat these inputs as development and use other fresh inputs.

Data source: https://web.cecs.pdx.edu/~fliu/project/stitch/dataset.html . Input hashes, duplicate matches and scene-review record: `analysis/visibility_fresh_input_manifest_frozen.json`. Algorithm/input freeze: `configs/visibility_fresh_frozen_v2.json`.

Evidence: `analysis/geometry_visibility_full20_v2_summary.json`, `analysis/geometry_visibility_fresh_v2_summary.json`, both validation JSON files, and all overview/crop sheets under `assets/geometry_visibility_*_v2/`.
