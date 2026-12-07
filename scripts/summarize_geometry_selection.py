"""Paired fixed-domain summaries; pilot selection criteria declared before outputs."""
from pathlib import Path
import argparse,json
import numpy as np
from scipy.io import loadmat
from scipy.ndimage import binary_erosion,generate_binary_structure

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--name',default='geometry_selection_pilot_v1');parser.add_argument('--refinement');args=parser.parse_args()
folder=root/'results'/args.name
rows=sorted([json.loads(p.read_text()) for p in folder.glob('pair*/run.json')],key=lambda r:r['pair'])
assert rows and all(r['status']=='completed' for r in rows)
if args.refinement:
    for row in rows:
        extra=json.loads((root/'results'/args.refinement/f"pair{row['pair']}"/'run.json').read_text())
        assert extra['status']=='completed' and extra['provenance']==row['provenance']
        additional=extra['groups'] if isinstance(extra['groups'],list) else [extra['groups']]
        row['groups']=sorted(row['groups']+additional,key=lambda g:g['lambda'])
weights=[g['lambda'] for g in rows[0]['groups']]
assert all([g['lambda'] for g in r['groups']]==weights for r in rows)
summary={'name':args.name,'completed_pairs':[r['pair'] for r in rows],
         'scope':'Previously inspected development inputs only; no held-out claims.',
         'lpam_mean_metrics':np.mean([r['lpam_metrics'] for r in rows],axis=0).tolist(),
         'gate_mean_metrics':np.mean([r['gate_metrics'] for r in rows],axis=0).tolist(),
         'groups':{},'pairs':[]}

def regionlist(g):
    r=g['regions'];return r if isinstance(r,list) else ([r] if r else [])

for row in rows:
    directory=folder/f"pair{row['pair']}"
    maps=[loadmat(directory/f"{g['label']}.mat" if (directory/f"{g['label']}.mat").exists() else root/'results'/args.refinement/f"pair{row['pair']}"/f"{g['label']}.mat") for g in row['groups']]
    support=np.logical_or.reduce([m['support'].astype(bool) for m in maps])
    common=np.logical_and.reduce([m['a'].astype(bool) for m in maps])
    common=binary_erosion(common,structure=generate_binary_structure(2,1))
    domain=common&maps[0]['sourcevalid'].astype(bool)&support
    initial=maps[0]['sourcevalid'].astype(bool)&support
    p={'pair':row['pair'],'common_pixels':int(domain.sum()),'initial_domain_pixels':int(initial.sum()),'lpam_metrics':row['lpam_metrics'],'gate_metrics':row['gate_metrics'],'groups':[]}
    for group,m in zip(row['groups'],maps):
        assert not np.any(m['a'].astype(bool)&m['b'].astype(bool))
        assert np.isfinite(group['metrics']).all()
        for r in regionlist(group):
            assert r['seam_after']>=r['seam_before']-1e-10
            assert r['utility']>=-1e-10
            trials=r['trials'];trials=trials if isinstance(trials,list) else [trials]
            for t in trials:
                if t['valid']:
                    assert abs(t['utility']-(t['seam_ssim']-r['seam_before']-group['lambda']*t['added_geometry_cost']))<1e-9
                    if t['seam_ssim']>=r['seam_before']-1e-12:assert r['utility']>=t['utility']-1e-10
        s={'lambda':group['lambda'],'metrics':group['metrics'],
           'fixed_initial_seam_ssim':group['fixed_initial_seam_ssim'],
           'expanded_regions':sum(r['selected_margin']>0 for r in regionlist(group)),
           'skipped_regions':sum(r['selected_margin']<0 for r in regionlist(group)),
           'lost_coverage':group['lost_coverage'],'seconds_with_geometry':group['seconds_with_geometry'],
           'ssim_delta_vs_gate':group['metrics'][2]-row['gate_metrics'][2]}
        for key,mask in [('common',domain),('initial',initial)]:
            s[key+'_negative_fraction']=float(np.mean(m['jdet'][mask]<-.001)) if mask.any() else 0.
            s[key+'_scale_fraction']=float(np.mean((m['smax'][mask]>2)|(m['smin'][mask]<.5))) if mask.any() else 0.
        p['groups'].append(s)
    summary['pairs'].append(p)

for index,w in enumerate(weights):
    gs=[p['groups'][index] for p in summary['pairs']]
    summary['groups'][str(w)]={'lambda':w,'mean_metrics':np.mean([g['metrics'] for g in gs],axis=0).tolist(),
        'mean_fixed_initial_seam_ssim':float(np.mean([g['fixed_initial_seam_ssim'] for g in gs])),
        'mean_common_scale_fraction':float(np.mean([g['common_scale_fraction'] for g in gs])),
        'mean_common_negative_fraction':float(np.mean([g['common_negative_fraction'] for g in gs])),
        'expanded_regions':sum(g['expanded_regions'] for g in gs),'skipped_regions':sum(g['skipped_regions'] for g in gs),
        'lost_coverage_pixels':sum(g['lost_coverage'] for g in gs),
        'mean_seconds_with_geometry':float(np.mean([g['seconds_with_geometry'] for g in gs])),
        'sum_ssim_gain_vs_gate':sum(g['ssim_delta_vs_gate'] for g in gs),
        'ssim_losses_vs_zero':[p['pair'] for p in summary['pairs'] if p['groups'][index]['metrics'][2]<p['groups'][0]['metrics'][2]-1e-10],
        'ssim_wins_vs_zero':[p['pair'] for p in summary['pairs'] if p['groups'][index]['metrics'][2]>p['groups'][0]['metrics'][2]+1e-10],
        'ssim_losses_vs_gate':[p['pair'] for p in summary['pairs'] if p['groups'][index]['metrics'][2]<p['gate_metrics'][2]-1e-10],
        'ssim_losses_vs_lpam':[p['pair'] for p in summary['pairs'] if p['groups'][index]['metrics'][2]<p['lpam_metrics'][2]-1e-10]}

if args.name=='geometry_selection_pilot_v1':
    assert summary['completed_pairs']==[4,6,20]
    cfg=rows[0]['config'];p20=next(p for p in summary['pairs'] if p['pair']==20)
    base=p20['groups'][0]['common_scale_fraction'];gain=summary['groups'][str(weights[0])]['sum_ssim_gain_vs_gate'];eligible=[]
    assert gain>0 and base>0
    for index,w in enumerate(weights):
        s=summary['groups'][str(w)]
        reduction=1-p20['groups'][index]['common_scale_fraction']/base
        retained=s['sum_ssim_gain_vs_gate']/gain
        s['pair20_scale_reduction']=reduction;s['retained_pilot_gain']=retained
        s['pilot_passed']=bool(w>0 and reduction>=cfg['pilot_acceptance']['pair20_scale_reduction'] and retained>=cfg['pilot_acceptance']['retained_pilot_ssim_gain'] and s['expanded_regions']>=1)
        if s['pilot_passed']:eligible.append(w)
    summary['selected_weight']=min(eligible) if eligible else None

if args.refinement:summary['refinement']=args.refinement
output_name=args.name+('_refined' if args.refinement else '')
(root/'analysis'/f'{output_name}_summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps({k:v for k,v in summary.items() if k!='pairs'},indent=2))
