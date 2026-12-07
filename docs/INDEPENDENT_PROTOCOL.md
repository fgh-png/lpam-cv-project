# Frozen independent-input validation and geometry observation

The current aggressive-expansion algorithm, metric implementation and
parameters were hashed and frozen before external outputs were generated.
See `configs/aggressive_independent_frozen_v1.json` and
`analysis/independent_input_manifest_frozen.json`.

Five input pairs from the public Parallax project were selected using a fixed
acquisition order, duplicate checks against development inputs and input-only
scene review. Previously inspected paper illustrations 003/007 were excluded
before testing. The selected source IDs are 001,005,009,011,013; local pair IDs
1--5 are only storage identifiers. The acquisition plan originally named an
earlier adaptive method; the current algorithm was chosen on development
results, then frozen before independent outputs. No new outputs informed
parameter selection, input replacement or stopping rules.

Run original LPAM once per input at native resolution with the historical
VLFeat frontend. Every extension reads that exact alignment cache. Keep all
six prespecified groups and all failures. Primary comparisons are through-64
versus original LPAM, versus no-expansion gating, and versus fixed16. Other
groups are reported rather than used to pick a winner on this test set.

## Geometry observation

Compose target-image sampling coordinate maps through every committed local
warp, using the same clamping and bicubic coordinate sampling as the image
pipeline. Measure nonpositive map Jacobians on valid source-A interior pixels
relative to the initial aligned canvas. Record the evaluated pixel count and
displacement percentile. Reference-image B is not locally warped.

Nine development outputs (three declared scenes × three modes) pass exact
image/mask parity after adding the observer. The observer is not used for
selection. Frozen algorithm hashes include it. An additional forced
original-size observer run checks equality with unmodified LPAM and supplies
its geometric reference. Whole-map statistics handle overlapping supports
more appropriately than averaging independent local fold rates, but remain
sampling-map proxies: they are not true scene correspondence, straight-line
annotation or perceptual ground truth. Seam changes also alter the evaluated
source-A pixel domain. No-fold maps can still exhibit strong stretching or
visible seams.

Times include the coordinate observer in all extension groups and are not
directly comparable with development runs without that observer or the paper
timing protocol. No runtime superiority is claimed.

## Outcome handling

Aggregate the same fully completed pairs across groups and display all
failures and missing runs explicitly. The five-pair sample cannot establish
broad generalization or exact benchmark reproduction. Do not retune on these
outputs. If they motivate a new method, treat them as development thereafter
and obtain a new independent evaluation set.

Results are in `AGGRESSIVE_INDEPENDENT_RESULTS.md`; no course-report PDF is
generated as part of this work.
