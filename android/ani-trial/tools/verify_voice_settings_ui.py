"""Original settings navigation -> independent speech protocols, no provider calls."""
from pathlib import Path
import datetime,json,re,subprocess,time,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];PKG='inc.animation.animate.selfuse.validation';ADB='G:/animates/work/android_toolchain/sdk/platform-tools/adb.exe'
def adb(*args):
    p=subprocess.run([ADB,'-s','emulator-5554',*map(str,args)],capture_output=True,timeout=60);assert not p.returncode,'ADB step failed';return p.stdout
def tree():
    p='/sdcard/voice-settings-qa-'+str(time.monotonic_ns())+'.xml'
    try:adb('shell','uiautomator','dump',p);return ET.fromstring(adb('exec-out','cat',p))
    finally:adb('shell','rm','-f',p)
def tap(n):
    b=list(map(int,re.findall(r'\d+',n.get('bounds'))));assert b[2]>b[0] and b[3]>b[1];adb('shell','input','tap',(b[0]+b[2])//2,(b[1]+b[3])//2)
def find(t,key,value):return next(n for n in t.iter('node') if n.get(key)==value)
def seek(key,value):
    for _ in range(9):
        t=tree();found=[n for n in t.iter('node') if n.get(key)==value]
        if found:return t,found[0]
        adb('shell','input','swipe',450,1280,450,420,380)
    raise AssertionError('UI control unreachable: '+value)
def main():
    # Freeze source identity; a native build may finish independently on the host.
    build=json.loads((ROOT/'outputs/20261116-130949/build.json').read_text(encoding='utf-8'));out=ROOT/'evidence'/('voice-settings-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();checks=[];result={'source_sha256':build['sha256'],'passed':False,'real_provider_calls':0,'synthetic_configuration_only':True,'checks':checks}
    def save():(out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    def check(v,name):checks.append({'name':name,'passed':bool(v)});save();assert v,name
    def snap(name,t):(out/(name+'.xml')).write_bytes(ET.tostring(t,encoding='utf-8'));(out/(name+'.png')).write_bytes(adb('exec-out','screencap','-p'))
    try:
        path=adb('shell','pm','path',PKG).decode().strip().removeprefix('package:');check(adb('shell','sha256sum',path).decode().split()[0]==build['sha256'],'installed_APK_matches_frozen_source')
        adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',build['component'],'--es','screen','conversation');t=tree();tap(next(n for n in t.iter('node') if n.get('bounds')=='[21,51][93,123]' and n.get('clickable')=='true'))
        t,n=seek('text','聊天模型 API');tap(n);t=tree();check(find(t,'content-desc','llm-key').get('password')=='true','chat_key_field_is_masked');snap('chat-api',t);tap(find(t,'resource-id','android:id/button2'))
        t,n=seek('text','语音 TTS / STT API');tap(n);t=tree();check(find(t,'content-desc','tts-enabled').get('checked')=='false','fresh_TTS_remains_opt_in');tap(find(t,'content-desc','tts-protocol'));t=tree();tap(find(t,'text','百炼 Qwen 实时 WebSocket'));t=tree();check(find(t,'content-desc','tts-model').get('text')=='qwen3-tts-flash-realtime','TTS_protocol_selection_fills_explicit_model');tap(find(t,'content-desc','tts-enabled'));t=tree();snap('tts-realtime',t)
        t,n=seek('content-desc','stt-enabled');tap(n);t,n=seek('content-desc','stt-protocol');tap(n);t=tree();tap(find(t,'text','百炼 Qwen 实时 WebSocket'));t,n=seek('content-desc','stt-model');check(n.get('text')=='qwen3-asr-flash-realtime','STT_has_independent_realtime_protocol')
        t,n=seek('content-desc','voice-auto');check(n.get('checked')=='false','protocol_selection_does_not_enable_auto_speech');snap('stt-realtime',t);tap(find(t,'resource-id','android:id/button1'))
        raw=adb('exec-out','run-as',PKG,'cat','shared_prefs/selfuse_voice.xml');prefs={n.get('name'):n.text or '' for n in ET.fromstring(raw)};cfg=json.loads(prefs['current'])
        check(cfg['tts']['protocol']==cfg['stt']['protocol']=='bailian-realtime' and cfg['tts']['sampleRate']==24000 and cfg['stt']['sampleRate']==16000 and cfg['tts']['format']==cfg['stt']['format']=='pcm','both_protocols_persist_correct_PCM_contract')
        check(not cfg['autoSpeak'],'saved_config_keeps_auto_speech_off');check(all(not v for k,v in prefs.items() if k.startswith('secret_')),'speech_profiles_do_not_borrow_chat_credential');result['passed']=True
    except Exception as e:result['error']=type(e).__name__+': '+str(e)[:250]
    save();print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')},ensure_ascii=False));assert result['passed']
if __name__=='__main__':main()
