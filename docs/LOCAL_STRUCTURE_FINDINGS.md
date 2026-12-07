# Local structure inspection findings

This is an experiment record, not the course report. No method parameters were changed. Five frozen independent pairs (local IDs 1..5 correspond to public Parallax sources 001/005/009/011/013) and the known development failure pair 20 were inspected. Four methods per pair were exported: original LPAM, original-size gate-only, best32 and best64. All 24 exported composites and masks match existing outputs; original LPAM floating-point frame parity also passes at 1e-10. Frozen algorithm hashes remain unchanged.

## What was checked

The audit compares composed backward coordinate maps on the **same source-A pixels**, within the union of all committed supports and visible as A in all four outputs. It also retains an initial-validity domain in JSON to expose warps hidden by changing source ownership. The shared domain is neither the whole panorama nor a ground-truth scene domain.

Nonpositive determinants, robust negative determinants (< -0.001), near singular maps (absolute determinant <= 0.001), strong scaling (largest singular value > 2 or smallest < 0.5), anisotropy and displacement are recorded. Thresholds are diagnostic; they were not used to select or reject test outputs. A nonpositive determinant can describe a fold or collapsed/clamped sampling; it is not automatically a visible fold.

All detected cores were cropped at identical coordinates across methods. The largest visible best64 nonpositive-determinant cluster was additionally cropped when present. All **19** crop sheets were inspected, rather than choosing only successful scenes. The aligned source A is included for structural context; it is not a ground-truth panorama because the output can legitimately use source B at another perspective.

## Findings

| Sample | Shared-domain strong-scale pixels: LPAM / best32 / best64 | Inspection |
|---|---|---|
| Parallax 001 | 10.112% / 6.934% / 6.934% | Some geometric risk decreases around the marina; mast/rigging risk remains. No dramatic, uniform visual improvement is established. |
| Parallax 005 | 5.352% / 1.660% / 2.686% | Rejecting the first original-size correction avoids a harmful update. best64 adds more deformation than best32, but the flagged added region is mostly sky near the tower, so the geometry flags alone do not establish damaged tower structure. |
| Parallax 009 | 4.114% / 3.765% / 3.765% | Canopy/column structure has no clear consistent improvement across the crops. A narrow high-deformation area near the fountain/wall remains in all methods; changing expansion does not resolve the inherited problem. |
| Parallax 011 | 1.279% / 0% / 0% | All competitive variants skip the original correction. The gain is explained by avoiding an update; expansion contributes no additional benefit. |
| Parallax 013 | 2.707% / 2.704% / 2.716% | Dome and roof crops are broadly similar. Residual deformation near the building boundary remains; expansion supplies no clear structural breakthrough. |
| Development 20 | 0.544% / 2.481% / 10.434% | best64 introduces conspicuous stretching and repeated-looking contours around the blue car window/mirror. This is a concrete visual failure despite a higher seam SSIM. best32 avoids the severe best64 artifact, but is not deformation-free. |

For development pair 20, robust negative determinants in the shared support domain rise from **0.054%** (LPAM) to **1.841%** (best64); best32 has 0%. Own-seam SSIM nevertheless rises from **0.77271** to **0.80142** (best32: 0.79896). The first region selects margin 64 under best64, versus margin 16 under best32. Subsequent choices also differ, so the final artifact cannot yet be attributed solely to the first update without a stage-by-stage counterfactual.

## Interpretation and next experiment

The current selection objective considers seam SSIM, but has no penalty for local compression, stretching, structural bending or duplicated-looking edges. This explains why a geometrically harmful candidate is eligible and can win. A zero-displacement perimeter constrains the boundary value only; it does not bound derivatives in the transition band or throughout the patch. For a tapered displacement `u = w*v`, its derivative contains both `w*grad(v)` and `v*grad(w)`. Large flow or abrupt flow changes can therefore remain problematic. These are mechanisms supported by the implementation, not proof of the sole physical cause in each scene.

The next useful development experiment is **geometry-aware candidate ranking against the original-size alternative**, with stage-by-stage logging on development cases. Compare seam-only ranking with a soft penalty for added geometric distortion on a fixed pixel domain, retaining no-change/original-size candidates. Inspect whether the penalty rejects the bad pair-20 margin-64 candidate while preserving beneficial expansions. Do not reinstate blanket protection of every earlier rectangle without an ablation: overlap alone does not establish damage. Transition-width adaptation can be tested separately if stage diagnostics locate the distortion in the taper band.

These five independent pairs must not be reused to tune the new rule and then described as untouched validation. Any new algorithm informed by these findings needs fresh independent inputs. No new algorithm or geometry penalty has been implemented in this audit.

Artifacts: [numeric audit](../analysis/local_structure_audit.json), [domain table](LOCAL_STRUCTURE_AUDIT.md). Full crop sheets are generated locally under `assets/local_structure/`; selected release comparisons are committed under `assets/release/`.
