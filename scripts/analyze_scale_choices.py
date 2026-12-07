from pathlib import Path
import json,numpy as np
root=Path(__file__).resolve().parents[1]
rows=[json.loads(p.read_text(encoding='utf-8'))for p in (root/'results/aggressive_expansion_v1').glob('pair*/run.json')]
def many(x):return x if isinstance(x,list)else[x]
records=[]
for r in rows:
    for mode in ['best32','best64']:
        for i,g in enumerate(many(r[mode]['regions'])):
            if not g:continue
            original=next(t for t in many(g['trials'])if t['margin']==0)
            records.append({'pair':r['pair'],'group':mode,'region':i+1,'selected_margin':g['selected_margin'],
                'selected_vs_original_candidate_ssim':g['seam_after']-original['seam_ssim'],
                'selected_vs_current_ssim':g['seam_after']-g['seam_before']})
if rows:
    delta=[r['best64']['metrics'][2]-r['best32']['metrics'][2]for r in rows]
    out={'completed_pairs':len(rows),'best64_vs_best32':{'mean_delta':float(np.mean(delta)),
        'wins':[r['pair']for r,d in zip(rows,delta)if d>1e-10],
        'losses':[r['pair']for r,d in zip(rows,delta)if d<-1e-10]},'regions':records,
        'note':'Per-step finite candidate comparison; groups can diverge in later incoming states, so more scales do not imply globally optimal output.'}
else:out={'completed_pairs':0}
(root/'analysis/aggressive_scale_choices.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in out.items()if k!='regions'}))
