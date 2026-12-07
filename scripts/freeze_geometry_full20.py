"""Freeze the passing development choice before the full-20 check."""
from pathlib import Path
import json,hashlib
root=Path(__file__).resolve().parents[1]
summary=root/'analysis/geometry_selection_pilot_v1_refined_summary.json'
s=json.loads(summary.read_text());weight=s['selected_weight'];assert weight is not None,'No weight passed; full run not authorized by development protocol.'
assert not list((root/'results/geometry_selection_full20_v1').glob('pair*/run.json')),'Full20 outputs already exist'
paths=['matlab/geometry_selection_lpam.m','matlab/geometry_map_diagnostics.m','configs/geometry_selection_v1.json',
       'matlab/realign_context_boundary.m','matlab/panorama_seam_ssim_fast.m']
out={'scope':'Freeze after pilot/refinement, before full20 outputs; all20 are development data',
     'selected_weight':weight,'weights':[0,weight],'ids':list(range(1,21)),
     'selection_summary_sha256':hashlib.sha256(summary.read_bytes()).hexdigest(),
     'code_sha256':{p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths}}
dest=root/'configs/geometry_selection_full20_frozen_v1.json';assert not dest.exists(),'Existing freeze must not be overwritten'
dest.write_text(json.dumps(out,indent=2));print(json.dumps(out))
