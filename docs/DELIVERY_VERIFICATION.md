# Delivery verification

**Completed:** fixed main method, clean-source replay, repeated serial timing and public entry smoke. Main method is visibility; parameters and prior experiment outcomes were not changed.

## Clean-source replay

A fixed GitHub source commit was obtained in an empty directory. Git clone initially succeeded, but subsequent Git transport repeatedly reset, so the corrected source was exported from the fixed-commit GitHub ZIP. All171 delivered text files matched their published source hashes before data/dependency installation. No old alignment or panorama cache was copied. A fresh MATLAB process ran restoredefaultpath; all custom function/MEX paths resolved inside that directory.

- Tested commit: `7fb244aad21bdab8a153104e072fa0fd974fa998`.
- Inputs25, methods6, comparisons150; decoded pixels and both masks match every reference.
- Maximum metric error: `7.11e-15` (tolerance1e-8); maximum H error: `0`.
- Upstream hashes checked: 141.
- Registration was recomputed from original images. H values in the reference file were used only for comparison.
- The public run_project entry generated a fresh023 panorama matching its reference.

This shares the installed MATLAB R2024b/toolboxes, Windows OS and Python interpreter. Python analysis uses a new venv with pinned versions; pip may reuse downloaded wheels. This is not a separately provisioned machine or OS.

Clean installation exposed and fixed the optional VLFeat documentation symlink extraction failure on Windows and fragile direct data downloads. Algorithms stayed unchanged.

## Repeated timing

CPU: AMD Ryzen 7 7840H with Radeon 780M Graphics; logical processors: 16. Default MATLAB threading, Windows balanced power plan, normal desktop scheduling. All20 native development pairs, 3 repetitions, 180 timed calls, one complete warmup per method on pair4 and cyclic method order. Every timed output retains exact image/mask hashes.

| Method | Mean of per-pair median seconds | Median of per-pair median seconds |
|---|---:|---:|
| LPAM | 3.536 | 3.127 |
| Seam-only | 8.691 | 7.689 |
| Visibility (main) | 8.820 | 7.904 |

The measured section is local correction: detection, SIFT Flow, graph cut, candidate scoring and required geometry. Registration, initial seam, final evaluation and IO are excluded. Public run metadata records those phases separately for the single entry smoke; those are not repeated end-to-end timings. Three repeats give coarse dispersion, not confidence intervals. Runtime is not the paper Table4 protocol and does not establish a speed claim against the paper.

![Repeated correction timing](../assets/release/timing.svg)

## Evidence and remaining limitations

`analysis/release_delivery_evidence_v1.json` contains the condensed verification. Raw repeat samples and per-pair median/IQR are in release_timing_runs_v1.csv and release_timing_pairs_v1.csv. Large raw outputs stay under the clean directory results/ and are not redistributed.

The published baseline table gap, strict internal condition failures, source015 car duplication, and mask-aware support limitations remain disclosed. The course report/PDF and actual member details are still pending by user instruction.
