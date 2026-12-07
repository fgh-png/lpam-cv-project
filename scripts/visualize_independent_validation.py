from pathlib import Path
import json
from PIL import Image,ImageOps,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1];folder=root/'results/aggressive_independent_v1'
rows=[json.loads(p.read_text(encoding='utf-8'))for p in folder.glob('pair*/run.json')];rows=[r for r in rows if r['status']=='completed'];rows.sort(key=lambda r:r['pair'])
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15)
sheet=Image.new('RGB',(1600,max(1,len(rows))*275),'#f5f7fa');draw=ImageDraw.Draw(sheet)
for iy,r in enumerate(rows):
    for ix,mode in enumerate(['lpam','fixed16','best0','best32','best64']):
        if mode=='lpam':p=root/'results'/f"independent_parallax_pair{r['pair']}_native"/'lpam_corrected_frames.png';score=r['lpam_metrics'][2]
        else:p=folder/f"pair{r['pair']}"/f'{mode}.png';score=r[mode]['metrics'][2]
        x=ix*320;y=iy*275;draw.text((x+6,y+5),f"{r['source']} {mode}: {score:.5f}",font=font,fill='#13253d')
        with Image.open(p)as im:
            im=ImageOps.contain(im.convert('RGB'),(308,235));sheet.paste(im,(x+6+(308-im.width)//2,y+32))
(root/'assets').mkdir(exist_ok=True);sheet.save(root/'assets/independent_validation.png')
print('Saved completed independent panoramas; no cherry-picked scenes.')
