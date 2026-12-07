# Score support and PSNR numerical audit

All six outputs on all five fresh pairs were audited (30 score reconstructions). Rerun official metrics match the frozen recorded outputs within1e-10. A diagnostic subset uses seam centers inside the current overlap and at least90% overlap in the clipped21x21 window. This threshold was fixed before computing these diagnostic outputs; no tested algorithm was changed.

| Mode | Official SSIM | High-overlap SSIM | Outside-overlap centers | Empty-overlap windows |
|---|---:|---:|---:|---:|
| lpam | 0.75559 | 0.75043 | 40 | 0 |
| seam_only | 0.78162 | 0.78157 | 23 | 0 |
| legacy | 0.77257 | 0.77084 | 0 | 0 |
| visible | 0.77973 | 0.77957 | 23 | 0 |
| topology | 0.76299 | 0.75853 | 0 | 0 |
| combined | 0.77973 | 0.77957 | 23 | 0 |

The primary visibility-versus-legacy SSIM comparison remains four wins and one tie after the overlap filter. Mean diagnostic SSIM is0.77957 versus0.77084. Pure seam-only is0.78157. These subsets still use different final seam locations and are not perceptual or geometric ground truth; fixed initial-seam results are provided separately in the main study.

## Source015 PSNR sensitivity

The official code replaces infinite PSNR by100 but leaves very large finite PSNR unchanged. Numerically almost equal patches can therefore score above exactly equal patches. Source015 has near-zero finite errors giving over300dB; mean PSNR is highly sensitive to these samples. This is not a full-image ground-truth PSNR. The method selects by SSIM, so the PSNR sensitivity did not drive candidate choices.

| Mode | Finite samples >100dB | Maximum finite dB | Official mean dB | Diagnostic mean with uniform100dB cap |
|---|---:|---:|---:|---:|
| lpam | 7 | 338.55 | 38.50551 | 36.83811 |
| legacy | 0 | 64.02 | 37.98775 | 37.98775 |
| visible | 7 | 323.89 | 41.21719 | 39.52950 |
| seam_only | 57 | 325.45 | 55.57337 | 42.93485 |

The uniform cap is a sensitivity check, not a replacement official result. No empty-overlap windows were found in these30 outputs. Some sample centers on sources019/021 are outside the overlap, and partially covered windows are common; this is why the high-overlap comparison was added. The large source015 PSNR difference must not be described as a comparable improvement in visual quality.

Evidence: `analysis/fresh_score_support_audit_v2.json`, `analysis/fresh015_psnr_numerics.json`. Official scores and frozen parameters remain unchanged.
