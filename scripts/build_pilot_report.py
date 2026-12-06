"""Publish small, explicitly exploratory regional pilot evidence."""
from pathlib import Path
import json
from PIL import Image,ImageOps,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
first=json.loads((root/'results/context_boundary_pilot_v1/pilot.json').read_text(encoding='utf-8'))
owned_folder=root/'results/ownership_boundary_pilot_v2'
if not (owned_folder/'pilot.json').is_file():owned_folder=root/'results/ownership_boundary_pilot_v1'
owned=json.loads((owned_folder/'pilot.json').read_text(encoding='utf-8'))
rows=first+owned
out=root/'assets';out.mkdir(exist_ok=True)
try:font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
except OSError:font=ImageFont.load_default()
modes=['original','context','taper','both','context_ownership']
sheet=Image.new('RGB',(1500,1140),(244,247,250));draw=ImageDraw.Draw(sheet)
lines=['# Exploratory regional pilot','',
       'Three previously inspected author-dataset scenes, largest detected rectangle per scene.',
       'The cached alignment is historical VLFeat. These are local crop scores, not full-image or paper-table scores.','',
       '| Pair | Mode | Patch SSIM | Max perimeter displacement | Nonpositive Jacobian fraction |',
       '|---|---|---:|---:|---:|']
for iy,pair in enumerate([1,10,18]):
    for ix,mode in enumerate(modes):
        r=next(r for r in rows if r['pair']==pair and r['mode']==mode)
        lines.append(f"| {pair} | {mode} | {r['patch_metrics'][2]:.5f} | {r['max_perimeter_displacement']:.5f} | {r['nonpositive_jacobian_fraction']:.5f} |")
        if mode=='context_ownership':file=owned_folder/f'pair{pair}_ownership.png'
        else:file=root/'results/context_boundary_pilot_v1'/f'pair{pair}_{mode}.png'
        image=ImageOps.contain(Image.open(file).convert('RGB'),(280,310))
        x=ix*300;y=iy*380
        draw.text((x+8,y+8),f'{pair}: {mode}',fill='#13253d',font=font)
        draw.text((x+8,y+33),f"SSIM {r['patch_metrics'][2]:.4f}",fill='#13253d',font=font)
        sheet.paste(image,(x+10+(280-image.width)//2,y+62))
lines += ['', '## Interpretation','',
          '- Context-only raises local SSIM on all three selected boxes (1: 0.31848→0.34055; 10: 0.17012→0.18263; 18: 0.53928→0.66673). This is a pilot observation, not a generalization claim.',
          '- All-edge taper forces zero perimeter displacement but reduces alignment quality, especially in the narrow box of pair 18. An exact boundary constraint can be too restrictive.',
          '- Context plus source-ownership taper gives SSIM 0.34004, 0.16857, 0.66597. It retains most context gains on pairs 1/18, but is below original on pair 10. Context-only remains stronger on these three SSIM measurements.',
          '- A-owned perimeter displacement is exactly zero in the ownership version. Nonpositive Jacobians remain present; boundary identity alone does not prevent interior foldovers.',
          '- Original-mode output parity with upstream passed on all three crops. Those properties are checked in MATLAB, not inferred from a favorable image.',
          '- No final variant has been selected. Full-image integration, label-preservation checks, fixed-support/visual evaluation, and independent data remain necessary.','',
          'Derived images are credited to the LPAM upstream sample dataset.','']
if all('boundary_label_changes'in r for r in owned):
    assert all(r['boundary_label_changes']==0 for r in owned)
    lines += ['Post-cut source ownership on all valid perimeter pixels was also checked: zero changed labels on all three ownership-pilot crops.','']
sheet.save(out/'patch_pilot.png')
(root/'docs/PILOT_RESULTS.md').write_text('\n'.join(lines),encoding='utf-8')
(root/'analysis/local_extension_pilot.json').write_text(json.dumps({'scope':'Exploratory regional pilot only','rows':rows},indent=2),encoding='utf-8')
print('Pilot report and preview created: 15 regional outputs, 3 scenes.')
