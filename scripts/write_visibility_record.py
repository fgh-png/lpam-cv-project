from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
d=json.loads((root/'analysis/geometry_visibility_full20_v2_summary.json').read_text())
v=json.loads((root/'analysis/geometry_visibility_fresh_v2_summary.json').read_text())
assert d['completed']==20 and v['completed']+len(v['failures'])==5
labels=['seam_only','legacy','visible','topology','combined']
lines=['# Visibility/topology development and fresh-input validation','',
       'This cycle continued through the full development factorial and a frozen fresh-input comparison. No course report/PDF was generated. Development: all20 previously inspected pairs, four groups, 80 runs. Fresh inputs: public Parallax sources015/017/019/021/023, selected in fixed order using input-only duplicate and scene checks, before any method outputs. No replacement based on scores.','',
       '## Mechanism','',
       'The visibility factor keeps a fixed ROI denominator, weights currently-or-candidate-visible A pixels at1 and hidden pixels at0.1, and charges existing map risk when newly exposed. The topology factor increases its coefficient from2 to10. Lambda remains0.1. No changes to SIFT Flow, margin candidates, graph cuts or taper. The visibility module combines weighting and exposure accounting; these two subcomponents have not been separately ablated.','',
       '## All20 development','',
       '| Mode | RGB L2 down | PSNR up | SSIM up | ZNCC distance down | Shared scale % | Shared negative % |',
       '|---|---:|---:|---:|---:|---:|---:|']
for label in labels:
    g=d['groups'][label];lines.append('| '+label+' | '+' | '.join(f'{x:.5f}'for x in g['mean_metrics'])+f" | {100*g['mean_common_scale']:.3f} | {100*g['mean_common_negative']:.3f} |")
lines += ['',f"Predeclared development selection: **{d['selected_development_mode']}**. A null/None result means no mode met every condition; it must not be relabeled successful because it performs well on one case. All ablations are retained.",'']
for label in labels[2:]:lines.append(f"- {label}: conditions={d['groups'][label]['conditions']}")
lines += ['',
       'Geometry domains are shared across seam-only and all four modes within each pair, intersecting final source-A ownership and the union of committed supports. Means are per-pair averages, not whole-panorama damaged-pixel fractions. The initially valid source-A support domain is also retained in JSON, including hidden pixels. Domain definitions differ from earlier two-mode studies, so compare geometry percentages within this table.','',
       '## Frozen fresh-input comparison','',
       f"Completed {v['completed']}/5; failures {len(v['failures'])}. Every failure is retained. Means use the same fully completed pairs for every mode. Primary hypothesis was visibility-only versus legacy, with seam-only as tradeoff reference; secondary modes cannot be selected retrospectively as the final method on these inputs.",'',
       '| Mode | RGB L2 down | PSNR up | SSIM up | ZNCC distance down | Shared scale % | Shared negative % |',
       '|---|---:|---:|---:|---:|---:|---:|']
for label in labels:
    if label not in v['groups']:continue
    g=v['groups'][label];lines.append('| '+label+' | '+' | '.join(f'{x:.5f}'for x in g['mean_metrics'])+f" | {100*g['mean_common_scale']:.3f} | {100*g['mean_common_negative']:.3f} |")
if v['groups']:
    g=v['groups']['visible'];lines += ['',f"Visibility SSIM wins versus legacy: {g['ssim_wins_vs_legacy']}; losses: {g['ssim_losses_vs_legacy']}. Visibility SSIM losses versus original LPAM: {g['ssim_losses_vs_lpam']}.",'']
lines += ['| Source | LPAM SSIM | Seam-only SSIM | Legacy SSIM | Visibility SSIM | Topology SSIM | Combined SSIM |','|---|---:|---:|---:|---:|---:|---:|']
for r in v['pairs']:
    lines.append('| '+r['source']+' | '+f"{r['lpam_metrics'][2]:.5f}"+' | '+' | '.join(f"{r['groups'][label]['metrics'][2]:.5f}"for label in labels)+' |')
