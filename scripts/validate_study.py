"""Check paired experiment identity, metric audit and artifact consistency."""
from pathlib import Path
import hashlib
import json
import numpy as np
from PIL import Image

root=Path(__file__).resolve().parents[1]
def read(p): return json.loads(p.read_text(encoding='utf-8'))
manifest=read(root/'source_manifest.json')
repo=root/'third_party/LPAM_seam-cutting-main'
changed=[name for name,digest in manifest['files'].items()
         if hashlib.sha256((repo/name).read_bytes()).hexdigest()!=digest]
assert not changed, changed
checks=[]
for pair in range(1,21):
    base=read(root/'results'/f'baseline_pair{pair}_native'/'run.json')
    folder=root/'results/guard_study_v1'/f'pair{pair}'
    study=read(folder/'run.json')
    assert study['status']=='completed'
    assert study['audit_max_image_error']==0 and study['audit_mask_errors']==0
    assert np.allclose(study['audit']['metrics'],base['metrics']['corrected_frames'],rtol=0,atol=1e-12)
    height,width,_=base['canvas_size']
    for mode in ['audit','quality','boundary','combined']:
        with Image.open(folder/f'{mode}.png') as im:
            im.verify()
        with Image.open(folder/f'{mode}.png') as im:
            assert im.size==(width,height)
        assert np.isfinite(study[mode]['metrics']).all()
        assert study[mode]['accepted']<=study[mode]['proposed']
    a=np.asarray(Image.open(folder/'combined_mask_a.png')).astype(bool)
    b=np.asarray(Image.open(folder/'combined_mask_b.png')).astype(bool)
    assert not (a&b).any()
    checks.append({'pair':pair,'passed':True})
audit=read(root/'analysis/baseline_metric_audit.json')
max_error=0
for row in audit:
    base=read(root/'results'/f"baseline_pair{row['pair']}_native"/'run.json')
    for field,stage in [('initial','initial'),('corrected','corrected_frames')]:
        max_error=max(max_error,abs(row[field]['mean_rgb_l2']-base['metrics'][stage][0]))
assert max_error<1e-12
evidence={'passed':len(checks),'upstream_changed_files':changed,
          'independent_rgb_l2_max_error':max_error,'checks':checks,
          'dependency':read(root/'third_party/vlfeat_dependency.json'),
          'paper_sha256':hashlib.sha256((root/'papers/LPAM_ICCV2025.pdf').read_bytes()).hexdigest(),
          'scope':'Artifact validity and exact instrumented clone identity; not proof of improved visual quality or paper-table reproduction.'}
(root/'analysis/study_validation.json').write_text(json.dumps(evidence,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in evidence.items() if k!='checks'}))
