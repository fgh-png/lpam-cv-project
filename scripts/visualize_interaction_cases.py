"""Show declared diagnostic cases 4/20; does not select cases by new scores."""
from pathlib import Path
import json
from PIL import Image,ImageOps,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1];folder=root/'results/interaction_ablation_batched_v1'
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
sheet=Image.new('RGB',(1800,650),'#f5f7fa');draw=ImageDraw.Draw(sheet)
for row,pair in enumerate([4,20]):
    p=folder/f'pair{pair}'/'run.json'
    if not p.is_file():continue
    d=json.loads(p.read_text(encoding='utf-8'))
    region=next(r for r in d['control']['regions']if r['selected_margin']>0)
    y1,y2,x1,x2=region['support']
    box=(max(0,x1-26),max(0,y1-26),x2+25,y2+25)
    for col,mode in enumerate(['lpam','control','protect','seam','both','gate_only']):
        if mode=='lpam':path=root/'results'/f'paper_vlfeat_pair{pair}_native'/'lpam_corrected_frames.png';score=d['reference_metrics'][2]
        else:path=folder/f'pair{pair}'/f'{mode}.png';score=d[mode]['metrics'][2]
        x=col*300;y=row*325
        draw.text((x+6,y+6),f'Pair {pair}: {mode}',font=font,fill='#13253d')
        draw.text((x+6,y+30),f'Full seam SSIM {score:.5f}',font=font,fill='#13253d')
        with Image.open(path)as im:
            b=(box[0],box[1],min(im.width,box[2]),min(im.height,box[3]))
            im=ImageOps.contain(im.crop(b).convert('RGB'),(280,260))
            sheet.paste(im,(x+10+(280-im.width)//2,y+58))
out=root/'assets';out.mkdir(exist_ok=True);sheet.save(out/'interaction_cases_4_20.png')
print('Saved preselected diagnostic-region crops; labels show full-panorama seam SSIM, not crop scores.')
