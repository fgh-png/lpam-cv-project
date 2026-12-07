"""Summarize all completed full-panorama adaptive-support runs, including losses."""
from pathlib import Path
import json,csv
import numpy as np
from PIL import Image,ImageOps,ImageDraw,ImageFont
import argparse
parser=argparse.ArgumentParser();parser.add_argument('--independent',action='store_true');args=parser.parse_args()
root=Path(__file__).resolve().parents[1]
tag='independent'if args.independent else'development'
folder=root/f'results/adaptive_support_{tag}_v1'
rows=[json.loads(p.read_text(encoding='utf-8'))for p in folder.glob('pair*/run.json')]
rows.sort(key=lambda r:r['pair'])
modes=['original','fixed','adaptive','adaptive_no_geometry']
expected=5 if args.independent else 20
scope='Independent Parallax inputs, frozen v1; no retuning.'if args.independent else'Development, inspected author 20 pairs.'
out={'completed':len(rows),'expected':expected,'scope':scope+' Partial means are not complete-dataset results.','groups':{}}
for mode in modes:
    if not rows:continue
    out['groups'][mode]={'mean_metrics':np.mean([r[mode]['metrics']for r in rows],axis=0).tolist(),
        'fixed_initial_seam_ssim':float(np.mean([r[mode]['fixed_original_seam_ssim']for r in rows])),
        'expanded_regions':sum(r[mode]['expanded_regions']for r in rows),
        'regions':sum(r[mode]['region_count']for r in rows),
        'own_seam_ssim_losses_vs_original':[r['pair']for r in rows if r[mode]['metrics'][2]<r['original']['metrics'][2]-1e-10],
        'mean_seconds_including_diagnostics':float(np.mean([r[mode]['seconds_including_selection_diagnostics']for r in rows]))}
for r in rows:
    assert r['parity_max_error']<1e-10
    for mode in modes:
        assert np.isfinite(r[mode]['metrics']).all()
        a=np.asarray(Image.open(folder/f"pair{r['pair']}"/f'{mode}_a.png')).astype(bool)
        b=np.asarray(Image.open(folder/f"pair{r['pair']}"/f'{mode}_b.png')).astype(bool)
        assert not(a&b).any()
stem='adaptive_support_independent'if args.independent else'adaptive_support'
(root/f'analysis/{stem}_summary.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
lines=[f'# Full-panorama adaptive support {tag}','',f"Completed {len(rows)}/{expected} pairs. {scope}",'',
       '| Group | RGB L2 | PSNR | SSIM | ZNCC distance | Expanded / regions | SSIM losses vs original |',
       '|---|---:|---:|---:|---:|---:|---|']
for mode,s in out['groups'].items():
    lines.append('| '+mode+' | '+' | '.join(f'{v:.5f}'for v in s['mean_metrics'])+f" | {s['expanded_regions']}/{s['regions']} | {s['own_seam_ssim_losses_vs_original']} |")
lines+=['','Original image/mask parity checks passed for completed cases. Selection is based on fixed core support, while reported paper-style metrics use each output seam. These are different measurements.','',
        'Time includes wrapper diagnostics; clean algorithm-stage timing remains outstanding. Local Jacobians are not a composed global deformation map. Independent evaluation is not completed.','']
doc='INDEPENDENT_RESULTS.md'if args.independent else'ADAPTIVE_SUPPORT_RESULTS.md'
(root/'docs'/doc).write_text('\n'.join(lines),encoding='utf-8')
with (root/f'analysis/{stem}_pairs.csv').open('w',encoding='utf-8-sig',newline='')as f:
    w=csv.writer(f);w.writerow(['pair','group','rgb_l2','psnr','ssim','zncc','fixed_initial_seam_ssim','expanded_regions'])
    for r in rows:
        for mode in modes:w.writerow([r['pair'],mode,*r[mode]['metrics'],r[mode]['fixed_original_seam_ssim'],r[mode]['expanded_regions']])
print(json.dumps(out,ensure_ascii=False))
