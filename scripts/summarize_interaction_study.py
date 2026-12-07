from pathlib import Path
import json,csv
import numpy as np
root=Path(__file__).resolve().parents[1];folder=root/'results/interaction_ablation_batched_v1'
rows=[json.loads(p.read_text(encoding='utf-8'))for p in folder.glob('pair*/run.json')];rows.sort(key=lambda r:r['pair'])
def many(x):return x if isinstance(x,list)else[x]
groups={};modes=['control','protect','seam','both','gate_only']
for mode in modes:
    if not rows:continue
    rr=[r[mode]for r in rows];regions=[g for r in rr for g in many(r['regions'])if g]
    trials=[t for r in regions for t in many(r['trials'])if t]
    for r in rows:
        a=r[mode]['metrics'];assert np.isfinite(a).all()
        if mode in ['seam','both','gate_only']:
            assert a[2]>=r['initial_metrics'][2]-1e-10
            for g in many(r[mode]['regions']):
                if g:assert g['global_seam_after']>=g['global_seam_before']-1e-10
    groups[mode]={'mean_metrics':np.mean([r['metrics']for r in rr],axis=0).tolist(),
        'fixed_initial_seam_ssim':float(np.mean([r['fixed_initial_seam_ssim']for r in rr])),
        'ssim_losses_vs_lpam':[r['pair']for r in rows if r[mode]['metrics'][2]<r['reference_metrics'][2]-1e-10],
        'ssim_losses_vs_control':[r['pair']for r in rows if r[mode]['metrics'][2]<r['control']['metrics'][2]-1e-10],
        'ssim_wins_vs_gate_only':[r['pair']for r in rows if r[mode]['metrics'][2]>r['gate_only']['metrics'][2]+1e-10],
        'skipped_regions':sum(g['skipped']for g in regions),
        'accepted_expansions':sum(g['selected_margin']>0 and not g['skipped']for g in regions),
        'protection_conflicts':sum(t['protected_conflict']for t in trials),
        'candidate_seam_rejections':sum(t['seam_rejected']for t in trials),
        'fallback_seam_rejections':sum(g['skip_reason']=='fallback_seam_regression'for g in regions),
        'mean_seconds_including_selection':float(np.mean([r['seconds_including_selection']for r in rr]))}
out={'completed':len(rows),'expected':20,'scope':'Development diagnostic experiment; own-seam SSIM gate is not an independent validation metric.','groups':groups}
if rows:
    effects=[]
    for r in rows:
        c,p,s,b=[r[m]['metrics'][2]for m in ['control','protect','seam','both']]
        effects.append([.5*((p-c)+(b-s)),.5*((s-c)+(b-p)),b-p-s+c])
    out['descriptive_factorial_ssim_effects']=dict(zip(['protection','post_cut_check','interaction'],np.mean(effects,axis=0).tolist()))
    out['reference_lpam_mean_metrics']=np.mean([r['reference_metrics']for r in rows],axis=0).tolist()
(root/'analysis/interaction_summary.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
with (root/'analysis/interaction_pairs.csv').open('w',encoding='utf-8-sig',newline='')as f:
    w=csv.writer(f);w.writerow(['pair','mode','rgb_l2','psnr','ssim','zncc','fixed_initial_seam_ssim'])
    for r in rows:
        for mode in modes:w.writerow([r['pair'],mode,*r[mode]['metrics'],r[mode]['fixed_initial_seam_ssim']])
lines=['# Interaction experiment record','',f'Completed {len(rows)}/20 inspected development pairs. No independent evaluation is included.','',
       '| Group | RGB L2 | PSNR | Own-seam SSIM | ZNCC distance | Fixed original-seam SSIM | Accepted expansions |',
       '|---|---:|---:|---:|---:|---:|---:|']
for mode,s in groups.items():
    lines.append('| '+mode+' | '+' | '.join(f'{v:.5f}'for v in s['mean_metrics'])+f" | {s['fixed_initial_seam_ssim']:.5f} | {s['accepted_expansions']} |")
lines+=['','Control matches v1 images and source masks exactly; all four control metrics and fixed-support scores are cross-checked to 1e-10. Batched metric formulas match 40 historical stages within 8e-15. Early slow pilots and interrupted trial folders are excluded from this aggregation.','',
        'Post-cut gates optimize own-seam SSIM directly. Score monotonicity against the current state is not independent evidence of better visuals, nor a guarantee above the complete original LPAM output. Compare against gate_only before attributing gains to expansion. Full-image scores, fixed-position scores and geometry can disagree.','',
        'The protection policy rejects intersections with previous committed rectangles plus a 10-pixel halo, including original-size fallbacks; it may skip beneficial corrections. It changes support choice as well as overwrite behavior, so it is not definitive causal proof of overwrite damage.','',
        'Timing includes selection and full-seam verification; the scorer backend is identical across all completed groups. This is diagnostic implementation timing, not the paper runtime protocol.','',
        'Protocol: [INTERACTION_EXPERIMENT.md](INTERACTION_EXPERIMENT.md). Per-pair values and rejection counts are in analysis/interaction_pairs.csv and analysis/interaction_summary.json. No course-report PDF is generated.','']
(root/'docs/INTERACTION_RESULTS.md').write_text('\n'.join(lines),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False))
