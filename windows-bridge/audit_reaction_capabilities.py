from pathlib import Path
import json
import sys
sys.path.insert(0,'G:/animates/work/audit-python-lib')
import UnityPy
root=Path(__file__).resolve().parent.parent
folder=root/'work/mod_workspace/Animates_Data/StreamingAssets/aa/StandaloneWindows64'
rows=[]
for path in sorted(folder.glob('*_scenes_*.bundle')):
    params={};effects=set()
    for obj in UnityPy.load(str(path)).objects:
        if obj.type.name!='MonoBehaviour':continue
        try:data=obj.read_typetree()
        except Exception:continue
        for entry in data.get('animatorBoolParams',[]):params[entry['id']]=entry['boolParamName']
        for entry in data.get('effectsEntries',[]):effects.add(entry['id'])
    rows.append({'character':path.name.split('_')[0],'bool_parameters':params,'effects':sorted(effects),'listening_parameter':next((x for x in ['listening','phone'] if x in params),None),'waiting_parameter':next((x for x in ['thinking','typing'] if x in params),None)})
out=root/'outputs/20261113/character-recovery/animation-capabilities.json'
out.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([{'character':x['character'],'listening':x['listening_parameter'],'waiting':x['waiting_parameter']} for x in rows]))
