from pathlib import Path
import json,hashlib
root=Path(__file__).resolve().parents[1]
summary=root/'analysis/geometry_visibility_full20_v2_summary.json';s=json.loads(summary.read_text());assert s['completed']==20
manifest=root/'analysis/visibility_fresh_input_manifest_frozen.json';m=json.loads(manifest.read_text());assert m['status']=='input_review_complete'and len(m['selected'])==5
assert not list((root/'results/geometry_visibility_fresh_v2').glob('pair*/run.json'))
paths=['matlab/geometry_visibility_lpam.m','matlab/geometry_selection_lpam.m','matlab/geometry_map_diagnostics.m',
       'matlab/run_geometry_visibility_study.m','matlab/run_visibility_fresh_validation.m','matlab/run_baseline.m',
       'matlab/realign_context_boundary.m','matlab/panorama_seam_ssim_fast.m',
       'configs/geometry_selection_v1.json','configs/geometry_visibility_v2.json','configs/visibility_fresh_protocol_v2.json']
hashes={p:hashlib.sha256((root/p).read_bytes()).hexdigest()for p in paths}
out={'scope':'All four fixed methods evaluated; no method chosen on fresh results',
     'development_selected_mode':s['selected_development_mode'],
     'development_summary_sha256':hashlib.sha256(summary.read_bytes()).hexdigest(),
     'input_manifest_sha256':hashlib.sha256(manifest.read_bytes()).hexdigest(),
     'code_sha256':hashes,'code_files':[{'path':p,'sha256':h}for p,h in hashes.items()]}
dest=root/'configs/visibility_fresh_frozen_v2.json';assert not dest.exists();dest.write_text(json.dumps(out,indent=2))
print('Frozen all four methods, fresh inputs and development selection:',s['selected_development_mode'])
