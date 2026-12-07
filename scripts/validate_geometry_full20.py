from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1]
f=json.loads((root/'configs/geometry_selection_full20_frozen_v1.json').read_text())
for p,h in f['code_sha256'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
pilot=root/'analysis/geometry_selection_pilot_v1_refined_summary.json'
assert hashlib.sha256(pilot.read_bytes()).hexdigest()==f['selection_summary_sha256']
checks=[]
manifest=json.loads((root/'source_manifest.json').read_text())
for p,h in manifest['files'].items():assert hashlib.sha256((root/'third_party/LPAM_seam-cutting-main'/p).read_bytes()).hexdigest()==h,p
for pid in f['ids']:
    r=json.loads((root/'results/geometry_selection_full20_v1'/f'pair{pid}'/'run.json').read_text())
    assert r['status']=='completed' and [g['lambda'] for g in r['groups']]==f['weights']
    for meta in r['provenance'].values():assert hashlib.sha256((root/meta['path']).read_bytes()).hexdigest()==meta['sha256']
    assert r['groups'][0]['zero_weight_parity_passed']
    if pid in [4,6,20]:
        e=json.loads((root/'results/geometry_selection_refinement_v1'/f'pair{pid}'/'run.json').read_text())
        assert np.max(np.abs(np.array(r['groups'][1]['metrics'])-e['groups']['metrics']))<1e-10
        for suffix in ['.png','_a.png','_b.png']:
            a=root/'results/geometry_selection_full20_v1'/f'pair{pid}'/('lambda_0p1'+suffix)
            b=root/'results/geometry_selection_refinement_v1'/f'pair{pid}'/('lambda_0p1'+suffix)
            assert np.array_equal(np.asarray(Image.open(a)),np.asarray(Image.open(b)))
    checks.append({'pair':pid,'passed':True})
out={'frozen_hashes_passed':True,'upstream_unchanged_files':len(manifest['files']),'checks':checks,'scope':'Output parity and provenance; greedy utility checks are in summarize_geometry_selection.py. No superiority claim.'}
(root/'analysis/geometry_full20_validation.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
