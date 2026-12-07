# Experimental completeness audit

Main: visibility-aware geometry penalty (`configs/main_method_v1.json`).
Earlier context/ownership proposals and unsuccessful gates remain exploratory
history. This replaces the early regional-prototype checklist.

| Item | Evidence | Limit or remaining work |
|---|---|---|
| Topic | Panorama stitching, LPAM ICCV2025 basis | Quantitative experiments primarily use image pairs |
| Baseline | All20 historical VLFeat pairs,141 upstream hashes pinned | Published Table2 unmatched; author oracle unavailable |
| Local improvement | Support competition and visibility/exposure-aware map cost | Course contribution; literature-wide novelty unestablished |
| Full-image experiments | All20 pairs, all detected regions processed sequentially | All20 inspected in development |
| Ablations | Seam-only, legacy, visibility, topology, combined | Weighting/exposure subcomponents not separately ablated |
| Fresh inputs | Five frozen pairs, all completed with all comparators | Small public sample, not full benchmark |
| Geometry | Composed-map scale/determinant on paired domains | No scene geometry truth; car ghosting remains |
| Score validity | All30 fresh outputs reconstructed; high-overlap audit | PSNR near-zero sensitivity; official scoring preserved |
| Failures | Pair20 distortion, pair9 tradeoff, fresh015 car, invalid support | Mask-aware support is future work |
| Code entry | run_project(left,right,output_dir,method) | Visibility default; no learned weights |
| Clean replay | 25 pairs/six methods, all150 comparisons passed | Same installed OS/MATLAB; see DELIVERY_VERIFICATION.md |
| Repeated timing | All20, three methods, three repetitions; all180 outputs checked | Correction only; not end-to-end or paper Table4 |
| GitHub | Main-method documentation, ablations, failures and verification included | Large dependencies/data/results are fetched or generated locally |
| English report | Not generated at user request | PDF, real member details and final submission pending |

The teacher imposes no numerical PSNR/SSIM threshold or exact paper-table
requirement. Failed internal development conditions remain disclosed; they
are not the teacher's pass/fail rule.
