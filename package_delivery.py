"""Package final research deliverables without dependency caches or private build files."""
from pathlib import Path
import hashlib,json,zipfile

R=Path(__file__).resolve().parent
skip={'build','__pycache__','.pytest_cache','.ipynb_checkpoints','.venv','.codex-finalizer','.git','.python-deps','node_modules'}
def include(p):
    parts=p.relative_to(R).parts
    return not any(x in skip or x.startswith('.chart-data-') for x in parts) and p.name.lower()!='desktop.ini' and not p.name.startswith('~$')

files=sorted(p for p in R.rglob('*') if p.is_file() and include(p))
manifest={str(p.relative_to(R)).replace('\\','/'):hashlib.file_digest(p.open('rb'),'sha256').hexdigest() for p in files if p.name!='DELIVERY_MANIFEST.json'}
(R/'DELIVERY_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
files=sorted(p for p in R.rglob('*') if p.is_file() and include(p))
metadata=json.loads((R/'submission_metadata.json').read_text(encoding='utf-8'))
archive=R.parent/metadata['archive_name']
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files: z.write(p,Path(R.name)/p.relative_to(R))
with zipfile.ZipFile(archive) as z:
    error=z.testzip()
    if error: raise RuntimeError('ZIP CRC failed: '+error)
print(json.dumps({'archive_name':archive.name,'files':len(files),'bytes':archive.stat().st_size,'crc_check':'passed'},indent=2))
