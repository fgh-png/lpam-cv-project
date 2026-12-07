# Main comparison, ablations and failure cases

The fixed course main is **visibility** (lambda0.1). The prospectively defined
primary comparison is against legacy geometry penalty, with seam-only as the
quality/geometry tradeoff reference. The user requested fixing a deliverable
main, not further tuning on the five evaluation pairs. Earlier strict
development qualification remains unmet and is not rewritten.

## Quantitative evidence

- [All20/fresh5 comparison](VISIBILITY_TOPOLOGY_RESULTS.md): all six methods,
  all successes/failures, per-pair SSIM and paired geometry domains.
- [Score validity](SCORE_SUPPORT_AUDIT_V2.md):30 output reconstructions,
  high-overlap windows and near-zero PSNR sensitivity.
- [Clean replay and repeated timing](DELIVERY_VERIFICATION.md): actual status
  and execution scope, separate from experimental quality claims.

## What each ablation establishes

| Comparison | Question |
|---|---|
| LPAM vs seam-only | Does support competition help beyond original-size LPAM? |
| Seam-only vs legacy | What geometry reduction costs seam consistency? |
| Legacy vs visibility | Does ownership/exposure accounting recover useful corrections? |
| Legacy vs topology | Does stronger topology cost alone help? |
| Visibility vs combined | Does stronger topology cost add value with ownership accounting? |

The last two fresh-input outputs have equal aggregate scores; stronger cost
is not automatically a better method. Visibility weighting and exposure
accounting are one module here; their subcomponents are not separately ablated.

## Failure and tradeoff index

| Case | Observation | Interpretation |
|---|---|---|
| Development20 | Seam-only stretches car window/mirror; main reduces this | Higher seam SSIM alone is not sufficient |
| Development9 | Uniform penalty loses SSIM and increases visible negative-map fraction; main recovers the seam-only output | Hidden-map cost differs from visible-output risk |
| Fresh015 | Car-body/wheel duplication persists across methods |82/3936 core pixels outside overlap block all positive expansions in our prototype |
| Fresh019 | Large parallax/foreground structure remains difficult | Same frozen registration for all methods; initial RANSAC reaches trial budget |
| Fresh021 | Main recovers a leaf/junction improvement suppressed by legacy; some samples leave overlap | High-overlap score check is necessary |
| Fresh023 | Main has lower SSIM than seam-only while reducing map risk | A quality/geometry tradeoff, not uniform dominance |

![Structure tradeoff](../assets/release/structure_tradeoff.jpg)

![Failure retained](../assets/release/failure015.jpg)

No scene geometry ground truth, universal visual improvement, full79-pair
paper reproduction or literature-wide novelty is claimed. Full panels are
generated locally by visualization scripts; selected release figures are
committed. Raw images and experiment caches are fetched/generated, not bundled.
