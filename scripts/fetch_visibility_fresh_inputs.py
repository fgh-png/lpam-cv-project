"""Fetch the frozen five public pairs and verify every input byte hash."""
from pathlib import Path
import hashlib,json,urllib.request,zipfile,subprocess,shutil
root=Path(__file__).resolve().parents[1]
m=json.loads((root/'analysis/visibility_fresh_input_manifest_frozen.json').read_text())
raw=root/'third_party/visibility_fresh';raw.mkdir(parents=True,exist_ok=True)
for row in m['selected']:
    archive=raw/f"{row['source']}.zip"
    if not archive.exists():
        url=f"https://web.cecs.pdx.edu/~fliu/project/stitch/{row['source']}.zip"
        temporary=archive.with_suffix('.download')
        curl=shutil.which('curl.exe')or shutil.which('curl')
        if curl:
            subprocess.run([curl,'--fail','--location','--retry','2','--retry-all-errors','--connect-timeout','15','--max-time','120','--output',str(temporary),url],check=True)
        else:
            with urllib.request.urlopen(url,timeout=60)as response:temporary.write_bytes(response.read())
        assert zipfile.is_zipfile(temporary),'Download is not a complete ZIP'
        temporary.replace(archive)
    with zipfile.ZipFile(archive)as z:
        for relative,meta in zip(row['inputs'],row['images']):
            data=z.read(meta['source_file']);assert hashlib.sha256(data).hexdigest()==meta['sha256'],'Downloaded input differs from freeze'
            dest=root/relative;assert dest.resolve().is_relative_to(root.resolve())
            dest.parent.mkdir(parents=True,exist_ok=True)
            if dest.exists():assert hashlib.sha256(dest.read_bytes()).hexdigest()==meta['sha256'],'Existing input differs from freeze'
            else:dest.write_bytes(data)
    print('Verified frozen inputs',row['source'])
