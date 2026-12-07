# LPAM: visibility-aware local support selection

A computer vision course project based on **Leveraging Local Patch Alignment
to Seam-cutting for Large Parallax Image Stitching**, ICCV 2025.
The fixed main method selects local correction supports using seam consistency
and visibility-aware geometric cost. It preserves SIFT Flow and graph cuts;
there is no neural network or training stage.

[Paper](https://openaccess.thecvf.com/content/ICCV2025/papers/Liao_Leveraging_Local_Patch_Alignment_to_Seam-cutting_for_Large_Parallax_Image_ICCV_2025_paper.pdf)
| [Official source](https://github.com/tlliao/LPAM_seam-cutting)
| [Method](docs/INNOVATION.md)
| [Code map](docs/CODE_MAP.md)
| [Experiments](docs/VISIBILITY_TOPOLOGY_RESULTS.md)
| [Controls and failure index](docs/RESULTS_INDEX.md)
| [Delivery verification](docs/DELIVERY_VERIFICATION.md)

**Main release:** `visibility`, lambda = 0.1, hidden-pixel weight 0.1 and topology
coefficient 2. Parameters are fixed in [main_method_v1.json](configs/main_method_v1.json).
This is a quality/geometry tradeoff. No variant passed every strict internal
development condition; exact published baseline values and uniform perceptual
superiority are not established. Clean-source replay passed all 150 outputs
(25 pairs, six methods), and all 180 repeated timing runs retained exact
pixel/mask parity. See the verification record for scope and evidence.

```mermaid
flowchart LR
  A[Image pair] --> B[VLFeat and homography]
  B --> C[Initial seam and problem regions]
  C --> D[SIFT Flow and local cuts at candidate scales]
  D --> E[Seam gain and visibility-aware map cost]
  E --> F[Greedy commit and panorama]
```

## Main result and retained failure

![Development20: structure tradeoff](assets/release/structure_tradeoff.jpg)

![Fresh015: car duplication remains](assets/release/failure015.jpg)

The main method reduces the severe development20 car-window/mirror distortion.
Fresh015 still has duplicated car contours. Both are retained in the analysis.
Its partially invalid core blocks every positive rectangular expansion under
our complete-overlap gate. Changing the penalty weight cannot fix that gate.

## Requirements: software

- Windows x64, MATLAB **R2024b Update10**.
- PowerShell, `curl.exe` and `tar.exe` for the pinned dependency downloads.
- Image Processing Toolbox and Computer Vision Toolbox 24.2.
- Pinned upstream LPAM, including the supplied Windows MEX files, and
  **VLFeat 0.9.21**. Source rebuild of the MEX files has not been verified.
- Python 3.13 for the tested locked analysis environment. Fetching itself uses
  only Python's standard library.

No CUDA GPU or rented GPU server is required. MATLAB/toolbox licenses are not
distributed. Respect all [third-party notices](docs/THIRD_PARTY_NOTICES.md).

## Pretrained models

**Not applicable.** This classical method has no learned checkpoint.
Executable MEX dependencies are not trained weights. Algorithm parameters,
source hashes and test references are included instead.

## Preparation for testing

Run from this repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-analysis-lock.txt
powershell -ExecutionPolicy Bypass -File scripts/Fetch-Upstream.ps1
powershell -ExecutionPolicy Bypass -File scripts/Fetch-VLFeat.ps1
python scripts/fetch_visibility_fresh_inputs.py
```

LPAM commit: `c82c91a7817035a49c74783590cb534676480092`.
VLFeat archive SHA256 is verified by its fetch script; all 141 upstream files
are checked against [source_manifest.json](source_manifest.json).
Fetch scripts preserve existing directories. Source and data are downloaded
into `third_party/`, excluded from Git. Fresh inputs are public Parallax
sources 015/017/019/021/023, verified against frozen input hashes.

## Stitch your own image pair

In MATLAB:

```matlab
addpath('matlab');
run_project('left.jpg','right.jpg','results/my_panorama');
```

An executable example after the preparation commands:

```matlab
run_project('third_party/visibility_fresh/inputs/023_left.jpg', ...
            'third_party/visibility_fresh/inputs/023_right.jpg', ...
            'results/demo023');
```

The default method is `visibility`. Output: `panorama.png`, both source masks
and `run.json` containing parameters, registration, metrics and phase timings.
An existing output directory is never overwritten. Native resolution is kept.
For a command-line test with MATLAB on PATH:

```powershell
matlab -batch "addpath('matlab'); run_project('third_party/visibility_fresh/inputs/023_left.jpg','third_party/visibility_fresh/inputs/023_right.jpg','results/cli_demo023');"
```

If MATLAB is not on PATH, invoke the same command using its full executable path.
Use a new output directory for each method:

```matlab
run_project('left.jpg','right.jpg','results/lpam','lpam');
run_project('left.jpg','right.jpg','results/seam_only','seam_only');
```

## Reproduce the complete comparison

From a fresh MATLAB process and clean source directory:

```matlab
restoredefaultpath;
addpath('matlab');
run_release_validation('all');
benchmark_release(3);
```

Validation recomputes alignment, the initial seam and all six methods for
all 20 development pairs and five frozen fresh pairs. It does not load old
registration/panorama caches. Every result is compared with expected metrics
(tolerance 1e-8), decoded image pixels and masks. Reference H matrices are
only checked after recomputing registration, never used for inference.

The benchmark measures serial local correction on all 20 pairs, with warmups,
three repetitions and cyclic method order. It includes candidate scoring and
required geometry, excludes registration/initial seam/final scoring/IO, and
checks every timed output. It is not an end-to-end latency or paper Table4
reproduction. Results go to `results/`, excluded from Git.

## Controls and ablations

| Method argument | Role |
|---|---|
| `lpam` | Original LPAM, using its corrected image outputs |
| `seam_only` | Support competition by seam SSIM |
| `legacy` | Uniform geometry penalty |
| `visibility` | Main: visibility weighting plus exposure accounting |
| `topology` | Stronger topology penalty only |
| `combined` | Visibility plus stronger topology penalty |

The visibility module contains weighting and exposure accounting; these two
subcomponents have not been separately ablated. Original-size and no-change
alternatives remain available. The 21x21 evaluation window is unchanged.

## Repeated local-correction timing

![Repeated timing](assets/release/timing.svg)

On the Ryzen 7 7840H CPU, mean per-pair median correction time is **3.536 s**
for LPAM, **8.691 s** for seam-only and **8.820 s** for the main method.
This covers 20 pairs, three repetitions per method, warmups and output checks.
It excludes registration, initial seam, final evaluation and IO; it is not
end-to-end latency. Raw samples and dispersion are linked in the
[verification record](docs/DELIVERY_VERIFICATION.md).

## Results

| Method |20 development pairs: SSIM |5 fresh pairs: SSIM |
|---|---:|---:|
| LPAM |0.72046 |0.75559 |
| Seam-only |0.73946 |0.78162 |
| Legacy penalty |0.73710 |0.77257 |
| **Visibility (main)** |**0.73936** |**0.77973** |
| Topology-only |0.73324 |0.76299 |
| Combined |0.73861 |0.77973 |

On the fresh pairs, visibility improves SSIM over legacy on four and ties on
one. Against seam-only, common local-support scale-risk fraction falls from
8.230% to 5.027%, and negative-map fraction from 0.975% to 0.447%. Scaling remains
higher than legacy's 3.682%. These are paired map diagnostics, not whole-image
damage rates or scene ground truth. No method is presented as uniformly best.

All 20 pairs are development data. The fresh list, code and parameters were
frozen before method outputs; no test-time tuning or outcome-based replacement
was performed. All cases and [failures](docs/VISIBILITY_TOPOLOGY_RESULTS.md)
are retained. If these inputs guide another revision, use other fresh inputs
for that revision's validation.

## Scoring and reproduction limits

The official scores are local consistency around each final seam, not PSNR
against a ground-truth panorama. The first score is mean RGB L2, despite the
paper's RMSE label. The original scorer's infinite-PSNR replacement is kept.
Near-zero finite errors can exceed 300 dB; a large PSNR difference must not be
interpreted as a comparable perceptual gain. A [30-output support audit](docs/SCORE_SUPPORT_AUDIT_V2.md)
retains the main SSIM trend on high-overlap windows.

Our baseline Table2/Homo20 subset is SSIM 0.72046 versus published 0.742.
The initial alignment gap remains unresolved; source integrity and repeatable
H do not establish identical author preprocessing. Do not claim full paper
reproduction, all 79 paper inputs, or literature-wide novelty.

## Project files

`matlab/`: public entry and algorithms. `configs/`: fixed parameters and test
references. `scripts/`: fetch/analysis/checks. `docs/`: method, evidence and
limits. `analysis/`: selected verification records. `assets/release/`: main
comparison and retained failure. `third_party/` and `results/` are local only.

The earlier [context proposal](docs/EXPLORATORY_CONTEXT_PROPOSAL.md) is exploratory
history. [Experimental completeness](docs/EXPERIMENT_AUDIT.md) distinguishes
completed evidence from the still-pending English report and member details.

## Attribution

```bibtex
@InProceedings{Liao_2025_ICCV,
  author={Liao, Tianli and Zhao, Chenyang and Li, Lei and Cao, Heling},
  title={Leveraging Local Patch Alignment to Seam-cutting for Large Parallax Image Stitching},
  booktitle={Proceedings of the IEEE/CVF International Conference on Computer Vision},
  year={2025}, pages={27262--27271}
}
```

Independent student project; upstream and component licenses are retained.
Public validation images: https://web.cecs.pdx.edu/~fliu/project/stitch/dataset.html .
No course-report PDF is generated here.
