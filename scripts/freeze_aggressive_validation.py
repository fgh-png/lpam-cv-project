from pathlib import Path
import json,hashlib
root=Path(__file__).resolve().parents[1]
dest=root/'configs/aggressive_independent_frozen_v1.json'
if dest.exists():raise SystemExit('Freeze already exists; retained without replacement.')
assert (root/'analysis/geometry_observer_audit.json').exists(),'Observer parity audit must finish first'
assert not list((root/'results').glob('independent_parallax_pair*/run.json')),'External outputs already exist; cannot assert a prospective freeze'
manifest=json.loads((root/'analysis/independent_input_manifest.json').read_text(encoding='utf-8'))
assert [r['source']for r in manifest['selected']]==['001','005','009','011','013']
for r in manifest['selected']:
    for path,info in zip(r['inputs'],r['images']):
        assert hashlib.sha256((root/path).read_bytes()).hexdigest()==info['sha256']
manifest['status']='input_review_complete'
manifest['review_note']='Input-only contact sheet reviewed; no same scene identified among the 20 development pairs. Previously viewed paper scenes 003/007 excluded before method outputs. No independent scores observed.'
manifest['evaluation_method']='aggressive_expansion_v1.json; original input acquisition plan predates this method choice'
(root/'analysis/independent_input_manifest_frozen.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
files=['configs/aggressive_expansion_v1.json','matlab/aggressive_expansion_lpam.m','matlab/realign_context_boundary.m','matlab/panorama_seam_ssim_fast.m']
record={'frozen_before_independent_outputs':True,'input_sources':['001','005','009','011','013'],
    'algorithm_config':json.loads((root/files[0]).read_text(encoding='utf-8')),
    'code_sha256':{p:hashlib.sha256((root/p).read_bytes()).hexdigest()for p in files},
    'primary_comparisons':['best64 vs original LPAM','best64 vs best0','best64 vs fixed16'],
    'note':'Five previously untested input pairs from the public Parallax benchmark, not a new dataset or a full paper benchmark. No tuning or scene replacement based on results.'}
dest.write_text(json.dumps(record,indent=2),encoding='utf-8')
print('Frozen current algorithm, observer, five input identities and comparisons before independent outputs.')
