import datetime
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import urllib.request

WORK=Path(__file__).resolve().parent


def main():
    def get(path):
        with urllib.request.urlopen('http://127.0.0.1:18081'+path,timeout=5) as response:return json.load(response)
    health=get('/health');cfg=get('/api/local/config')
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    src=WORK/'native-settings/local-settings.js';dst=WORK/'mod_workspace/WebUI/local-settings/local-settings.js'
    html=(WORK/'mod_workspace/WebUI/src/renderer/settings/index.html').read_text(encoding='utf-8')
    old=json.loads((WORK/'native_runtime/speech-flow-config-check-20261116.json').read_text(encoding='utf-8'))
    helper=sha(WORK/'mod_workspace/Animates_Data/Managed/Animates.LocalWindows.dll')
    assembly=sha(WORK/'mod_workspace/Animates_Data/Managed/Assembly-CSharp.dll')
    result={'checked_at':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec='seconds'),
        'pid':health['pid'],'connected_clients':health['connected_clients'],'diagnostics_version':health['diagnostics_version'],
        'config':{k:cfg[k] for k in ('tts_phrase_policy','tts_audio_reserve_ms','tts_playback_buffer_ms','tts_text_wait_ms','tts_provider','stt_provider')},
        'other_settings_unchanged':old['other_settings_unchanged'],'jieba_version':version('jieba'),
        'settings_sha256':sha(src),'source_deployed_equal':src.read_bytes()==dst.read_bytes(),
        'cache_correct':('local-settings.js?v='+sha(src)[:12]) in html,
        'native_helper_sha256':helper,'assembly_csharp_sha256':assembly,
        'native_binaries_unchanged':helper=='a94ede3772bf814639ea5d096e3bf3f493f2d3924ad0761d52db25270e2a1ef7' and assembly=='18bb1e2b48b1a1f51ba50871f0c03a264ea4beb322f72ea28bd2bb81574f08e5',
        'human_listening_acceptance':False,'android_modified':False}
    result['passed']=bool(health['connected_clients'] and result['source_deployed_equal'] and result['cache_correct']
        and result['native_binaries_unchanged'] and old['other_settings_unchanged'] and cfg['tts_phrase_policy']=='hybrid'
        and cfg['tts_audio_reserve_ms']==1200 and cfg['tts_playback_buffer_ms']==900 and version('jieba')=='0.42.1')
    (WORK/'native_runtime/speech-flow-deployed-20261116.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))


if __name__=='__main__':main()
