from pathlib import Path
import json,numpy as np,csv
root=Path(__file__).resolve().parents[1];folder=root/'results/aggressive_independent_v1'
rows=[json.loads(p.read_text(encoding='utf-8'))for p in folder.glob('pair*/run.json')];rows.sort(key=lambda r:r['pair'])
good=[r for r in rows if r['status']=='completed'];bad=[{'pair':r['pair'],'source':r['source'],'error':r.get('error')}for r in rows if r['status']!='completed']
out={'expected':5,'completed':len(good),'failed':bad,'not_completed':5-len(rows),
     'scope':'Five frozen public Parallax input pairs excluded from our development set; small validation sample, not a new dataset or full benchmark. No retuning.','groups':{}}
if good:
    out['lpam_reference_mean_metrics']=np.mean([r['lpam_metrics']for r in good],axis=0).tolist()
    for m in ['fixed16','fixed32','fixed64','best0','best32','best64']:
        out['groups'][m]={'mean_metrics':np.mean([r[m]['metrics']for r in good],axis=0).tolist(),
            'fixed_original_seam_ssim':float(np.mean([r[m]['fixed_initial_seam_ssim']for r in good])),
            'ssim_delta_vs_lpam':float(np.mean([r[m]['metrics'][2]-r['lpam_metrics'][2]for r in good])),
            'wins_vs_best0':[r['source']for r in good if r[m]['metrics'][2]>r['best0']['metrics'][2]+1e-10],
            'losses_vs_best0':[r['source']for r in good if r[m]['metrics'][2]<r['best0']['metrics'][2]-1e-10],
            'losses_vs_lpam':[r['source']for r in good if r[m]['metrics'][2]<r['lpam_metrics'][2]-1e-10],
            'geometry_fold_fraction_by_source':{r['source']:r[m]['geometry']['map_fold_fraction']for r in good},
            'mean_seconds_with_observer':float(np.mean([r[m]['seconds_with_geometry_observer']for r in good]))}
(root/'analysis/aggressive_independent_summary.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
with(root/'analysis/aggressive_independent_pairs.csv').open('w',encoding='utf-8-sig',newline='')as f:
    w=csv.writer(f);w.writerow(['id','source','group','rgb_l2','psnr','ssim','zncc','fixed_original_seam_ssim','composed_map_fold_fraction','evaluated_A_pixels'])
    for r in good:
        for m in out['groups']:w.writerow([r['pair'],r['source'],m,*r[m]['metrics'],r[m]['fixed_initial_seam_ssim'],r[m]['geometry']['map_fold_fraction'],r[m]['geometry']['evaluated_pixels']])
lines=['# Frozen independent validation record','',f"Completed {len(good)}/5; failed {len(bad)}; uncompleted {5-len(rows)}. All failures are retained. Means use only the same fully completed pairs for all groups.",'',
       '| Group | RGB L2 | PSNR | SSIM | ZNCC distance | Fixed original-seam SSIM |',
       '|---|---:|---:|---:|---:|---:|']
for m,s in out['groups'].items():lines.append('| '+m+' | '+' | '.join(f'{x:.5f}'for x in s['mean_metrics'])+f" | {s['fixed_original_seam_ssim']:.5f} |")
lines+=['','Configuration and algorithm hashes were frozen before outputs. The input list was selected by a fixed acquisition order, duplicate checks and input-only scene review. Known paper illustrations 003/007 were excluded before this test.','',
        'The target-image source coordinate map is composed through all committed local warps, and fold fraction is measured at valid source-A interior pixels relative to the initial aligned canvas. This is a geometric diagnostic, not a true scene-correspondence or perceptual ground truth. Pixel domains can differ as the seam changes. Observer parity on nine development outputs passed.','',
        'Own-seam SSIM is the selection objective, so its increase is not independent visual evidence. No parameters are changed from these results. The sample is small. No course report/PDF is generated.','']
(root/'docs/AGGRESSIVE_INDEPENDENT_RESULTS.md').write_text('\n'.join(lines),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False))
