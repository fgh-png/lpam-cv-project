"""Enumerate deliverable text and image files, preserving exact frozen bytes."""
from pathlib import Path
import hashlib,json,argparse,base64,math
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--batch',type=int);p.add_argument('--size',type=int,default=12);p.add_argument('--segment',type=int);p.add_argument('--length',type=int,default=18000);p.add_argument('--binary');args=p.parse_args()
files=[]
for folder,exts in [('matlab',{'.m'}),('scripts',{'.py','.ps1'}),('configs',{'.json'}),('docs',{'.md'})]:
    files += [f for f in (root/folder).rglob('*')if f.is_file()and f.suffix in exts]
files += [f for f in (root/'analysis').glob('*.json')if not f.name.endswith('_manifest.json')]
files += list((root/'analysis').glob('release_timing_*_v1.csv'))
files += list((root/'assets/release').glob('*.svg'))
files += [root/f for f in ['README.md','.gitignore','.gitattributes','requirements-analysis.txt','requirements-analysis-lock.txt','source_manifest.json']]
files=sorted(set(files));records=[{'path':f.relative_to(root).as_posix(),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size}for f in files]
if args.binary:
    dest=root/args.binary;assert dest.resolve().is_relative_to(root.resolve());payload=base64.b64encode(dest.read_bytes()).decode('ascii')
else:payload=json.dumps([{'path':f.relative_to(root).as_posix(),'mode':'100644','type':'blob','content':f.read_bytes().decode('utf-8')}for f in files],ensure_ascii=True)
if args.segment is not None:
    print(json.dumps({'segment':args.segment,'text':payload[args.segment*args.length:(args.segment+1)*args.length]}))
elif args.batch is None:print(json.dumps({'files':records,'total_bytes':sum(r['bytes']for r in records),'payload_chars':len(payload),'segments':math.ceil(len(payload)/args.length),'payload_sha256':hashlib.sha256(payload.encode()).hexdigest()}))
else:
    chosen=files[args.batch*args.size:(args.batch+1)*args.size]
    print(json.dumps([{'path':f.relative_to(root).as_posix(),'mode':'100644','type':'blob','content':f.read_bytes().decode('utf-8')}for f in chosen],ensure_ascii=True))
