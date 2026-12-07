from pathlib import Path
import argparse,hashlib,json
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--fresh',action='store_true');args=p.parse_args()
name='geometry_visibility_fresh_v2'if args.fresh else'geometry_visibility_full20_v2'
rows=[json.loads(p.read_text())for p in (root/'results'/name).glob('pair*/run.json')]
expected=5 if args.fresh else 20
assert len(rows)==expected
manifest=json.loads((root/'source_manifest.json').read_text())
for path,h in manifest['files'].items():assert hashlib.sha256((root/'third_party/LPAM_seam-cutting-main'/path).read_bytes()).hexdigest()==h
checks=[]
for r in rows:
    if r['status']!='completed':checks.append({'pair':r['pair'],'source':r['source'],'status':r['status'],'error':r.get('error')});continue
    for meta in r['provenance'].values():assert hashlib.sha256((root/meta['path']).read_bytes()).hexdigest()==meta['sha256']
    assert [g['label']for g in r['groups']]==['legacy','visible','topology','combined']
    if not args.fresh:assert r['groups'][0]['legacy_parity_passed']
    checks.append({'pair':r['pair'],'source':r['source'],'status':'passed'})
if args.fresh:
    frozen=json.loads((root/'configs/visibility_fresh_frozen_v2.json').read_text())
    assert hashlib.sha256((root/'analysis/geometry_visibility_full20_v2_summary.json').read_bytes()).hexdigest()==frozen['development_summary_sha256']
    for path,h in frozen['code_sha256'].items():assert hashlib.sha256((root/path).read_bytes()).hexdigest()==h,path
    inputs=json.loads((root/'analysis/visibility_fresh_input_manifest_frozen.json').read_text())
    assert hashlib.sha256((root/'analysis/visibility_fresh_input_manifest_frozen.json').read_bytes()).hexdigest()==frozen['input_manifest_sha256']
    for r in inputs['selected']:
        for path,image in zip(r['inputs'],r['images']):assert hashlib.sha256((root/path).read_bytes()).hexdigest()==image['sha256']
out={'expected':expected,'checks':sorted(checks,key=lambda r:r['pair']),'upstream_unchanged_files':len(manifest['files']),'all_provenance_hashes_passed':True,'scope':'Provenance and legacy parity; numerical mask/utility checks in summary. Not a superiority test.'}
(root/'analysis'/f'{name}_validation.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
