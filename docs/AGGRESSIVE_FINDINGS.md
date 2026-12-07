# Findings: aggressive support exploration

All 20 inspected author-dataset pairs completed six groups (120 full-panorama
runs) with unchanged alignment caches and the prespecified configuration.
Reference parity, masks, finite outputs, perimeter labels and per-step greedy
candidate selection checks passed. Upstream source hashes remain unchanged.

## Quantitative development results

| Method | RGB L2 ↓ | PSNR ↑ | Own-seam SSIM ↑ | ZNCC distance ↓ | Fixed original-seam SSIM ↑ |
|---|---:|---:|---:|---:|---:|
| Original LPAM | 0.09785 | 26.40258 | 0.72046 | 0.12484 | 0.73066 |
| Fixed +16 | 0.09750 | 26.46682 | 0.72510 | 0.11982 | 0.73324 |
| Fixed +32 | 0.09716 | 26.47425 | 0.72197 | 0.12234 | 0.73392 |
| Fixed +64 | 0.09729 | 26.42188 | 0.72388 | 0.12047 | 0.73727 |
| No expansion, candidate gate | 0.09589 | 26.59863 | 0.72777 | 0.11918 | 0.72783 |
| Competition through +32 | 0.09428 | 26.79649 | 0.73673 | 0.11253 | 0.73165 |
| Competition through +64 | 0.09358 | 26.84140 | 0.73946 | 0.11167 | 0.73485 |

The through-64 group gains approximately 0.01900 own-seam SSIM over original
LPAM and 0.01170 over the no-expansion gate. It beats the no-expansion gate
on 14 pairs and ties on 6, with no measured loss in that score. It beats the
through-32 group on six pairs (1,4,6,14,17,20), ties on the remainder and has
no measured loss. These are observations on development data, not guarantees
of greedy search or independent generalization.

## What this changes in our interpretation

- More permissive candidate exploration has measurable value beyond merely
  rejecting poor original corrections. The previous v1 accepted only five
  expansions; through-64 selects a positive margin on 31 of 54 regions.
- Uniform enlargement is not the answer: fixed +32 and +64 regress on five
  pairs each relative to original LPAM; fixed +16 regresses on two. Average
  fixed +64 SSIM is below fixed +16.
- The through-64 selected margins are: no modification 7, original size 16,
  +8 on 8, +16 on 5, +32 on 8, +64 on 10 regions. The procedure benefits from
  retaining original-size and smaller alternatives rather than always growing.
- Valid-overlap constraints still matter: 27/54 nominal +64 candidates cannot
  be tested under the retained complete-overlap validity rule.

## Limits and costs

Selection directly maximizes own-seam SSIM. Other metrics and fixed original
positions also improve in the through-64 mean, but this is not ground-truth
visual or geometric validation. In the predeclared diagnostic crop of pair
20, vehicle-edge duplication/stretching remains visible despite a higher
score. Local flow folds are still present. Whole-support fold fractions
vary with support size and cannot establish better global geometry.

Single serial implementation timings for local correction plus candidate
selection average about 8.13 s for through-64 versus 3.71 s for no expansion,
excluding initial registration, final scoring outside selection and file IO.
They are not repeated runtime benchmarks or comparable to paper Table 4.

All 20 inputs were observed during development. No independent test has
been run, and the published-paper baseline discrepancy remains unresolved.
Beating a published number with an objective-selected extension would not
constitute reproducing that paper's baseline or proving overall superiority.

## Next validation

Freeze this finite-candidate policy before independent input evaluation.
Inspect geometric failures and consider a separately tested soft geometry
tradeoff, rather than reinstating all prior hard gates. If independent
outcomes are used to redesign the method, reclassify them as development.
Literature-wide novelty is not established by these experiments.

Evidence: `analysis/aggressive_summary.json`, `analysis/aggressive_pairs.csv`,
`analysis/aggressive_scale_choices.json`, `analysis/aggressive_validation.json`,
and `assets/aggressive_cases_4_20_6.png`. No course-report PDF is generated.
