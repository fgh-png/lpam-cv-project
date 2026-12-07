from pathlib import Path
import json,hashlib,numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
f=read(root/'configs/aggressive_independent_frozen_v1.json')
for name,h in f['code_sha256'].items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h
manifest=read(root/'analysis/independent_input_manifest_frozen.json');checks=[]
for item in manifest['selected']:
    for name,meta in zip(item['inputs'],item['images']):assert hashlib.sha256((root/name).read_bytes()).hexdigest()==meta['sha256']
    folder=root/'results/aggressive_independent_v1'/f"pair{item['id']}";r=read(folder/'run.json');assert r['config']==f['algorithm_config']
    if r['status']!='completed':checks.append({'source':r['source'],'status':r['status'],'error':r.get('error')});continue
    for mode in r['config']['groups']:
        s=r[mode];assert np.isfinite(s['metrics']).all()
        a=np.asarray(Image.open(folder/f'{mode}_a.png')).astype(bool);b=np.asarray(Image.open(folder/f'{mode}_b.png')).astype(bool);assert not(a&b).any()
        regions=s['regions'];regions=regions if isinstance(regions,list)else[regions]
        if mode.startswith('best'):
            for g in regions:
                assert g['seam_after']>=g['seam_before']-1e-10
                ts=g['trials'];ts=ts if isinstance(ts,list)else[ts]
                assert all(g['seam_after']>=t['seam_ssim']-1e-10 for t in ts if t['valid'])
            if regions:assert abs(s['metrics'][2]-regions[-1]['seam_after'])<1e-10
    checks.append({'source':r['source'],'status':'passed'})
result={'frozen_hashes_passed':True,'checks':checks,'scope':'Frozen bytes/inputs, paired masks and greedy scoring invariants; no superiority claim.'}
(root/'analysis/aggressive_independent_validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
