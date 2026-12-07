"""Write experiment notes, not the course report/PDF."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
s=json.loads((root/'analysis/geometry_selection_full20_v1_summary.json').read_text())
assert s['completed_pairs']==list(range(1,21))
pilot=json.loads((root/'analysis/geometry_selection_pilot_v1_refined_summary.json').read_text())
base=s['groups']['0'];new=s['groups']['0.1']
retained=new['sum_ssim_gain_vs_gate']/base['sum_ssim_gain_vs_gate']
scale_reduction=1-new['mean_common_scale_fraction']/base['mean_common_scale_fraction']
negative_reduction=1-new['mean_common_negative_fraction']/base['mean_common_negative_fraction']
lines=['# Geometry-aware development experiment','',
       'The development plan is in GEOMETRY_DEVELOPMENT_PLAN.md. No course report/PDF was generated. The first four pilot weights all failed the joint development criteria. A follow-up probe at 0.1 was declared after examining utility-line crossings; it passed on the three pilots, retaining 87.2% of expansion gain above gate-only while reducing pair20 strong-scale risk by 76.3%. This is development tuning, not independent evidence.','',
       'Weight 0.1 and algorithm hashes were then frozen before all20 outputs. All 20 development pairs completed two groups (40 runs). Zero-weight parity matches the existing best64 metrics, masks and composite PNGs. The three pilot outputs also repeat exactly.','',
       '| Method | RGB L2 down | PSNR up | SSIM up | ZNCC distance down |',
       '|---|---:|---:|---:|---:|']
for label,metrics in [('LPAM',s['lpam_mean_metrics']),('Original-size gate only',s['gate_mean_metrics']),('Seam-only multiscale',base['mean_metrics']),('Geometry penalty 0.1',new['mean_metrics'])]:
    lines.append('| '+label+' | '+' | '.join(f'{v:.5f}'for v in metrics)+' |')
lines += ['',f"Full20 retention of the summed SSIM expansion gain above gate-only: {retained:.1%}. Unlike the pilot, this is a broader development check and is not used to retune the weight.",'',
       '| Diagnostic | Seam only | Geometry penalty |',
       '|---|---:|---:|',
       f"| Mean common-domain strong-scale fraction | {base['mean_common_scale_fraction']:.3%} | {new['mean_common_scale_fraction']:.3%} |",
       f"| Mean common-domain negative determinant fraction | {base['mean_common_negative_fraction']:.3%} | {new['mean_common_negative_fraction']:.3%} |",
       f"| Fixed initial-seam SSIM | {base['mean_fixed_initial_seam_ssim']:.5f} | {new['mean_fixed_initial_seam_ssim']:.5f} |",
       f"| Expanded region choices | {base['expanded_regions']} | {new['expanded_regions']} |",
       f"| Skipped region choices | {base['skipped_regions']} | {new['skipped_regions']} |",
       f"| Lost coverage pixels | {base['lost_coverage_pixels']} | {new['lost_coverage_pixels']} |",
       f"| Single serial mean seconds, geometry included | {base['mean_seconds_with_geometry']:.3f} | {new['mean_seconds_with_geometry']:.3f} |",'',
       f"The paired mean strong-scale fraction decreases by {scale_reduction:.1%}; the paired mean robust negative-determinant fraction decreases by {negative_reduction:.1%}. Domains are identical across these two methods within each pair, intersecting their final source-A ownership and the union of committed supports. They are not entire panoramas. Full initially valid source-A support diagnostics are retained in JSON as a check against hiding distortion through seam changes. Fractions are averaged per pair, not pooled across pixels.",'',
       'On the fixed initially valid source-A support domain (including pixels hidden by the final seam), the paired mean strong-scale fraction also decreases from 8.395% to 5.743%, and robust negative determinants from 1.095% to 0.517%. Thus the reduction is not solely an effect of changing final source ownership. These domains still do not supply ground-truth scene geometry.','',
       f"SSIM losses versus seam-only: {new['ssim_losses_vs_zero']}. Wins: {new['ssim_wins_vs_zero']}. Losses versus gate-only: {new['ssim_losses_vs_gate']}; versus original LPAM: {new['ssim_losses_vs_lpam']}. All are retained, not filtered.",'',
       '## Pairwise tradeoffs','',
       '| Pair | SSIM change vs seam-only | Common scale %: old / new | Common negative %: old / new |',
       '|---|---:|---:|---:|']
for p in s['pairs']:
    b,n=p['groups'];lines.append(f"| {p['pair']} | {n['metrics'][2]-b['metrics'][2]:+.5f} | {100*b['common_scale_fraction']:.3f} / {100*n['common_scale_fraction']:.3f} | {100*b['common_negative_fraction']:.3f} / {100*n['common_negative_fraction']:.3f} |")
lines += ['',
       'The method changes candidate ranking, not SIFT Flow or graph-cut optimization. It measures added damage on a fixed core-plus64 initially valid source-A domain, including pixels a later seam could hide. Positive per-pixel increases are penalized; improvements elsewhere cannot cancel newly introduced damage. No blanket earlier-region protection, structure weights or new hard topology veto was added.','',
       'Map singular values and determinants are diagnostics without geometric ground truth. Their reduction is not proof of improved straightness or perceptual quality. Higher own-seam SSIM is not an independent quality measure because it participates in selection. Runtime includes geometry bookkeeping and is a single serial observation, not a repeated speed benchmark.','',
       '## Remaining checks','',
       'Local comparisons were inspected for pair20, the largest SSIM regressions (1/2/4), the below-LPAM case9, and the only SSIM win case19. In pair20 the conspicuous car-window/mirror stretch is reduced, but the output is not established as distortion-free. Pair2 illustrates a limit: the candidate changes from margin16 to64 and loses SSIM while the common-visible-domain scale/negative fractions stay unchanged; the selector also penalizes hidden initially valid source-A pixels. Pair4 skips the fifth correction and retains a visible curb discontinuity that the seam-only correction improves. Pair9 trades much lower scale flags for a higher negative-determinant fraction, and is worse in SSIM than LPAM. These failures show that the scalar cost and visible structural quality are not interchangeable. No automatic edge-duplication or straightness ground truth was available.','',
       'Do not tune on these full20 outcomes while presenting the same run as validation. The earlier five independent inputs informed this proposal, so a fresh frozen-input validation is still required. Geometry penalties do not establish literature-wide novelty or solve the paper-baseline reproduction gap. Further work should isolate visible versus hidden map penalties and added topology cost before adding structure weights or changing flow smoothing.','',
       'Evidence: `analysis/geometry_selection_full20_v1_summary.json`, `analysis/geometry_full20_validation.json`, `configs/geometry_selection_full20_frozen_v1.json`, and `assets/geometry_selection_full20_v1/`.','']
(root/'docs/GEOMETRY_DEVELOPMENT_RESULTS.md').write_text('\n'.join(lines),encoding='utf-8')
print(f'Wrote experiment record; retained SSIM gain {retained:.1%}; scale reduction {scale_reduction:.1%}; negative reduction {negative_reduction:.1%}.')
