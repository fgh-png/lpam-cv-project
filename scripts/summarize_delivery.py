"""Summarize completed clean-source replay and serial repeated timing."""
from pathlib import Path
import argparse,csv,hashlib,json,platform,subprocess,sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

p=argparse.ArgumentParser();p.add_argument('--checkout',type=Path,required=True);p.add_argument('--output',type=Path,default=Path(__file__).resolve().parents[1]);args=p.parse_args()
checkout=args.checkout.resolve();out=args.output.resolve()
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
validation=read(checkout/'results/release_validation/all/validation.json')
timing=read(checkout/'results/release_benchmark/timing.json')
demo=read(checkout/'results/public_entry_demo/run.json')
assert validation['status']=='completed'and len(validation['pairs'])==25 and validation['comparisons']==150
assert timing['status']=='completed'and timing['repeats']>=3 and len(timing['records'])==20*3*timing['repeats']
assert demo['status']=='completed'and demo['method']=='visibility'
assert all(g['pixel_parity_passed']and g['mask_parity_passed']for r in validation['pairs']for g in r['methods'])
assert all(r['output_parity_passed']for r in timing['records'])
methods=['lpam','seam_only','visibility'];names={'lpam':'LPAM','seam_only':'Seam-only','visibility':'Visibility (main)'}
pair_stats=[]
for pid in range(1,21):
    for method in methods:
        rs=[r for r in timing['records']if r['pair']==pid and r['method']==method]
        assert sorted(r['repeat']for r in rs)==list(range(1,timing['repeats']+1))
        a=np.array([r['seconds']for r in rs]);assert np.isfinite(a).all()and(a>0).all()
        pair_stats.append({'pair':pid,'method':method,'repeats':len(a),'median_seconds':float(np.median(a)),
            'q25_seconds':float(np.quantile(a,.25)),'q75_seconds':float(np.quantile(a,.75)),
            'minimum_seconds':float(a.min()),'maximum_seconds':float(a.max())})
stats={}
for method in methods:
    a=[r['median_seconds']for r in pair_stats if r['method']==method]
    stats[method]={'mean_of_pair_medians_seconds':float(np.mean(a)),'median_of_pair_medians_seconds':float(np.median(a))}
try:
    import winreg
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'HARDWARE\DESCRIPTION\System\CentralProcessor\0')as key:cpu=winreg.QueryValueEx(key,'ProcessorNameString')[0].strip()
except OSError:cpu=platform.processor()
environment={'os':platform.platform(),'python':sys.version.split()[0],'cpu':cpu,'logical_processors':__import__('os').cpu_count(),
             'scope':'Same installed MATLAB/toolboxes and OS; new GitHub commit source export, downloaded third-party/data, fresh Python venv. Pip wheel download cache may be reused.'}
evidence={'status':'completed','tested_github_commit':'7fb244aad21bdab8a153104e072fa0fd974fa998',
          'clean_source':'GitHub fixed-commit ZIP after Git transport reset; all171 delivered text files matched local published SHA256 before adding dependencies.',
          'pairs':25,'methods_per_pair':6,'comparisons':150,
          'maximum_metric_error':max(g['max_metric_error']for r in validation['pairs']for g in r['methods']),
          'maximum_H_error':max(r['H_max_error']for r in validation['pairs']),
          'all_decoded_pixel_and_mask_hashes_match':True,'upstream_files_verified':validation['upstream_files_verified'],
          'dependency_paths':{k:Path(v).relative_to(checkout).as_posix()for k,v in validation['dependency_paths'].items()},
          'environment':environment,'timing':{'scope':timing['scope'],'repeats':timing['repeats'],'runs':len(timing['records']),'summary':stats,'pairs':pair_stats},
          'public_entry_smoke':{'status':demo['status'],'method':demo['method'],'metrics':demo['metrics'],'seconds':demo['seconds']},
          'raw_validation_sha256':hashlib.sha256((checkout/'results/release_validation/all/validation.json').read_bytes()).hexdigest(),
          'raw_timing_sha256':hashlib.sha256((checkout/'results/release_benchmark/timing.json').read_bytes()).hexdigest()}
evidence['verification_pairs']=[{'dataset':r['dataset'],'id':r['id'],'source':r['source'],'H_max_error':r['H_max_error'],
    'methods':[{k:g[k]for k in ['method','metrics','max_metric_error','pixel_parity_passed','mask_parity_passed']}for g in r['methods']]}for r in validation['pairs']]
core=['matlab/project_setup.m','matlab/prepare_project_pair.m','matlab/apply_project_method.m','matlab/run_project.m','matlab/pixel_sha256.m',
      'matlab/run_release_validation.m','matlab/benchmark_release.m','matlab/geometry_visibility_lpam.m','matlab/geometry_map_diagnostics.m',
      'matlab/aggressive_expansion_lpam.m','matlab/realign_context_boundary.m','matlab/panorama_seam_ssim_fast.m','matlab/register_texture_vlfeat.m',
      'configs/main_method_v1.json','configs/release_reference_v1.json','configs/geometry_selection_v1.json','configs/geometry_visibility_v2.json','configs/aggressive_expansion_v1.json']
