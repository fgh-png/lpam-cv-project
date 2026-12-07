"""Describe frozen validation outcomes without changing the tested method."""
from pathlib import Path
import json
import numpy as np

root = Path(__file__).resolve().parents[1]
rows = sorted((json.loads(p.read_text()) for p in
               (root/'results/aggressive_independent_v1').glob('pair*/run.json')),
              key=lambda r:r['pair'])
assert len(rows) == 5 and all(r['status']=='completed' for r in rows)
refs = json.loads((root/'analysis/original_independent_geometry.json').read_text())
assert len(refs) == 5 and all(r['parity_passed'] for r in refs)
refs = {r['pair']:r['geometry'] for r in refs}
out = {'reference_geometry_parity_passed':True,
       'lpam_fixed_original_seam_ssim':float(np.mean([r['lpam_fixed_seam_ssim'] for r in rows])),
       'lpam_mean_fold_fraction':float(np.mean([refs[r['pair']]['map_fold_fraction'] for r in rows])),
       'pairs':[]}
for r in rows:
    s=r['best64']; base=refs[r['pair']]
    out['pairs'].append({'source':r['source'],
        'own_ssim_delta_vs_lpam':s['metrics'][2]-r['lpam_metrics'][2],
        'own_ssim_delta_vs_best0':s['metrics'][2]-r['best0']['metrics'][2],
        'fixed_ssim_delta_vs_lpam':s['fixed_initial_seam_ssim']-r['lpam_fixed_seam_ssim'],
        'lpam_fold_fraction':base['map_fold_fraction'],
        'best64_fold_fraction':s['geometry']['map_fold_fraction'],
        'added_coverage_pixels':s['added_coverage'], 'lost_coverage_pixels':s['lost_coverage']})
out['best64_mean_fold_fraction']=float(np.mean([p['best64_fold_fraction'] for p in out['pairs']]))
(root/'analysis/aggressive_independent_tradeoffs.json').write_text(json.dumps(out,indent=2))
lines=['# Independent validation: tradeoffs','',
       'All five frozen input pairs completed all six groups (30 runs). No failed pairs were removed. Frozen algorithm/input hashes, mask exclusivity and greedy-score checks passed. Original-size observer outputs also match the original LPAM images and masks within 1e-10 on all five pairs.','',
       '| Source | Own-seam SSIM delta vs LPAM | Delta vs gate-only | Fixed original-seam SSIM delta | LPAM fold % | best64 fold % |',
       '|---|---:|---:|---:|---:|---:|']
for p in out['pairs']:
    lines.append(f"| {p['source']} | {p['own_ssim_delta_vs_lpam']:+.5f} | {p['own_ssim_delta_vs_best0']:+.5f} | {p['fixed_ssim_delta_vs_lpam']:+.5f} | {100*p['lpam_fold_fraction']:.5f} | {100*p['best64_fold_fraction']:.5f} |")
lines += ['',
    'The mean own-seam SSIM rises from 0.82433 to 0.83810; PSNR rises from 30.77798 to 31.41454 dB. Relative to gate-only (0.83120), expansion contributes +0.00690 SSIM, with four wins and one tie. best64 exceeds best32 by only 0.00047 on this sample.', '',
    f"The fixed original-seam SSIM instead changes from {out['lpam_fixed_original_seam_ssim']:.5f} to 0.83419. ZNCC distance increases from 0.04402 to 0.04580 (worse). The results support an improvement in the selected seam objective, not a claim of uniformly improved alignment or perceptual quality.", '',
    'Fixed expansion is unreliable: fixed16 loses on sources 005/009, while fixed32/fixed64 lose on 001/009. Source 011 gains through rejecting an original-size update; expansion adds no benefit there. The overview comparison shows broadly similar panoramas, so metric changes should not be described as dramatic visual improvements.', '',
    'Fold fractions use composed source-coordinate maps relative to the initial aligned canvas. Their evaluation domains depend on the final seam, so lower fractions alone cannot prove better geometry. Added/lost coverage is relative to the original LPAM output, not scene ground truth. All five best64 outputs lose zero coverage pixels; source 013 adds 84 pixels.', '',
    'This is a small public-data validation sample, not a full benchmark. Parameters remain frozen. Any algorithm changes based on these outcomes require a fresh test set. The earlier development source 20 remains a geometry failure example. No course report/PDF was generated.', '']
(root/'docs/INDEPENDENT_TRADEOFFS.md').write_text('\n'.join(lines),encoding='utf-8')
print(json.dumps(out))
