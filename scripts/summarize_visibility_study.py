from pathlib import Path
import argparse,json
import numpy as np
from scipy.io import loadmat
from scipy.ndimage import binary_erosion,generate_binary_structure
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--fresh',action='store_true');args=p.parse_args()
name='geometry_visibility_fresh_v2'if args.fresh else'geometry_visibility_full20_v2'
folder=root/'results'/name
rows=sorted([json.loads(p.read_text())for p in folder.glob('pair*/run.json')],key=lambda r:r['pair'])
good=[r for r in rows if r['status']=='completed'];labels=['seam_only','legacy','visible','topology','combined']
out={'name':name,'expected':5 if args.fresh else 20,'completed':len(good),'failures':[r for r in rows if r['status']!='completed'],'groups':{},'pairs':[]}
def regs(g):
    r=g['regions'];return r if isinstance(r,list)else([r]if r else[])
for r in good:
    dest=folder/f"pair{r['pair']}";maps={g['label']:loadmat(dest/f"{g['label']}.mat")for g in r['groups']}
    gs={g['label']:g for g in r['groups']}
    if args.fresh:
        maps['seam_only']=loadmat(dest/'seam_only.mat');gs['seam_only']={'metrics':r['seam_only_metrics'],'fixed_initial_seam_ssim':r['seam_only_fixed_ssim'],'regions':r['seam_only_regions']}
    else:
        old=root/'results/geometry_selection_full20_v1'/f"pair{r['pair']}"
        maps['seam_only']=loadmat(old/'lambda_0.mat');prior=json.loads((old/'run.json').read_text());gs['seam_only']=prior['groups'][0]
    support=np.logical_or.reduce([m['support'].astype(bool)for m in maps.values()])
    common=binary_erosion(np.logical_and.reduce([m['a'].astype(bool)for m in maps.values()]),structure=generate_binary_structure(2,1))&support&maps['legacy']['sourcevalid'].astype(bool)
    initial=maps['legacy']['sourcevalid'].astype(bool)&support
    row={'pair':r['pair'],'source':r['source'],'lpam_metrics':r['lpam_metrics'],'common_pixels':int(common.sum()),'groups':{}}
    for label in labels:
        m=maps[label];g=gs[label];assert not(m['a'].astype(bool)&m['b'].astype(bool)).any()
        s={'metrics':g['metrics'],'fixed_initial_seam_ssim':g['fixed_initial_seam_ssim'],'expanded_regions':sum(x['selected_margin']>0 for x in regs(g))if'regions'in g else None}
        for key,domain in [('common',common),('initial',initial)]:
            s[key+'_negative']=float(np.mean(m['jdet'][domain]<-.001))if domain.any()else 0.
            s[key+'_scale']=float(np.mean((m['smax'][domain]>2)|(m['smin'][domain]<.5)))if domain.any()else 0.
        if label!='seam_only':
            assert g['lost_coverage']==0
            for x in regs(g):
                assert x['seam_after']>=x['seam_before']-1e-10
                ts=x['trials'];ts=ts if isinstance(ts,list)else[ts]
                for t in ts:
                    if t['valid']:
                        assert abs(t['utility']-(t['seam_ssim']-x['seam_before']-.1*t['added_geometry_cost']))<1e-9
                        assert abs(t['visible_added_cost']+t['hidden_added_cost']-t['added_geometry_cost'])<1e-9
                        if t['seam_ssim']>=x['seam_before']-1e-12:assert x['utility']>=t['utility']-1e-10
        row['groups'][label]=s
    out['pairs'].append(row)
if good:
    out['lpam_mean_metrics']=np.mean([r['lpam_metrics']for r in good],axis=0).tolist()
    for label in labels:
        rowsg=[r['groups'][label]for r in out['pairs']]
        out['groups'][label]={'mean_metrics':np.mean([g['metrics']for g in rowsg],axis=0).tolist(),
            'mean_fixed_ssim':float(np.mean([g['fixed_initial_seam_ssim']for g in rowsg])),
            'mean_common_negative':float(np.mean([g['common_negative']for g in rowsg])),
            'mean_common_scale':float(np.mean([g['common_scale']for g in rowsg])),
            'mean_initial_negative':float(np.mean([g['initial_negative']for g in rowsg])),
            'mean_initial_scale':float(np.mean([g['initial_scale']for g in rowsg])),
            'expanded_regions':sum(g['expanded_regions']or 0 for g in rowsg),
            'ssim_losses_vs_lpam':[r['source']for r in out['pairs']if r['groups'][label]['metrics'][2]<r['lpam_metrics'][2]-1e-10],
            'ssim_losses_vs_legacy':[r['source']for r in out['pairs']if r['groups'][label]['metrics'][2]<r['groups']['legacy']['metrics'][2]-1e-10],
            'ssim_wins_vs_legacy':[r['source']for r in out['pairs']if r['groups'][label]['metrics'][2]>r['groups']['legacy']['metrics'][2]+1e-10]}
if not args.fresh and len(good)==20:
    cfg=good[0]['study']['conditions'];p9=next(r for r in out['pairs']if r['pair']==9);p20=next(r for r in out['pairs']if r['pair']==20);legacy=out['groups']['legacy'];eligible=[]
    for label in ['visible','topology','combined']:
        g=out['groups'][label]
        conditions={'mean_quality':g['mean_metrics'][2]>=legacy['mean_metrics'][2]-cfg['max_mean_ssim_loss_vs_legacy'],
            'mean_negative':g['mean_common_negative']<=legacy['mean_common_negative']+1e-12,
            'mean_scale':g['mean_common_scale']<=legacy['mean_common_scale']+1e-12,
            'pair9_quality':p9['groups'][label]['metrics'][2]>=p9['groups']['legacy']['metrics'][2]-cfg['max_pair9_ssim_loss_vs_legacy'],
            'pair9_negative':p9['groups'][label]['common_negative']<=p9['groups']['seam_only']['common_negative']+cfg['pair9_extra_negative_pixels_vs_seamonly']/max(1,p9['common_pixels']),
            'pair20_scale':p20['groups'][label]['common_scale']<=p20['groups']['seam_only']['common_scale']*(1-cfg['pair20_scale_reduction_vs_seamonly']),
            'expansion':g['expanded_regions']>=legacy['expanded_regions']*cfg['min_expansion_fraction_vs_legacy']}
        g['conditions']=conditions;g['qualified']=all(conditions.values())
        if g['qualified']:eligible.append(label)
    out['selected_development_mode']=max(eligible,key=lambda l:out['groups'][l]['mean_metrics'][2])if eligible else None
(root/'analysis'/f'{name}_summary.json').write_text(json.dumps(out,indent=2))
print(json.dumps({k:v for k,v in out.items()if k!='pairs'},indent=2))
