"""Read-only running bridge, public settings and protected file verification."""
import datetime
import hashlib
import json
from pathlib import Path
import urllib.request

WORK=Path(__file__).resolve().parent


def main():
    def get(path):
        with urllib.request.urlopen('http://127.0.0.1:18081'+path,timeout=5) as response:return json.load(response)
    health=get('/health');public=get('/api/local/config')
    backup=Path((WORK/'native_runtime/bailian-backup-path.txt').read_text(encoding='utf-8'))
    before=json.loads((backup/'bridge_config.private-backup.json').read_text(encoding='utf-8-sig'))
    after=json.loads((WORK/'bridge_config.json').read_text(encoding='utf-8-sig'))
    unchanged=all(after.get(k)==v for k,v in before.items() if not k.startswith(('tts_','stt_')))
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    source=WORK/'native-settings/local-settings.js';deployed=WORK/'mod_workspace/WebUI/local-settings/local-settings.js'
    html=(WORK/'mod_workspace/WebUI/src/renderer/settings/index.html').read_text(encoding='utf-8')
    helper=sha(WORK/'mod_workspace/Animates_Data/Managed/Animates.LocalWindows.dll')
    assembly=sha(WORK/'mod_workspace/Animates_Data/Managed/Assembly-CSharp.dll')
    result={'checked_at':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec='seconds'),
        'pid':health['pid'],'connected_clients':health['connected_clients'],'diagnostics_version':health['diagnostics_version'],
        'voice':{k:public[k] for k in ('tts_enabled','tts_provider','tts_model','tts_voice','tts_rate','tts_fallback_windows','tts_key_configured',
            'stt_enabled','stt_provider','stt_model','stt_local_preview','stt_key_configured')},
        'llm_and_other_configuration_unchanged':unchanged,
        'settings_source_deployed_equal':source.read_bytes()==deployed.read_bytes(),
        'settings_sha256':sha(source),'settings_cache_correct':('local-settings.js?v='+sha(source)[:12]) in html,
        'native_helper_sha256':helper,'assembly_csharp_sha256':assembly,
        'native_binaries_unchanged':helper=='a94ede3772bf814639ea5d096e3bf3f493f2d3924ad0761d52db25270e2a1ef7' and assembly=='18bb1e2b48b1a1f51ba50871f0c03a264ea4beb322f72ea28bd2bb81574f08e5',
        'real_human_microphone_and_listening_acceptance':False,'android_modified':False}
    result['passed']=bool(health['service']=='animates-local-bridge' and health['connected_clients']>0
        and public['tts_provider']==public['stt_provider']=='bailian' and public['tts_enabled'] and public['stt_enabled']
        and public['tts_key_configured'] and public['stt_key_configured'] and unchanged and result['settings_source_deployed_equal']
        and result['settings_cache_correct'] and result['native_binaries_unchanged'])
    (WORK/'native_runtime/bailian-deployed-20261116.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))


if __name__=='__main__':main()
