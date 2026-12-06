"""Create a project-only upload bundle; never include the parent homework repo."""
from pathlib import Path
import json,shutil,zipfile
root=Path(__file__).resolve().parents[1]
dist=root/'dist';dist.mkdir(exist_ok=True)
archive=dist/'lpam-cv-project.zip'
files=[]
for name in ['README.md','.gitignore','requirements-analysis.txt','source_manifest.json']:
    files.append(root/name)
for folder in ['matlab','scripts','configs','docs','assets']:
    files += [p for p in (root/folder).rglob('*') if p.is_file() and '__pycache__'not in p.parts and p.suffix not in ['.pyc','.log']]
for name in ['protocol_results.json','local_extension_pilot.json','per_pair_metrics.csv',
             'frontend_pair_comparison.csv','精确复现差距诊断.md','研究进展与评价协议.md']:
    p=root/'analysis'/name
    if p.is_file():files.append(p)
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED)as z:
    for p in files:z.write(p,p.relative_to(root).as_posix())
with zipfile.ZipFile(archive)as z:
    bad=[n for n in z.namelist() if n.startswith(('third_party/','results/','papers/','.git/'))]
    assert not bad,bad
    assert all(not n.startswith('LPAM_Project/') for n in z.namelist())
    assert {'README.md','docs/INNOVATION.md','docs/EXPERIMENT_AUDIT.md','assets/patch_pilot.png'}<=set(z.namelist())
print(json.dumps({'archive':str(archive),'files':len(files),'bytes':archive.stat().st_size}))
