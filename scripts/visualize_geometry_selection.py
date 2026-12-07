from pathlib import Path
import argparse,json
from PIL import Image,ImageOps,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--name',default='geometry_selection_pilot_v1');p.add_argument('--refinement');args=p.parse_args()
folder=root/'results'/args.name;out=root/'assets'/(args.name+('_refined' if args.refinement else ''));out.mkdir(exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
count=0
for path in sorted(folder.glob('pair*/run.json')):
    r=json.loads(path.read_text());pid=r['pair'];groups=r['groups']
    if args.refinement:
        extra=json.loads((root/'results'/args.refinement/f'pair{pid}'/'run.json').read_text())
        additional=extra['groups'] if isinstance(extra['groups'],list) else [extra['groups']]
        groups=sorted(groups+additional,key=lambda g:g['lambda'])
    regions=groups[0]['regions'];regions=regions if isinstance(regions,list)else([regions]if regions else[])
    for index,reg in enumerate(regions):
        y1,y2,x1,x2=reg['core']
        paths=[root/'results'/f'paper_vlfeat_pair{pid}_native'/'lpam_corrected_frames.png']+[path.parent/f"{g['label']}.png" if (path.parent/f"{g['label']}.png").exists() else root/'results'/args.refinement/f'pair{pid}'/f"{g['label']}.png"for g in groups]
        labels=[f"LPAM SSIM={r['lpam_metrics'][2]:.5f}"]+[f"lambda={g['lambda']} SSIM={g['metrics'][2]:.5f}"for g in groups]
        images=[Image.open(f).convert('RGB')for f in paths]
        w,h=images[0].size;box=(max(0,x1-65),max(0,y1-65),min(w,x2+64),min(h,y2+64))
        sheet=Image.new('RGB',(360*len(images),440),'#f5f7fa');d=ImageDraw.Draw(sheet)
        for col,(im,label)in enumerate(zip(images,labels)):
            d.text((360*col+6,6),label,font=font,fill='#14253e')
            crop=ImageOps.contain(im.crop(box),(350,370));sheet.paste(crop,(col*360+5+(350-crop.width)//2,40))
        d.text((6,416),f'Pair {pid}, region {index+1}, identical crops; SSIM labels are full-seam scores, not crop quality.',font=font,fill='#14253e')
        sheet.save(out/f'pair{pid}_region{index+1}.png');count+=1
print(f'Saved {count} detected-region comparison sheets.')