lines += ['', '| Source | Shared pixels | Scale %: seam / visibility | Negative %: seam / visibility |', '|---|---:|---:|---:|']
for r in v['pairs']:
    b=r['groups']['seam_only'];n=r['groups']['visible']
    lines.append(f"| {r['source']} | {r['common_pixels']} | {100*b['common_scale']:.3f} / {100*n['common_scale']:.3f} | {100*b['common_negative']:.3f} / {100*n['common_negative']:.3f} |")
lines += ['',
       '## Inspection and remaining bottleneck','',
       'Overview and targeted local crops across all five fresh scenes were inspected. Source015 retains a conspicuous doubled car wheel/body contour across all methods. Source019 still contains difficult occlusion/foreground structure; source021 visibility improves a leaf/junction that the legacy penalty leaves discontinuous, but does not establish general structure preservation. No automated ground-truth straightness or duplicate-edge count is available.','',
       'The support-feasibility audit identifies a concrete limitation: 8 of25 detected cores already contain pixels outside the initial overlap. For source015 region1,82 of3936 core pixels lie outside overlap. Every positive symmetric expansion is rejected, and no one-sided rectangle containing that unchanged core can satisfy complete-overlap validity. This full-overlap gate was introduced in our expanded-support prototype; it is not attributed to the original paper. The original-size correction lowers seam SSIM and is also rejected, leaving the doubled car uncorrected. Three other cores with fully valid interiors permit one-sided expansion despite having no valid symmetric expansion. Thus continued lambda tuning alone cannot address these blocked cases. A future separate development study should consider validity-mask-aware support/correspondence and validity-constrained cutting, preserving the current frozen comparison. This is not implemented in this cycle.','',
       '## Score-support audit','',
       'All30 fresh outputs were rerun for score reconstruction. Filtering to centers inside overlap with at least90% window overlap retains the primary four wins/one tie: visibility mean SSIM0.77957 versus legacy0.77084 and seam-only0.78157. See SCORE_SUPPORT_AUDIT_V2.md. Source015 official PSNR is sensitive to finite near-zero errors above300dB; a uniform100dB cap changes the seam-only mean from55.57 to42.93dB. Official results remain unchanged, and this PSNR difference is not evidence of a comparable visual improvement.','',
       '## Limits','',
       'The sample is five public pairs, not a new dataset, complete benchmark or statistically established superiority. Initial registration on017/019/021 emits a maximum-RANSAC-trials warning under the unchanged historical2000-trial setting. Outputs were retained and every method reads the same cached alignment; no seed, threshold or trial-count tuning was performed. Low quality can therefore also reflect the initial alignment. The scalar selection objective includes SSIM, so own-seam SSIM is not independent perceptual evidence. Coordinate-map scale and determinant diagnostics do not supply scene ground truth or count visible duplicated edges. Inspect actual crops for ghosting and bent structures. Fresh results were not used to tune the tested methods; any next revision must treat these inputs as development and use other fresh inputs.','',
       'Data source: https://web.cecs.pdx.edu/~fliu/project/stitch/dataset.html . Input hashes, duplicate matches and scene-review record: `analysis/visibility_fresh_input_manifest_frozen.json`. Algorithm/input freeze: `configs/visibility_fresh_frozen_v2.json`.','',
       'Evidence: `analysis/geometry_visibility_full20_v2_summary.json`, `analysis/geometry_visibility_fresh_v2_summary.json`, both validation JSON files, and all overview/crop sheets under `assets/geometry_visibility_*_v2/`.','']
(root/'docs/VISIBILITY_TOPOLOGY_RESULTS.md').write_text('\n'.join(lines),encoding='utf-8')
print('Wrote complete development/validation experiment record; development selected mode:',d['selected_development_mode'])
