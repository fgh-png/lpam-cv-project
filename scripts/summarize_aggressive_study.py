from pathlib import Path
import json,csv
import numpy as np
root=Path(__file__).resolve().parents[1];folder=root/'results/aggressive_expansion_v1'
rows=[json.loads(p.read_text(encoding='utf-8'))for p in folder.glob('pair*/run.json')];rows.sort(key=lambda r:r['pair'])
def many(x):return x if isinstance(x,list)else[x]
modes=['fixed16','fixed32','fixed64','best0','best32','best64'];groups={}
for mode in modes:
    if not rows:continue
    runs=[r[mode]for r in rows];regions=[g for r in runs for g in many(r['regions'])if g]
    hist={str(m):sum(g['selected_margin']==m for g in regions)for m in [-1,0,8,16,32,64]}
    selected=[next(t for t in many(g['trials'])if t['margin']==g['selected_margin'])for g in regions if g['selected_margin']>=0]
    trials=[t for g in regions for t in many(g['trials'])if t]
    groups[mode]={'mean_metrics':np.mean([r['metrics']for r in runs],axis=0).tolist(),
        'fixed_original_seam_ssim':float(np.mean([r['fixed_initial_seam_ssim']for r in runs])),
        'selected_margin_histogram':hist,
        'invalid_candidates_by_margin':{str(m):sum(t['margin']==m and not t['valid']for t in trials)for m in [0,8,16,32,64]},
        'losses_vs_lpam':[r['pair']for r in rows if r[mode]['metrics'][2]<r['lpam_metrics'][2]-1e-10],
        'wins_vs_best0':[r['pair']for r in rows if r[mode]['metrics'][2]>r['best0']['metrics'][2]+1e-10],
        'losses_vs_best0':[r['pair']for r in rows if r[mode]['metrics'][2]<r['best0']['metrics'][2]-1e-10],
        'mean_selected_local_fold_fraction':float(np.mean([t['fold_fraction']for t in selected]))if selected else None,
        'mean_seconds_with_selection':float(np.mean([r['seconds_including_selection']for r in runs]))}
out={'completed':len(rows),'expected':20,'scope':'Inspected development data; greedy own-seam SSIM selection is not independent visual validation.','groups':groups}
if rows:out['lpam_reference_mean_metrics']=np.mean([r['lpam_metrics']for r in rows],axis=0).tolist()
(root/'analysis/aggressive_summary.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
lines=['# Aggressive expansion experiment record','',f'Completed {len(rows)}/20 development pairs. Partial means are not the complete dataset.','',
       '| Group | RGB L2 | PSNR | SSIM | ZNCC distance | Fixed original-seam SSIM | Losses vs LPAM |',
       '|---|---:|---:|---:|---:|---:|---|']
for mode,s in groups.items():lines.append('| '+mode+' | '+' | '.join(f'{v:.5f}'for v in s['mean_metrics'])+f" | {s['fixed_original_seam_ssim']:.5f} | {s['losses_vs_lpam']} |")
lines+=['','Selection directly maximizes own-seam SSIM. Check fixed-position scores, other metrics, images and geometry before claiming improvement. Whole-support fold rates vary with support size and are not global deformation maps.','',
        'Protocol: [AGGRESSIVE_EXPERIMENT.md](AGGRESSIVE_EXPERIMENT.md). No course report/PDF is generated.','']
(root/'docs/AGGRESSIVE_RESULTS.md').write_text('\n'.join(lines),encoding='utf-8')
with(root/'analysis/aggressive_pairs.csv').open('w',encoding='utf-8-sig',newline='')as f:
    w=csv.writer(f);w.writerow(['pair','mode','rgb_l2','psnr','ssim','zncc','fixed_original_seam_ssim'])
    for r in rows:
        for mode in modes:w.writerow([r['pair'],mode,*r[mode]['metrics'],r[mode]['fixed_initial_seam_ssim']])
print(json.dumps(out,ensure_ascii=False))
