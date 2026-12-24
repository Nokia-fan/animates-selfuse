"""Read-only deployment and original diary route checks; save no record text."""
import datetime
import hashlib
import json
from pathlib import Path
import sqlite3
import urllib.request

WORK=Path(__file__).resolve().parent


def main():
    def get(path):
        with urllib.request.urlopen('http://127.0.0.1:18081'+path,timeout=5) as response:return json.load(response)
    health=get('/health');status=get('/api/local/memory-pipeline?character=local_ani')
    original=get('/api/relay/local_ani/diary/v2?tz=Asia/Ulaanbaatar')
    editor=get('/api/local/entries/diary?character=local_ani')
    with sqlite3.connect('file:'+str(WORK/'local_data/animates.sqlite3').replace('\\','/')+'?mode=ro',uri=True) as db:
        date_counts={}
        for created, in db.execute('SELECT created FROM chat_turns'):
            day=datetime.datetime.fromtimestamp(created,datetime.timezone(datetime.timedelta(hours=8))).date().isoformat()
            date_counts[day]=date_counts.get(day,0)+1
        counts=dict(db.execute('SELECT kind,count(*) FROM entries WHERE deleted=0 GROUP BY kind'))
        jobs=[{'kind':k,'state':s,'attempts':n} for k,s,n in db.execute('SELECT kind,state,attempts FROM chat_jobs')]
        shared=db.execute('SELECT count(*) FROM entries WHERE send_to_api=1 AND deleted=0').fetchone()[0]
        task_overrides=db.execute("SELECT count(*) FROM prompts WHERE enabled=1 AND name IN ('memory_summary','diary_writer')").fetchone()[0]
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    src=WORK/'native-settings/local-settings.js';dst=WORK/'mod_workspace/WebUI/local-settings/local-settings.js'
    html=(WORK/'mod_workspace/WebUI/src/renderer/settings/index.html').read_text(encoding='utf-8')
    diary_ids={r['id'] for r in original['entries']};editor_ids={r['id'] for r in editor['entries']}
    result={'checked_at':datetime.datetime.now().isoformat(timespec='seconds'),
        'bridge_pid':health['pid'],'connected_clients':health['connected_clients'],'diagnostics_version':health['diagnostics_version'],
        'status':status,'production_turn_dates':date_counts,'production_entry_counts':counts,'production_jobs':jobs,
        'production_shared_entries':shared,'enabled_task_prompt_overrides':task_overrides,
        'original_diary_entry_count':len(diary_ids),'editor_diary_entry_count':len(editor_ids),
        'original_and_editor_diary_ids_equal':diary_ids==editor_ids,
        'settings_sha256':sha(src),'settings_source_deployed_equal':src.read_bytes()==dst.read_bytes(),
        'settings_cache_version_correct':('local-settings.js?v='+sha(src)[:12]) in html,
        'native_helper_sha256':sha(WORK/'mod_workspace/Animates_Data/Managed/Animates.LocalWindows.dll'),
        'assembly_csharp_sha256':sha(WORK/'mod_workspace/Animates_Data/Managed/Assembly-CSharp.dll'),
        'manual_native_settings_visible_acceptance':False}
    result['verified']=bool(health['connected_clients']>0 and status['policy']['memory_enabled'] and status['policy']['diary_enabled']
        and result['settings_source_deployed_equal'] and result['settings_cache_version_correct']
        and result['original_and_editor_diary_ids_equal'] and len(diary_ids)>0
        and any(j['kind']=='diary' and j['state']=='done' for j in jobs))
    path=WORK/'native_runtime/memory-deployed-20261115.json'
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))


if __name__=='__main__':main()
