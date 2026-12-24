"""Copy only catalog-matched downloaded bundles into the modified app."""
from pathlib import Path
import hashlib
import json
import shutil
root=Path(__file__).resolve().parent.parent
target=root/'work/mod_workspace/Animates_Data/StreamingAssets/aa/StandaloneWindows64'
catalog=(target.parent/'catalog.bin').read_bytes()
records=[]
for source in sorted((root/'bundles').glob('*.bundle')):
    if source.name.encode() not in catalog:raise SystemExit('Not registered in original catalog: '+source.name)
    dest=target/source.name
    digest=hashlib.sha256(source.read_bytes()).hexdigest()
    if dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest()!=digest:raise SystemExit('Existing file differs; no overwrite: '+dest.name)
    if not dest.exists():shutil.copy2(source,dest)
    if hashlib.sha256(dest.read_bytes()).hexdigest()!=digest:raise SystemExit('Copy mismatch')
    records.append({'file':source.name,'bytes':dest.stat().st_size,'sha256':digest})
out=root/'outputs/20261113/character-recovery';out.mkdir(parents=True,exist_ok=True)
(out/'staged-bundles.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
print('Staged '+str(len(records))+' original-catalog bundles, hashes match; original files preserved.')
