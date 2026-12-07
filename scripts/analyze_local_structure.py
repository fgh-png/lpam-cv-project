"""Common-domain deformation diagnostics and exhaustive detected-region crops.

Thresholds flag locations for inspection, not ground-truth quality or test-time gates.
"""
from pathlib import Path
import json
import numpy as np
from scipy.io import loadmat
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont, ImageOps

root=Path(__file__).resolve().parents[1]
folder=root/'results/local_structure_v1'
asset=root/'assets/local_structure';asset.mkdir(exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
modes=['fixed0','best0','best32','best64']
results=[]

def stat(g,domain):
    n=int(domain.sum());assert n>0
    j=g['jdet'][domain];hi=g['smax'][domain];lo=g['smin'][domain]
    anis=hi/np.maximum(lo,1e-6)
    return dict(pixels=n,fold_fraction=float(np.mean(j<=0)),
                negative_determinant_fraction=float(np.mean(j < -1e-3)),
                near_singular_fraction=float(np.mean(np.abs(j)<=1e-3)),
                severe_scale_fraction=float(np.mean((hi>2)|(lo<.5))),
                anisotropy_over2_fraction=float(np.mean(anis>2)),
                displacement_p95=float(np.percentile(g['displacement'][domain],95)))

for case in [f'independent_{i}' for i in range(1,6)]+['development_20']:
    dest=folder/case
    audit=json.loads((dest/'audit.json').read_text())
    assert all(r['parity_passed'] for r in audit.values())
    domains=loadmat(dest/'domains.mat')
    data={m:loadmat(dest/f'{m}.mat') for m in modes}
    independent=case.startswith('independent');pid=int(case.split('_')[-1])
    base=root/'results'/(f'independent_parallax_pair{pid}_native' if independent else 'paper_vlfeat_pair20_native')
    prev=root/'results'/('aggressive_independent_v1' if independent else 'aggressive_expansion_v1')/f'pair{pid}'
    row=dict(case=case,groups={},parity_passed=True)
    for mode in modes:
        row['groups'][mode]={domain:stat(data[mode],domains[domain].astype(bool))
                             for domain in ['initial_domain','common_domain']}
    sourceA=Image.open(base/'aligned_left.png').convert('RGB')
    images=[sourceA,Image.open(base/'lpam_corrected_frames.png').convert('RGB')]
    images += [Image.open(prev/f'{m}.png').convert('RGB') for m in modes[1:]]
    arr=np.array(images[-1]);g=data['best64'];owned=g['a'].astype(bool)
    scale=(g['smax']>2)|(g['smin']<.5)
    fold=g['jdet']<=0
    risk=scale&owned&domains['support'].astype(bool)
    arr[risk]=(.35*arr[risk]+.65*np.array([255,145,0])).astype('uint8')
    risk=fold&owned&domains['support'].astype(bool)
    arr[risk]=[255,0,70]
    seam=ndi.binary_dilation(owned)&g['b'].astype(bool)
    arr[seam]=[0,230,200]
    images.append(Image.fromarray(arr))
    regions=audit['best64']['regions'];regions=regions if isinstance(regions,list) else [regions]
    boxes=[r['core'] for r in regions]
    # Include the largest visible fold component even if it is outside the cores.
    labels,num=ndi.label(fold&owned&domains['support'].astype(bool))
    if num:
        sizes=np.bincount(labels.ravel());sizes[0]=0
        largest=int(sizes.argmax());ys,xs=np.where(labels==largest)
        boxes.append([int(ys.min()+1),int(ys.max()+1),int(xs.min()+1),int(xs.max()+1)])
        row['largest_visible_best64_fold_component_pixels']=int(sizes[largest])
    names=['Aligned source A','LPAM','Gate only','Max expansion 32','Max expansion 64','64: red J<=0 / orange scale']
    roi_records=[]
    for index,box in enumerate(boxes):
        y1,y2,x1,x2=box
        # Same crop for every method; MATLAB 1-based inclusive to PIL half-open.
        cx=(x1+x2-2)//2;cy=(y1+y2-2)//2
        width=min(sourceA.width,max(200,min(480,x2-x1+97)))
        height=min(sourceA.height,max(160,min(400,y2-y1+97)))
        left=max(0,min(sourceA.width-width,cx-width//2));top=max(0,min(sourceA.height-height,cy-height//2))
        bounds=(left,top,left+width,top+height)
        sheet=Image.new('RGB',(2160,440),'#f5f7fa');draw=ImageDraw.Draw(sheet)
        for col,(im,label) in enumerate(zip(images,names)):
            draw.text((col*360+6,6),label,font=font,fill='#14253e')
            crop=ImageOps.contain(im.crop(bounds),(350,370))
            sheet.paste(crop,(col*360+5+(350-crop.width)//2,42))
        tag='largest-fold' if index>=len(regions) else f'region{index+1}'
        draw.text((8,416),f'{case} / {tag} / shared crop xyxy={bounds}; cyan=seam; diagnostics only',font=font,fill='#14253e')
        path=asset/f'{case}_{tag}.png';sheet.save(path)
        roi_records.append(dict(label=tag,bounds_xyxy=bounds,path=str(path.relative_to(root))))
    row['crops']=roi_records;results.append(row)

out={'scope':'Five frozen independent pairs and previously identified development failure pair 20.',
     'domains':{'initial_domain':'union of committed supports, intersect initial source-A validity eroded one pixel',
                'common_domain':'initial_domain intersect all four final A masks, then erode common A one pixel'},
     'thresholds':'diagnostic only: determinant <=0; also report determinant <-1e-3 and abs(determinant)<=1e-3 separately; singular value >2 or <0.5; anisotropy >2',
     'limitations':'Backward coordinate maps describe deformation relative to initial aligned source A. No geometric ground truth, perceptual score or duplicate-edge count. Shared domains exclude changes in source ownership; initial domain includes potentially hidden warps. Percentages refer to support pixels, not the entire panorama.',
     'cases':results}
(root/'analysis/local_structure_audit.json').write_text(json.dumps(out,indent=2))
lines=['# Local structure and deformation audit','',out['scope'],'',
       'Diagnostic exports reproduce existing images and masks exactly (LPAM floating-point frames also match within 1e-10). The frozen algorithm is unchanged. All detected cores, plus the largest visible fold cluster if present, are shown with identical crops across methods.','',
       'The table uses a shared source-A pixel domain inside the union of committed supports. It avoids comparing different seam-dependent pixel sets. Scale flags mean maximum singular value >2 or minimum <0.5. They indicate strong deformation, not necessarily visible errors.','',
       '| Case | Shared pixels | LPAM J<=0 % | Gate J<=0 % | 32 J<=0 % | 64 J<=0 % | LPAM scale flag % | 64 scale flag % |',
       '|---|---:|---:|---:|---:|---:|---:|---:|']
for r in results:
    s={m:r['groups'][m]['common_domain'] for m in modes}
    lines.append(f"| {r['case']} | {s['fixed0']['pixels']} | "+' | '.join(f"{100*s[m]['fold_fraction']:.3f}" for m in modes)+f" | {100*s['fixed0']['severe_scale_fraction']:.3f} | {100*s['best64']['severe_scale_fraction']:.3f} |")
lines += ['',out['limitations'],'','Red marks nonpositive map determinant, including both folds and collapsed/clamped sampling. It must not be interpreted as a count of visible folds. The JSON separates robust negative determinants (<-1e-3) from near-singular maps (absolute determinant <=1e-3). Orange marks strong local scale change; cyan marks the final seam. Source A is a useful structural reference but is not a ground-truth panorama. Straightness and ghosting require inspecting the actual crops. No parameters were retuned.','']
(root/'docs/LOCAL_STRUCTURE_AUDIT.md').write_text('\n'.join(lines),encoding='utf-8')
print('\n'.join(lines))
