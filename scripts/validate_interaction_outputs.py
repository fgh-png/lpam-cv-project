from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1];folder=root/'results/interaction_ablation_batched_v1'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
modes=['control','protect','seam','both','gate_only'];checks=[]
for pair in range(1,21):
    dest=folder/f'pair{pair}';d=read(dest/'run.json');assert d['status']=='completed'
    ref=root/'results/adaptive_support_development_v1'/f'pair{pair}'
    old=read(ref/'run.json')
    assert np.allclose(d['control']['metrics'],old['adaptive']['metrics'],atol=1e-10,rtol=0)
    for mode in modes:
        a=np.asarray(Image.open(dest/f'{mode}_a.png')).astype(bool)
        b=np.asarray(Image.open(dest/f'{mode}_b.png')).astype(bool)
        assert a.shape==b.shape and not(a&b).any()
        with Image.open(dest/f'{mode}.png')as im:assert im.size==(a.shape[1],a.shape[0]);im.verify()
        assert np.isfinite(d[mode]['metrics']).all()
        regions=d[mode]['regions'];regions=regions if isinstance(regions,list)else[regions]
        if mode in ['seam','both','gate_only']:
            for r in regions:assert r['global_seam_after']>=r['global_seam_before']-1e-10
            if regions:assert abs(d[mode]['metrics'][2]-regions[-1]['global_seam_after'])<1e-10
    for name in ['adaptive.png','adaptive_a.png','adaptive_b.png']:
        newname=name.replace('adaptive','control')
        assert np.array_equal(np.asarray(Image.open(ref/name)),np.asarray(Image.open(dest/newname)))
    # The two initial slow pilots should yield the same decisions and pixels.
    slow=root/'results/interaction_ablation_v1'/f'pair{pair}'
    if (slow/'run.json').is_file():
        previous=read(slow/'run.json')
        for mode in modes:
            assert np.allclose(d[mode]['metrics'],previous[mode]['metrics'],atol=1e-10,rtol=0)
            assert np.array_equal(np.asarray(Image.open(dest/f'{mode}.png')),np.asarray(Image.open(slow/f'{mode}.png')))
    checks.append({'pair':pair,'passed':True})
manifest=read(root/'source_manifest.json');repo=root/'third_party/LPAM_seam-cutting-main'
changed=[name for name,sha in manifest['files'].items()if hashlib.sha256((repo/name).read_bytes()).hexdigest()!=sha]
assert not changed
evidence={'completed_pairs':len(checks),'groups_per_pair':5,'checks':checks,'upstream_changed_files':changed,
          'scope':'Control parity, original-vs-batched pilot parity, PNG/mask validity, finite metrics and transaction SSIM monotonicity; not proof of visual or geometric superiority.'}
(root/'analysis/interaction_validation.json').write_text(json.dumps(evidence,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in evidence.items()if k!='checks'}))
