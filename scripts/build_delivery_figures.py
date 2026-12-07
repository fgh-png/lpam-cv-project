from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1];out=root/'assets/release';out.mkdir(parents=True,exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
for source,name,caption in [
 ('assets/geometry_visibility_full20_v2/pair20_region1.png','structure_tradeoff.jpg','Development20: reduced car-window/mirror stretching; no ground-truth geometry.'),
 ('assets/geometry_visibility_fresh_v2/pair1_region1.png','failure015.jpg','Fresh015 failure retained: doubled car body/wheel contour remains.')]:
    im=Image.open(root/source).convert('RGB');sheet=Image.new('RGB',(1080,440),'#f5f7fa');d=ImageDraw.Draw(sheet)
    for i,(col,label)in enumerate(zip([0,1,3],['Original LPAM','Seam SSIM only','Visibility-aware (main)'])):
        sheet.paste(im.crop((col*360,35,(col+1)*360,410)),(i*360,35));d.text((i*360+6,7),label,font=font,fill='#14253e')
    d.text((8,416),caption,font=font,fill='#14253e');sheet.save(out/name,quality=87,optimize=True)
print('Built main-method tradeoff and retained failure figures.')
