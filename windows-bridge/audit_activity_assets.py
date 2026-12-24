"""Read-only shipped animator parameter/state/clip inventory, no user data."""
import datetime
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'work/audit-python-lib'))
import UnityPy


def main():
    rows=[]
    for path in sorted((ROOT/'work/mod_workspace/Animates_Data/StreamingAssets/aa/StandaloneWindows64').glob('*_scenes_*.bundle')):
        env=UnityPy.load(str(path));data=[];clips=[]
        for obj in env.objects:
            if obj.type.name=='AnimationClip':
                name=obj.read().m_Name
                if any(w in name.lower() for w in ('think','listen','idle','phone','confus','typing')):clips.append(name)
            if obj.type.name=='MonoBehaviour':
                try:tree=obj.read_typetree()
                except Exception:continue
                if 'animatorBoolParams' in tree:
                    data.append({'parameters':tree['animatorBoolParams'],'states':tree.get('animatorStateEntries',[])})
        rows.append({'bundle':path.name,'states_data':data,'relevant_clips':sorted(set(clips))})
    stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
    folder=ROOT/'work'/('voice-ui-audit-'+stamp);folder.mkdir()
    (folder/'activity-assets.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (ROOT/'work/native_runtime/voice-ui-audit-path.txt').write_text(str(folder),encoding='utf-8')
    print(json.dumps({'evidence':str(folder/'activity-assets.json'),'characters':[{'bundle':r['bundle'],'parameters':[[p['id'] for p in d['parameters']] for d in r['states_data']],'states':[[p['id'] for p in d['states']] for d in r['states_data']],'clips':r['relevant_clips']} for r in rows]},ensure_ascii=False))


if __name__=='__main__':main()
