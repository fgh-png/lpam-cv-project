from pathlib import Path
import json
from PIL import Image,ImageOps,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1];folder=root/'results/aggressive_expansion_v1'
sheet=Image.new('RGB',(1800,975),'#f5f7fa');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
for row,pair in enumerate([4,20,6]):
    r=json.loads((folder/f'pair{pair}'/'run.json').read_text(encoding='utf-8'))
    if pair in [4,20]:
        old=json.loads((root/'results/adaptive_support_development_v1'/f'pair{pair}'/'run.json').read_text(encoding='utf-8'))
        box=next(g['core']for g in old['adaptive']['regions']if g['selected_margin']>0)
    else:
        regions=r['best64']['regions'];regions=regions if isinstance(regions,list)else[regions]
        box=max((g['core']for g in regions),key=lambda b:(b[1]-b[0]+1)*(b[3]-b[2]+1))
    y1,y2,x1,x2=box
    for col,mode in enumerate(['lpam','fixed16','fixed32','fixed64','best32','best64']):
        if mode=='lpam':path=root/'results'/f'paper_vlfeat_pair{pair}_native'/'lpam_corrected_frames.png';score=r['lpam_metrics'][2]
        else:path=folder/f'pair{pair}'/f'{mode}.png';score=r[mode]['metrics'][2]
        x=col*300;y=row*325;draw.text((x+5,y+5),f'Pair {pair}: {mode}',font=font,fill='#13253d');draw.text((x+5,y+30),f'Full seam SSIM {score:.5f}',font=font,fill='#13253d')
        with Image.open(path)as im:
            crop=im.crop((max(0,x1-65),max(0,y1-65),min(im.width,x2+64),min(im.height,y2+64)))
            crop=ImageOps.contain(crop.convert('RGB'),(280,260));sheet.paste(crop,(x+10+(280-crop.width)//2,y+58))
(root/'assets').mkdir(exist_ok=True);sheet.save(root/'assets/aggressive_cases_4_20_6.png')
print('Saved fixed diagnostic crops; labels give whole-panorama seam SSIM, not crop scores.')
