from pathlib import Path
import json,numpy as np
root=Path(__file__).resolve().parents[1]
rows=json.loads((root/'analysis/fresh_score_support_audit_v2.json').read_text());numeric=json.loads((root/'analysis/fresh015_psnr_numerics.json').read_text())
assert len(rows)==30
labels=['lpam','seam_only','legacy','visible','topology','combined']
summary={'scope':'Post-hoc diagnostics, no method or official metric changes','groups':{},'psnr015_sensitivity':numeric}
lines=['# Score support and PSNR numerical audit','',
       'All six outputs on all five fresh pairs were audited (30 score reconstructions). Rerun official metrics match the frozen recorded outputs within1e-10. A diagnostic subset uses seam centers inside the current overlap and at least90% overlap in the clipped21x21 window. This threshold was fixed before computing these diagnostic outputs; no tested algorithm was changed.','',
       '| Mode | Official SSIM | High-overlap SSIM | Outside-overlap centers | Empty-overlap windows |',
       '|---|---:|---:|---:|---:|']
for label in labels:
    rs=[r for r in rows if r['mode']==label];assert len(rs)==5 and all(r['strict_samples']>0 for r in rs)
    g={'mean_official_ssim':float(np.mean([r['official_metrics'][2]for r in rs])),
       'mean_high_overlap_ssim':float(np.mean([r['strict_metrics'][2]for r in rs])),
       'outside_centers':sum(r['centers_outside_overlap']for r in rs),'empty_overlap_windows':sum(r['zero_overlap_windows']for r in rs)}
    summary['groups'][label]=g;lines.append(f"| {label} | {g['mean_official_ssim']:.5f} | {g['mean_high_overlap_ssim']:.5f} | {g['outside_centers']} | {g['empty_overlap_windows']} |")
lines += ['',
       'The primary visibility-versus-legacy SSIM comparison remains four wins and one tie after the overlap filter. Mean diagnostic SSIM is0.77957 versus0.77084. Pure seam-only is0.78157. These subsets still use different final seam locations and are not perceptual or geometric ground truth; fixed initial-seam results are provided separately in the main study.','',
       '## Source015 PSNR sensitivity','',
       'The official code replaces infinite PSNR by100 but leaves very large finite PSNR unchanged. Numerically almost equal patches can therefore score above exactly equal patches. Source015 has near-zero finite errors giving over300dB; mean PSNR is highly sensitive to these samples. This is not a full-image ground-truth PSNR. The method selects by SSIM, so the PSNR sensitivity did not drive candidate choices.','',
       '| Mode | Finite samples >100dB | Maximum finite dB | Official mean dB | Diagnostic mean with uniform100dB cap |',
       '|---|---:|---:|---:|---:|']
for r in numeric:lines.append(f"| {r['mode']} | {r['finite_above100']} | {r['maximum_finite_psnr']:.2f} | {r['official_mean_psnr']:.5f} | {r['all_samples_capped_at100_mean_psnr']:.5f} |")
lines += ['',
       'The uniform cap is a sensitivity check, not a replacement official result. No empty-overlap windows were found in these30 outputs. Some sample centers on sources019/021 are outside the overlap, and partially covered windows are common; this is why the high-overlap comparison was added. The large source015 PSNR difference must not be described as a comparable improvement in visual quality.','',
       'Evidence: `analysis/fresh_score_support_audit_v2.json`, `analysis/fresh015_psnr_numerics.json`. Official scores and frozen parameters remain unchanged.','']
(root/'analysis/score_support_summary_v2.json').write_text(json.dumps(summary,indent=2));(root/'docs/SCORE_SUPPORT_AUDIT_V2.md').write_text('\n'.join(lines),encoding='utf-8')
print('Wrote30-output support audit and source015 numerical sensitivity record.')
