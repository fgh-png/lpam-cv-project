# Aggressive support exploration: prespecified development experiment

## Question

Did the previous trigger, hard protection and geometry/core-quality gates
reject useful expansions, or is enlargement itself of limited value?
This experiment explores a less restrictive candidate set; it does not
promise visual improvement or establish which individual removed gate caused
any difference.

Use the same historical VLFeat alignment, native images, original defect
detector, SIFT Flow, ownership-aware taper and 21×21 final scorer. No previous
support is hard-protected. Core SSIM, fold and gradient thresholds do not
reject candidates; record geometry instead. Retain finite values, valid
expanded support and the established perimeter-label constraints.

| Group | Policy |
|---|---|
| fixed16 | Force valid 16-pixel expansion; original size if invalid |
| fixed32 | Force valid 32-pixel expansion; original size if invalid |
| fixed64 | Force valid 64-pixel expansion; original size if invalid |
| best0 | Current state versus original-size correction, no expansion |
| best32 | Greedy best SSIM over current, original size, 8/16/32 pixels |
| best64 | Greedy best SSIM over current, original size, 8/16/32/64 pixels |

Every candidate for a region is evaluated from the SAME incoming state. The
original-size candidate is a real competitor, fixing the reference mismatch
observed on pair 20. Enumerate all candidates, not the first acceptable one.
Use smaller margins on score ties. `best32` and `best64` can still diverge
across later regions: larger candidate sets do not guarantee a better final
greedy panorama, because early decisions affect future ones.

The objective is full own-seam SSIM, directly optimized by selection. This is
a finite-candidate greedy search, not a global/visual optimum or an independent
quality test. Record other consistency metrics, fixed original-seam SSIM,
selected margins, rejected-invalid counts, local folds and gradient magnitude,
coverage, masks, images and selection time. Larger support can dilute a
whole-support fold fraction, so interpret it with its region size and avoid
claims of globally improved geometry.

Validate fixed16 against the previous fixed-expansion output and best0 against
the previous gate-only output, including images, source masks and all four
metrics. First check cases 4/20 (previous losses) and 6 (previous useful
expansion), then run unchanged rules on all 20. No scenes are withheld tests.
Original LPAM and prior conservative adaptive results remain references.

If best64 cannot beat fixed expansion or best0 meaningfully, do not keep
relaxing thresholds on the same benchmark. If SSIM increases but fixed-position
or geometric quality degrades, do not label this an overall visual improvement.
This experiment generates logs and figures only, not the course report/PDF.
