# LPAM Reproduction and Local Alignment Extensions

A computer vision course project reproducing **Leveraging Local Patch
Alignment to Seam-cutting for Large Parallax Image Stitching** (ICCV 2025),
and investigating local improvements without replacing its SIFT Flow model.

**Status:** the 20-pair baseline runs successfully; published table values
are not yet exactly reproduced. Proposed extensions are exploratory regional
prototypes, not a demonstrated full-panorama improvement.

[Paper](https://openaccess.thecvf.com/content/ICCV2025/papers/Liao_Leveraging_Local_Patch_Alignment_to_Seam-cutting_for_Large_Parallax_Image_ICCV_2025_paper.pdf)
· [Official implementation](https://github.com/tlliao/LPAM_seam-cutting)
· [Our proposal](docs/INNOVATION.md)
· [Experiment audit](docs/EXPERIMENT_AUDIT.md)
· [Registration audit](docs/REGISTRATION_ENVIRONMENT.md)

## Research question

Can a larger correspondence-estimation context and source-ownership-aware
boundary constraints improve LPAM's local correction while avoiding new
discontinuities? The original detector, SIFT Flow and local graph cut remain
the basis. The quality/evaluation window remains 21×21.

The original method already has variable correction boxes and window-size
ablations. We do not claim those operations as a new contribution.

## Requirements: software

Tested on Windows x64, MATLAB **R2024b Update 10**, with Image Processing
Toolbox and Computer Vision Toolbox 24.2. The upstream Windows MEX binaries
for dense SIFT, SIFT Flow and graph cut pass execution checks. Rebuilding them
from source has not yet been verified. A selected MSVC compiler alone does
not establish binary provenance.

Historical feature extraction requires **VLFeat 0.9.21**. No CUDA GPU or rented
GPU server is required for this classical-vision implementation.
Optional analysis scripts require Python 3.10+:

```powershell
python -m pip install -r requirements-analysis.txt
```

## Pretrained models

**Not applicable.** LPAM has no neural-network training or learned checkpoint.
Algorithm parameters are documented in [reference_parameters.json](configs/reference_parameters.json).
Third-party MEX binaries are executable dependencies, not trained weights.

## Preparation for testing

Run commands from the root of this project repository. Download pinned
upstream code and its 20 image pairs, then the historical VLFeat dependency:

```powershell
powershell -File scripts/Fetch-Upstream.ps1
powershell -File scripts/Fetch-VLFeat.ps1
```

Upstream commit: `c82c91a7817035a49c74783590cb534676480092`.
File hashes are recorded in [source_manifest.json](source_manifest.json).
The 20 scenes visually correspond to paper Figure 4; an author-provided
input manifest and preprocessing specification are still needed for exact
dataset confirmation. These are not all 79 paper image pairs.

The fetch scripts preserve existing source directories and verify the VLFeat
archive used here. Retain all [third-party notices](docs/THIRD_PARTY_NOTICES.md).
MATLAB and toolbox licenses are not included.

## Run and reproduce

In MATLAB, with this repository as the working folder:

```matlab
addpath('matlab');
check_environment;
run_baseline('10',0,'example_pair10'); % current upstream MATLAB-SIFT frontend
run_paper_frontend_batch;            % historical VLFeat frontend, all 20 pairs
audit_metric_protocol('paper_vlfeat');
fingerprint_environment;
```

For the original 20-pair MATLAB-SIFT batch, run `run_reference_batch`.
`max_width=0` preserves native resolution. Existing named experiments are
retained or rejected rather than overwritten; use a fresh run name.

MATLAB can also be invoked with `matlab -batch "addpath('matlab'); check_environment"`
if it is on PATH. The PowerShell launcher accepts an explicit installation:

```powershell
powershell -File scripts/Invoke-LPAM.ps1 -Mode Check -MatlabPath "D:/MATLAB/R2024b/bin/matlab.exe"
python scripts/report_protocol_study.py
python scripts/validate_outputs.py --prefix paper_vlfeat
```

The report generator also reads the earlier gate study when available; it
does not fabricate missing experimental groups. Full results and aligned
intermediate images are saved under `results/`, which is excluded from Git.

## Results and reproduction limits

Target: **Table 2, Homo / Our dataset, 20 pairs**. Pair-level arithmetic means:

| Method / stage | RGB L2 ↓ | PSNR ↑ | SSIM ↑ | ZNCC distance ↓ |
|---|---:|---:|---:|---:|
| Paper: initial | 0.104 | 25.71 | 0.706 | 0.134 |
| Historical VLFeat: initial | 0.10718 | 25.96604 | 0.68792 | 0.14242 |
| Paper: +LPAM | 0.094 | 26.22 | 0.742 | 0.114 |
| Historical VLFeat: +LPAM | 0.09785 | 26.40258 | 0.72046 | 0.12484 |

The paper labels the first score RMSE; the released scorer actually computes
mean per-pixel RGB Euclidean distance. Standard RMSE is logged separately.
Scores measure local source-image consistency around each method's seam,
not agreement with a ground-truth panorama. Higher PSNR alone is not evidence
of better overall geometry or a faithful paper reproduction.

The author's post-publication change from VLFeat to MATLAB SIFT changes the
alignment. Restoring VLFeat does not close the table gap. All 20 historical H
matrices reproduce exactly. Raising only the RANSAC budget from 2000 to
20000 changes eight pairs and decreases initial SSIM to 0.67407; that
diagnostic variant is not substituted for the strict baseline.

The upstream demo also assembles old warped frames with the corrected masks.
We retain that literal result separately and evaluate the corrected images
returned by Algorithm 1. This integration correction is not our innovation.

## Local extension pilot

The prototype separates estimation context from write-back support, and
tests displacement tapering at source-A-owned boundary pixels.
See [design and limitations](docs/INNOVATION.md) and [pilot results](docs/PILOT_RESULTS.md).

![Exploratory regional comparison](assets/patch_pilot.png)

These three previously inspected scenes and selected regions are development
examples, not an independent test set. Edge identity is a checked property;
it does not guarantee correct geometry. The first acceptance-gate attempt
also failed to improve overall mean quality and is retained as a negative
result. Full-panorama ablations and independent evaluation are still needed.

With the historical baseline cached, the regional experiments are:

```matlab
run_patch_pilot;      % original/context/all-edge taper/both, selected regions
run_ownership_pilot;  % source-ownership boundary variant on the same regions
```

The earlier 20-pair gate study uses MATLAB-SIFT caches (`run_reference_batch`
first), followed by `run_guard_study`. It is not the VLFeat extension study.

## Repository structure

| Path | Purpose |
|---|---|
| `matlab/` | Baseline wrappers, diagnostic experiments and local prototypes |
| `scripts/` | Dependency fetch, analysis and artifact validation |
| `configs/` | Parameters and machine-readable paper protocol |
| `docs/` | Proposal, experimental audit, environment findings and notices |
| `analysis/` | Selected metric summaries and research notes |
| `assets/` | Small experiment previews |
| `third_party/` | Downloaded dependencies; excluded from Git |
| `results/` | Local run artifacts; excluded from Git |

## Remaining work

- Integrate context/ownership correction over every region in a panorama.
- Run context × ownership full-image ablations with fixed VLFeat alignment.
- Check foldovers, boundary label consistency, valid support and geometry.
- Freeze development parameters and test on independent image pairs.
- Obtain the author's reference initial alignment and per-pair scores.
- Complete the English PDF report and actual member contribution statement.

See the [completeness audit](docs/EXPERIMENT_AUDIT.md) for evidence and gaps.

## Citation and attribution

```bibtex
@InProceedings{Liao_2025_ICCV,
  author = {Liao, Tianli and Zhao, Chenyang and Li, Lei and Cao, Heling},
  title = {Leveraging Local Patch Alignment to Seam-cutting for Large Parallax Image Stitching},
  booktitle = {Proceedings of the IEEE/CVF International Conference on Computer Vision},
  year = {2025},
  pages = {27262--27271}
}
```

This is an independent student project. Upstream LPAM, SIFT Flow, graph-cut
and VLFeat components retain their respective licenses and attribution.
