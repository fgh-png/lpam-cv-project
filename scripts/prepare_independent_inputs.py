"""Input-only selection in prespecified order; never reads algorithm scores."""
from pathlib import Path
import hashlib,json,zipfile
import numpy as np
from scipy.fft import dctn
from PIL import Image,ImageOps,ImageDraw
root=Path(__file__).resolve().parents[1];raw=root/'third_party/independent_parallax'
plan=json.loads((root/'configs/independent_validation_plan.json').read_text(encoding='utf-8'))
out=raw/'inputs';out.mkdir(exist_ok=True)
def phash(im):
    a=np.asarray(im.convert('L').resize((32,32),Image.Resampling.LANCZOS),dtype=float)
    a=dctn(a,type=2,norm='ortho')[:8,:8];v=a.ravel();return v>np.median(v[1:])
dev=[]
for p in (root/'third_party/LPAM_seam-cutting-main/Imgs').iterdir():
    if p.suffix.lower()in ['.jpg','.jpeg','.png']:
        with Image.open(p)as im:dev.append((p.name,hashlib.sha256(p.read_bytes()).hexdigest(),phash(im)))
records=[];selected=[]
for source in plan['candidate_order']:
    p=raw/f'{source}.zip'
    if not zipfile.is_zipfile(p):records.append({'source':source,'status':'unavailable_or_incomplete'});continue
    z=zipfile.ZipFile(p);names=sorted(n for n in z.namelist()if Path(n).suffix.lower()in ['.jpg','.jpeg'] and 'ours'not in n.lower())
    if len(names)!=2:records.append({'source':source,'status':'not_exactly_two_jpeg_inputs','names':names});continue
    images=[];matches=[];inputs=[]
    for side,name in zip(['left','right'],names):
        data=z.read(name);dest=out/f'{source}_{side}.jpg';dest.write_bytes(data)
        with Image.open(dest)as im:
            h=phash(im);images.append({'sha256':hashlib.sha256(data).hexdigest(),'size':im.size,'source_file':name})
            nearest=min([(int(np.count_nonzero(h!=dh)),dn)for dn,_,dh in dev])
            matches.append({'hamming':nearest[0],'development_file':nearest[1]})
        inputs.append(dest.relative_to(root).as_posix())
    duplicate=any(x['hamming']<=8 for x in matches)
    excluded=source in plan.get('input_review_exclusions',{})
    row={'source':source,'status':'excluded_phash_duplicate'if duplicate else 'input_review_candidate','inputs':inputs,'images':images,'nearest_development_matches':matches}
    if excluded:row['status']='excluded_prior_paper_scene';row['reason']=plan['input_review_exclusions'][source]
    records.append(row)
    if not duplicate and not excluded and len(selected)<plan['target_pairs']:
        row['id']=len(selected)+1;selected.append(row)
manifest={'plan':plan,'status':'Pending input-only scene review; no algorithm outputs observed','selected':selected,'records':records}
(root/'analysis/independent_input_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
sheet=Image.new('RGB',(1000,max(1,len(selected))*220),'white');draw=ImageDraw.Draw(sheet)
for row,r in enumerate(selected):
    for col,path in enumerate(r['inputs']):
        with Image.open(root/path)as im:
            im=ImageOps.contain(im.convert('RGB'),(480,185));sheet.paste(im,(col*500,row*220+25))
        draw.text((col*500+5,row*220+5),r['source']+' '+('left'if col==0 else'right'),fill='black')
sheet.save(root/'analysis/independent_input_contact.png')
print(json.dumps({'selected_candidates':[x['source']for x in selected],'records':[(x['source'],x['status'])for x in records]}))
