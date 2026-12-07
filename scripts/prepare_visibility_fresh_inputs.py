"""Input-only duplicate screening in the declared acquisition order."""
from pathlib import Path
import hashlib,json,zipfile
import numpy as np
from scipy.fft import dctn
from PIL import Image,ImageOps,ImageDraw
root=Path(__file__).resolve().parents[1];raw=root/'third_party/visibility_fresh';out=raw/'inputs';out.mkdir(exist_ok=True)
plan=json.loads((root/'configs/visibility_fresh_inputs_plan_v2.json').read_text())
def phash(im):
    v=dctn(np.asarray(im.convert('L').resize((32,32)),dtype=float),type=2,norm='ortho')[:8,:8].ravel()
    return v>np.median(v[1:])
refs=[]
paths=list((root/'third_party/LPAM_seam-cutting-main/Imgs').iterdir())+list((root/'third_party/independent_parallax/inputs').glob('*'))
for p in paths:
    if p.suffix.lower() not in ['.jpg','.jpeg','.png']:continue
    with Image.open(p)as im:refs.append((p.relative_to(root).as_posix(),hashlib.sha256(p.read_bytes()).hexdigest(),phash(im)))
records=[];selected=[]
for source in plan['candidate_order']:
    p=raw/f'{source}.zip'
    if not zipfile.is_zipfile(p):
        records.append({'source':source,'status':'not_acquired'});continue
    z=zipfile.ZipFile(p);names=sorted(n for n in z.namelist()if Path(n).suffix.lower()in ['.jpg','.jpeg'])
    if len(names)!=2:records.append({'source':source,'status':'not_two_inputs','names':names});continue
    row={'source':source,'inputs':[],'images':[],'nearest_matches':[]};duplicate=False
    for side,name in zip(['left','right'],names):
        data=z.read(name);dest=out/f'{source}_{side}.jpg';dest.write_bytes(data);sha=hashlib.sha256(data).hexdigest()
        with Image.open(dest)as im:
            h=phash(im);size=im.size
            nearest=min((int(np.count_nonzero(h!=rh)),rn)for rn,_,rh in refs)
            duplicate|=nearest[0]<=8 or any(sha==rs for _,rs,_ in refs)
        row['inputs'].append(dest.relative_to(root).as_posix());row['images'].append({'sha256':sha,'size':size,'source_file':name})
        row['nearest_matches'].append({'hamming':nearest[0],'file':nearest[1]})
    row['status']='excluded_duplicate'if duplicate else 'pending_input_review';records.append(row)
    if not duplicate and len(selected)<plan['target_pairs']:row['id']=len(selected)+1;selected.append(row)
manifest={'plan':plan,'status':'pending_input_review','selected':selected,'records':records}
(root/'analysis/visibility_fresh_input_manifest.json').write_text(json.dumps(manifest,indent=2))
sheet=Image.new('RGB',(1200,max(1,len(selected))*240),'white');d=ImageDraw.Draw(sheet)
for iy,r in enumerate(selected):
    for ix,p in enumerate(r['inputs']):
        with Image.open(root/p)as im:im=ImageOps.contain(im.convert('RGB'),(585,210));sheet.paste(im,(ix*600,iy*240+25))
        d.text((ix*600+5,iy*240+5),r['source']+' '+['left','right'][ix],fill='black')
sheet.save(root/'analysis/visibility_fresh_inputs.png')
print(json.dumps({'selected':[r['source']for r in selected],'records':[(r['source'],r['status'])for r in records]}))
