from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1];folder=root/'results/aggressive_expansion_v1'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def many(x):return x if isinstance(x,list)else[x]
cfg=read(root/'configs/aggressive_expansion_v1.json');checks=[]
for pair in range(1,21):
    dest=folder/f'pair{pair}';r=read(dest/'run.json');assert r['status']=='completed'and r['config']==cfg
    for mode in cfg['groups']:
        s=r[mode];assert np.isfinite(s['metrics']).all()
        a=np.asarray(Image.open(dest/f'{mode}_a.png')).astype(bool)
        b=np.asarray(Image.open(dest/f'{mode}_b.png')).astype(bool)
        assert a.shape==b.shape and not(a&b).any()
        with Image.open(dest/f'{mode}.png')as im:assert im.size==(a.shape[1],a.shape[0]);im.verify()
        regions=many(s['regions'])
        if mode.startswith('best'):
            for g in regions:
                assert g['seam_after']>=g['seam_before']-1e-10
                for t in many(g['trials']):
                    if t['valid']:assert g['seam_after']>=t['seam_ssim']-1e-10
            if regions:assert abs(s['metrics'][2]-regions[-1]['seam_after'])<1e-10
        for g in regions:
            for t in many(g['trials']):
                if t['valid']:assert t['boundary_label_changes']==0
    for mode,oldfolder,oldmode in [('fixed16','adaptive_support_development_v1','fixed'),('best0','interaction_ablation_batched_v1','gate_only')]:
        old=root/'results'/oldfolder/f'pair{pair}';previous=read(old/'run.json')
        assert np.allclose(r[mode]['metrics'],previous[oldmode]['metrics'],rtol=0,atol=1e-10)
        for suffix in ['.png','_a.png','_b.png']:
            assert np.array_equal(np.asarray(Image.open(dest/(mode+suffix))),np.asarray(Image.open(old/(oldmode+suffix))))
    checks.append({'pair':pair,'passed':True})
manifest=read(root/'source_manifest.json');repo=root/'third_party/LPAM_seam-cutting-main'
changed=[p for p,sha in manifest['files'].items()if hashlib.sha256((repo/p).read_bytes()).hexdigest()!=sha];assert not changed
evidence={'pairs':len(checks),'groups':6,'runs':len(checks)*6,'upstream_changed_files':changed,'checks':checks,
          'scope':'Artifact validity, same-configuration checks, reference parity, perimeter labels and greedy finite-candidate score optimality per step; not global or visual optimality.'}
(root/'analysis/aggressive_validation.json').write_text(json.dumps(evidence,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in evidence.items()if k!='checks'}))
