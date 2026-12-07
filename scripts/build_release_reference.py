"""Publish expected metrics/pixel hashes, never registration/intermediate caches."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def pixels(p,mask=False):
    a=np.asarray(Image.open(p));a=a.astype(bool).astype('uint8')if mask else a.astype('uint8')
    return hashlib.sha256(a.tobytes(order='F')).hexdigest()
fresh=read(root/'analysis/visibility_fresh_input_manifest_frozen.json')['selected'];rows=[]
for dataset,ids in [('development',range(1,21)),('fresh',range(1,6))]:
    for pid in ids:
        baseline=root/'results'/(f'paper_vlfeat_pair{pid}_native'if dataset=='development'else f'visibility_fresh_pair{pid}_native')
        source=str(pid)if dataset=='development'else fresh[pid-1]['source']
        base=read(baseline/'run.json');inputs=[]
        for p in base['inputs']:
            p=Path(p);inputs.append(p.relative_to(root).as_posix())
        r={'dataset':dataset,'id':pid,'source':source,'inputs':inputs,'input_sha256':[hashlib.sha256((root/p).read_bytes()).hexdigest()for p in inputs],
           'H':base['features']['H'],'methods':[]}
        directory=root/'results'/('geometry_visibility_full20_v2'if dataset=='development'else'geometry_visibility_fresh_v2')/f'pair{pid}'
        study=read(directory/'run.json')
        for method in ['lpam','seam_only','legacy','visibility','topology','combined']:
            if method=='lpam':
                image=baseline/'lpam_corrected_frames.png';a=baseline/'mask_a_final.png';b=baseline/'mask_b_final.png';metrics=base['metrics']['corrected_frames']
            elif method=='seam_only':
                if dataset=='development':
                    prev=root/'results/geometry_selection_full20_v1'/f'pair{pid}';image=prev/'lambda_0.png';a=prev/'lambda_0_a.png';b=prev/'lambda_0_b.png';metrics=read(prev/'run.json')['groups'][0]['metrics']
                else:
                    image=directory/'seam_only.png';mat=__import__('scipy.io',fromlist=['loadmat']).loadmat(directory/'seam_only.mat');metrics=study['seam_only_metrics']
                    r['methods'].append({'method':method,'metrics':metrics,'pixel_sha256':pixels(image),'mask_a_sha256':hashlib.sha256(mat['a'].astype('uint8').tobytes(order='F')).hexdigest(),'mask_b_sha256':hashlib.sha256(mat['b'].astype('uint8').tobytes(order='F')).hexdigest()});continue
            else:
                label='visible'if method=='visibility'else method;image=directory/f'{label}.png';a=directory/f'{label}_a.png';b=directory/f'{label}_b.png';metrics=next(g['metrics']for g in study['groups']if g['label']==label)
            r['methods'].append({'method':method,'metrics':metrics,'pixel_sha256':pixels(image),'mask_a_sha256':pixels(a,True),'mask_b_sha256':pixels(b,True)})
        rows.append(r)
out={'scope':'Reference values for all25 inputs and six frozen methods; no cached H used for inference. Byte hashes mean decoded MATLAB-column-major pixels, not PNG bytes.','metric_tolerance':1e-8,'pairs':rows}
(root/'configs/release_reference_v1.json').write_text(json.dumps(out,indent=2));print('Recorded25 inputs,150 output references.')
