"""Collect all reference runs, preserve failures and verify upstream hashes."""
from pathlib import Path
import hashlib
import json
import statistics

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'results'
manifest = json.loads((ROOT / 'source_manifest.json').read_text(encoding='utf-8'))
repo = ROOT / 'third_party' / 'LPAM_seam-cutting-main'
changed = [name for name, expected in manifest['files'].items()
           if not (repo / name).is_file()
           or hashlib.sha256((repo / name).read_bytes()).hexdigest() != expected]
rows = []
for pair in range(1, 21):
    folder = RESULTS / f'baseline_pair{pair}_native'
    path = folder / 'run.json'
    row = {'pair': pair, 'status': 'not_run'}
    if path.is_file():
        run = json.loads(path.read_text(encoding='utf-8'))
        row['status'] = run['status']
        if run['status'] == 'completed':
            row.update(core_seconds=sum(run['seconds'].values()),
                       initial_local_ssim=run['metrics']['initial'][2],
                       corrected_local_ssim=run['metrics']['corrected_frames'][2],
                       changed_image_pixels=run['changed_image_pixels'])
            log = (folder / 'console.log').read_text(encoding='utf-8', errors='replace')
            row['ransac_trial_limit_warning'] = 'Maximum number of trials reached' in log
        else:
            row['error'] = run.get('error', {})
    rows.append(row)
complete = [r for r in rows if r['status'] == 'completed']
summary = {'upstream_commit': manifest['commit'], 'upstream_changed_files': changed,
           'completed': len(complete), 'failed': sum(r['status'] == 'failed' for r in rows),
           'not_run': sum(r['status'] == 'not_run' for r in rows),
           'median_core_seconds': statistics.median(r['core_seconds'] for r in complete) if complete else None,
           'core_time_scope': 'Alignment, initial graph cut and local correction only; excludes startup, scoring and file IO.',
           'metric_scope': 'Upstream local seam consistency, not full-panorama ground-truth quality or verified paper reproduction.',
           'runs': rows}
RESULTS.mkdir(exist_ok=True)
(RESULTS / 'baseline_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
lines = ['# Initial reproduction status', '',
         f"Completed: {summary['completed']}/20. Failed: {summary['failed']}. Not run: {summary['not_run']}.",
         '', 'Source files unchanged: ' + ('yes' if not changed else 'NO'), '',
         'These are initial executable-baseline results, not a claim of matching published paper metrics.', '',
         '| Pair | Status | Core seconds | Initial local SSIM | Corrected local SSIM | RANSAC limit warning |',
         '|---|---|---:|---:|---:|---|']
for r in rows:
    if r['status'] == 'completed':
        lines.append(f"| {r['pair']} | completed | {r['core_seconds']:.3f} | {r['initial_local_ssim']:.4f} | {r['corrected_local_ssim']:.4f} | {'yes' if r['ransac_trial_limit_warning'] else 'no'} |")
    else:
        lines.append(f"| {r['pair']} | {r['status']} | — | — | — | — |")
lines += ['', 'Timing excludes MATLAB startup, quality scoring and output serialization.',
          'SSIM is the upstream score along each method\'s own seam. Different seam regions, masking and geometric deformation affect comparability.',
          'A local score gain alone does not establish improved visual quality. Preserve failure cases.', '',
          '## Integration findings', '',
          '1. The upstream example\'s final expression ignores locally corrected images. We retain a literal output and a corrected-frame output separately.',
          '2. Upstream `seamBlending.m` labels its first score RMSE, but computes mean RGB L2. Our logs use its actual definition.',
          '3. RANSAC trial-limit warnings are retained without silently changing the paper baseline.',
          '4. Selected compiler detection and bundled MEX execution passed; rebuilding the old MEX sources remains a separate task.',
          '5. Original LPAM already merges artifact windows into variable-sized connected-component bounding boxes. Merely making correction patches variable-sized would not constitute a new contribution. The proposed scale study must distinguish the fixed 21-pixel assessment window, component grouping, and actual correction support.', '',
          'Protocol audit and exploratory guard ablations are tracked separately in [the research report](analysis/研究进展与评价协议.md).',
          'Historical VLFeat runs are separate from this MATLAB-SIFT baseline; consult analysis/protocol_results.json for paper-target gaps.']
(ROOT / 'STATUS.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print(json.dumps({k: v for k, v in summary.items() if k != 'runs'}, indent=2))
if changed:
    raise SystemExit('Upstream source integrity check failed')
