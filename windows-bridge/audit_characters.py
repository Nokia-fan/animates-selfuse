"""Read-only Unity bundle inventory; use the audit Python, not bridge venv."""
from pathlib import Path
import hashlib
import json
import sys
sys.path.insert(0,'G:/animates/work/audit-python-lib')
import UnityPy

root=Path(__file__).resolve().parent.parent
local=root/'work/mod_workspace/Animates_Data/StreamingAssets/aa/StandaloneWindows64'
files=sorted([*local.glob('*.bundle'),*(root/'bundles').glob('*.bundle')])
inventory=[]; serialized=set(); config=None
for p in files:
    env=UnityPy.load(str(p)); item={'file':str(p.relative_to(root)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'containers':list(env.container),'serialized':[],'dependencies':[],'platforms':[]}
    def walk(f):
        if getattr(f,'target_platform',None) is not None and hasattr(f,'externals'):
            item['platforms'].append(int(f.target_platform));item['serialized'].append(f.name);serialized.add(f.name.lower())
            item['dependencies'].extend(x.name for x in f.externals)
        for child in (getattr(f,'files',{}) or {}).values():walk(child)
    for f in env.files.values():walk(f)
    if p.name.startswith('defaultlocal'):
        ptr=env.container['Assets/Configs/CharactersBuildConfig.asset']
        if ptr:config=ptr.read_typetree()
    inventory.append(item)
for item in inventory:
    item['missing_dependencies']=[name for name in set(item['dependencies']) if name.lower() not in serialized and name.lower()!='unity default resources']
scenes=[]
for scene in config['scenes']:
    bundle=next((x for x in inventory if scene['scenePath'] in x['containers']),None)
    scenes.append({'scene':scene['id'],'scene_path':scene['scenePath'],'asset_guid':scene['sceneRef']['m_AssetGUID'],'scene_bundle':bundle['file'] if bundle else None,'platforms':bundle['platforms'] if bundle else [],'missing_scene_dependencies':bundle['missing_dependencies'] if bundle else []})
out=root/'outputs/20261113/character-recovery';out.mkdir(parents=True,exist_ok=True)
(out/'inventory.json').write_text(json.dumps({'scene_count':len(scenes),'scenes':scenes,'bundles':inventory},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'count':len(scenes),'scenes':scenes,'missing_dependencies':{x['file']:x['missing_dependencies'] for x in inventory if x['missing_dependencies']}},ensure_ascii=False,indent=2))
