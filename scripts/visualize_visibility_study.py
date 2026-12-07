from pathlib import Path
import argparse,json
from PIL import Image,ImageOps,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--fresh',action='store_true');args=p.parse_args()
name='geometry_visibility_fresh_v2'if args.fresh else'geometry_visibility_full20_v2'
folder=root/'results'/name;out=root/'assets'/name;out.mkdir(exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16);rows=sorted([json.loads(p.read_text())for p in folder.glob('pair*/run.json')],key=lambda r:r['pair']);rows=[r for r in rows if r['status']=='completed']
overview=Image.new('RGB',(1800,max(1,len(rows))*250),'#f5f7fa');od=ImageDraw.Draw(overview);count=0
for iy,r in enumerate(rows):
    pid=r['pair'];dest=folder/f'pair{pid}';groups={g['label']:g for g in r['groups']}
    bname=f'visibility_fresh_pair{pid}_native'if args.fresh else f'paper_vlfeat_pair{pid}_native'
    paths=[root/'results'/bname/'lpam_corrected_frames.png',dest/'seam_only.png'if args.fresh else root/'results/geometry_selection_full20_v1'/f'pair{pid}'/'lambda_0.png']+[dest/f'{l}.png'for l in ['legacy','visible','topology','combined']]
    images=[Image.open(p).convert('RGB')for p in paths];labels=['LPAM','Seam only','Legacy penalty','Visibility','Topology','Combined']
    for ix,(im,label)in enumerate(zip(images,labels)):
        od.text((ix*300+5,iy*250+5),r['source']+' '+label,font=font,fill='#14253e')
        preview=ImageOps.contain(im,(290,215));overview.paste(preview,(ix*300+5,iy*250+30))
    regions=groups['legacy']['regions'];regions=regions if isinstance(regions,list)else([regions]if regions else[])
    for index,g in enumerate(regions):
        y1,y2,x1,x2=g['core'];w,h=images[0].size;box=(max(0,x1-65),max(0,y1-65),min(w,x2+64),min(h,y2+64))
        sheet=Image.new('RGB',(2160,440),'#f5f7fa');d=ImageDraw.Draw(sheet)
        for ix,(im,label)in enumerate(zip(images,labels)):
            d.text((ix*360+6,6),label,font=font,fill='#14253e');crop=ImageOps.contain(im.crop(box),(350,370));sheet.paste(crop,(ix*360+5+(350-crop.width)//2,40))
        d.text((6,416),f'{r["source"]} region{index+1}: same crop, not ground-truth geometry.',font=font,fill='#14253e');sheet.save(out/f'pair{pid}_region{index+1}.png');count+=1
overview.save(out/'overview.png');print(f'Saved overview and {count} detected-region sheets.')
