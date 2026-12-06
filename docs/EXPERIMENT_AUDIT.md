# Experimental completeness audit

Status is evidence-based; a successful run is not a reproduced paper table.

| Requirement | Current evidence | Remaining work |
|---|---|---|
| Dataset identity | 20 pairs visually correspond to Figure 4; hashes pinned | Author input manifest, dimensions and direction confirmation |
| Strict baseline | Native-resolution MATLAB-SIFT and historical VLFeat runs, 20/20 each | Exact Table 2 values still unmatched |
| Source integrity | All upstream hashes unchanged | MEX source rebuild is not yet verified |
| Evaluation | Four official metrics, true RMSE supplement, weighted/unweighted means | Author per-pair oracle and aggregation entry point |
| Failure analysis | Cases 1,10,11; improvement control 18; warnings retained | Geometric annotations and independent examples |
| First modification | Four acceptance-gate groups, 20/20 each | Gate did not improve overall quality; retain negative result |
| New proposal | Regional context/boundary prototype with parity checks | Full-panorama integration, all regions, all 20 pairs |
| Ablations | Regional context, all-edge taper, both, ownership variant | Full-panorama context × ownership 2×2 ablation |
| Generalization | None; all bundled scenes inspected | Independent public/captured pairs after freezing parameters |
| Robustness | RANSAC budget 2000→20000; precision/type audit | Development-only context/band-width sensitivity; reverse image direction as a separately labelled stress test |
| Efficiency | Baseline stage times and diagnostic times saved | Serial matched-hardware timing of final variants, separate alignment/seam/flow/IO |
| Geometry | Prototype Jacobian and displacement diagnostics | Panorama-wide folds, support loss, line deformation, object duplication |
| Code reproducibility | Environment/MEX smoke checks, saved inputs and intermediates | Clean checkout end-to-end test; exact dependency rebuild |
| Deliverables | English README and documentation prepared | Actual GitHub publication, English PDF report, real member contributions |

## Priority

**Required before claiming our modification works:** integrate it into the
full pipeline, compare the four context/ownership groups on identical cached
VLFeat alignments, include all successes and failures, inspect source masks
and geometry, and validate on independent data. Improvement on three selected
local boxes is insufficient.

**Required before claiming an exact paper reproduction:** confirm the input
manifest and obtain reference initial alignment/seam data and per-pair scores.
The 35 Parallax and 24 SEAGULL pairs and REW tables remain outside the current
20-pair scope. They are needed for a full-paper claim, not a claim limited to
the authors' 20-pair Homo subset.

**Useful additions:** an experiment screen recording, side-by-side demo and
seam/flow visualizations. These support the course's optional presentation
materials and do not replace quantitative experiments.

No train/test learning split or pretrained network checkpoint is needed for
LPAM. A development/evaluation separation is still needed for tuning our
algorithm parameters. Do not describe inspected scenes as unseen test data.
