# Full-panorama adaptive support development

Completed 20/20 pairs. Development, inspected author 20 pairs.

| Group | RGB L2 | PSNR | SSIM | ZNCC distance | Expanded / regions | SSIM losses vs original |
|---|---:|---:|---:|---:|---:|---|
| original | 0.09785 | 26.40258 | 0.72046 | 0.12484 | 0/54 | [] |
| fixed | 0.09750 | 26.46682 | 0.72510 | 0.11982 | 37/54 | [1, 14] |
| adaptive | 0.09745 | 26.42256 | 0.72075 | 0.12430 | 5/54 | [4, 20] |
| adaptive_no_geometry | 0.09757 | 26.42541 | 0.72160 | 0.12432 | 16/54 | [1, 20] |

Original image/mask parity checks passed for completed cases. Selection is based on fixed core support, while reported paper-style metrics use each output seam. These are different measurements.

Time includes wrapper diagnostics; clean algorithm-stage timing remains outstanding. Local Jacobians are not a composed global deformation map. Independent evaluation is not completed.
