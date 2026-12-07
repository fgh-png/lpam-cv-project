# Geometry-aware candidate selection: development plan

## Scope and fixed controls

Keep SIFT Flow, 21x21 scoring, candidate margins [0,8,16,32,64], graph cuts and ownership taper unchanged. Implement a separate selector; do not edit the frozen previous method. No neural network, blanket protection of previous rectangles, structure-weight tuning or transition-width change in this first experiment.

## Steps and decision rules

1. **Correctness.** With penalty weight zero, require composite PNGs, masks and metrics to match existing best64 outputs. Keep no-change and original-size alternatives. Record every candidate's score and geometry cost, including invalid candidates.
2. **Pilot.** Use the previously inspected development pairs 4, 6 and 20. Run predeclared weights 0, 0.05, 0.2 and 0.5. The cost is newly introduced deformation relative to the incoming composed coordinate map, on the SAME fixed core-plus-64 valid source-A domain for every candidate. No region-size-dependent averaging and no seam-dependent domain changes.
3. **Pilot acceptance.** A candidate weight must reduce pair-20 strong-scale pixels by at least 50% relative to seam-only, retain at least 80% of the aggregate SSIM gain above gate-only across the three pilots, and choose at least one expanded region. These are development criteria, not teacher requirements or statistical confidence claims. Choose the smallest weight satisfying them. If none passes, report the tradeoff and diagnose before adding another module.
4. **Full development check.** If a pilot weight passes, freeze that choice for the full 20 development pairs. Compare seam-only and geometry-aware outputs on a common visible-A support domain. Report all four official metrics, fixed original-seam scores, fold/collapse/scale diagnostics, chosen margins, coverage, regressions and diagnostic crops. A complete no-expansion collapse or serious losses are not success.
5. **Next iteration only if justified.** Separate ablations for structure weighting, transition width and hard safety conditions. Do not add these simultaneously based on the same failure image.
6. **Fresh validation.** The existing five independent results informed the proposal, so they cannot serve as untouched validation for this new method. Acquire fresh inputs only after development choices are frozen. Do not generate the course report/PDF during these experiments.

## Proposed diagnostic cost

Let J be the derivative of the composed backward sampling map, with singular values smax/smin. At each pixel use a capped strong-scale log hinge plus penalties for robust negative or near-zero determinant. The selector subtracts lambda times the mean positive per-pixel cost increase relative to the incoming map. Penalty is for added damage, not all inherited damage. The fixed domain includes initially valid source-A pixels even if the seam later hides them; visible-output geometry is reported separately.

The selector requires nondecreasing own-seam SSIM and maximizes `SSIM gain - lambda * added geometry cost`, with no-change utility zero. This is sequential greedy selection, not a global optimum or perceptual-quality oracle. Every decision is evaluated from the same incoming state. Geometry is a map diagnostic without scene ground truth.

## Follow-up after initial pilot

The four initial weights all failed the joint acceptance criteria: 0.05 did not reduce pair20 scale risk; 0.2 reduced it by 76% but retained only 71% of aggregate pilot gain; 0.5 was overconservative. Candidate utility lines put the first pair20 margin64/margin16 crossing near lambda=0.0564. Before running any additional outputs, declare a development-only probe at lambda=0.1 on the SAME three pilot images. Acceptance criteria and algorithm remain unchanged. This is a data-informed follow-up, not part of the original predeclared four-weight trial and not independent evidence.