evidence['tested_core_sha256']={f:hashlib.sha256((checkout/f).read_bytes()).hexdigest()for f in core}
assert all(hashlib.sha256((out/f).read_bytes()).hexdigest()==h for f,h in evidence['tested_core_sha256'].items()),'Published core differs from tested core'
(out/'analysis/release_delivery_evidence_v1.json').write_text(json.dumps(evidence,indent=2),encoding='utf-8',newline='\n')
for filename,rows in [('release_timing_runs_v1.csv',timing['records']),('release_timing_pairs_v1.csv',pair_stats)]:
    with(out/'analysis'/filename).open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
plt.rcParams.update({'svg.fonttype':'none','font.size':10})
fig,(ax,bx)=plt.subplots(1,2,figsize=(11,3.8),gridspec_kw={'width_ratios':[2.1,1]},layout='constrained')
colors=['#53657c','#d99833','#168b84']
for method,color in zip(methods,colors):
    rs=[r for r in pair_stats if r['method']==method];x=np.array([r['pair']for r in rs]);y=np.array([r['median_seconds']for r in rs]);lo=np.array([r['q25_seconds']for r in rs]);hi=np.array([r['q75_seconds']for r in rs])
    ax.errorbar(x,y,yerr=np.array([y-lo,hi-y]),fmt='o-',ms=3,lw=1,capsize=2,label=names[method],color=color)
ax.set(yscale='log',xlabel='Development pair',ylabel='Local correction seconds (log)',title=f"Median and IQR, {timing['repeats']} serial repeats")
ax.set_xticks([1,4,8,12,16,20]);ax.grid(axis='y',alpha=.2);ax.legend(frameon=False,fontsize=9)
values=[stats[m]['mean_of_pair_medians_seconds']for m in methods]
bars=bx.bar(['LPAM','Seam-only','Main'],values,color=colors);bx.set(ylabel='Seconds',title='Mean of 20 pair medians');bx.bar_label(bars,fmt='%.2f',padding=3);bx.set_ylim(0,max(values)*1.2)
fig.savefig(out/'assets/release/timing.svg');fig.savefig(out/'assets/release/timing.png',dpi=150);plt.close(fig)
lines=['# Delivery verification','',
       '**Completed:** fixed main method, clean-source replay, repeated serial timing and public entry smoke. Main method is visibility; parameters and prior experiment outcomes were not changed.','',
       '## Clean-source replay','',
       'A fixed GitHub source commit was obtained in an empty directory. Git clone initially succeeded, but subsequent Git transport repeatedly reset, so the corrected source was exported from the fixed-commit GitHub ZIP. All171 delivered text files matched their published source hashes before data/dependency installation. No old alignment or panorama cache was copied. A fresh MATLAB process ran restoredefaultpath; all custom function/MEX paths resolved inside that directory.','',
       f"- Tested commit: `{evidence['tested_github_commit']}`.",
       f"- Inputs25, methods6, comparisons150; decoded pixels and both masks match every reference.",
       f"- Maximum metric error: `{evidence['maximum_metric_error']:.3g}` (tolerance1e-8); maximum H error: `{evidence['maximum_H_error']:.3g}`.",
       f"- Upstream hashes checked: {evidence['upstream_files_verified']}.",
       '- Registration was recomputed from original images. H values in the reference file were used only for comparison.',
       '- The public run_project entry generated a fresh023 panorama matching its reference.', '',
       'This shares the installed MATLAB R2024b/toolboxes, Windows OS and Python interpreter. Python analysis uses a new venv with pinned versions; pip may reuse downloaded wheels. This is not a separately provisioned machine or OS.','',
       'Clean installation exposed and fixed the optional VLFeat documentation symlink extraction failure on Windows and fragile direct data downloads. Algorithms stayed unchanged.','',
       '## Repeated timing','',
       f"CPU: {cpu}; logical processors: {environment['logical_processors']}. Default MATLAB threading, Windows balanced power plan, normal desktop scheduling. All20 native development pairs, {timing['repeats']} repetitions, {len(timing['records'])} timed calls, one complete warmup per method on pair4 and cyclic method order. Every timed output retains exact image/mask hashes.",'',
       '| Method | Mean of per-pair median seconds | Median of per-pair median seconds |',
       '|---|---:|---:|']
for method in methods:lines.append(f"| {names[method]} | {stats[method]['mean_of_pair_medians_seconds']:.3f} | {stats[method]['median_of_pair_medians_seconds']:.3f} |")
lines += ['',
       'The measured section is local correction: detection, SIFT Flow, graph cut, candidate scoring and required geometry. Registration, initial seam, final evaluation and IO are excluded. Public run metadata records those phases separately for the single entry smoke; those are not repeated end-to-end timings. Three repeats give coarse dispersion, not confidence intervals. Runtime is not the paper Table4 protocol and does not establish a speed claim against the paper.','',
       '![Repeated correction timing](../assets/release/timing.svg)','',
       '## Evidence and remaining limitations','',
       '`analysis/release_delivery_evidence_v1.json` contains the condensed verification. Raw repeat samples and per-pair median/IQR are in release_timing_runs_v1.csv and release_timing_pairs_v1.csv. Large raw outputs stay under the clean directory results/ and are not redistributed.','',
       'The published baseline table gap, strict internal condition failures, source015 car duplication, and mask-aware support limitations remain disclosed. The course report/PDF and actual member details are still pending by user instruction.','']
(out/'docs/DELIVERY_VERIFICATION.md').write_text('\n'.join(lines),encoding='utf-8',newline='\n')
print(json.dumps({'clean_comparisons':150,'timed_calls':len(timing['records']),'timing_summary':stats,'maximum_metric_error':evidence['maximum_metric_error']}))
