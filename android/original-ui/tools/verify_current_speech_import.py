"""Existing synthetic encrypted profiles -> actual Application speech import; no network calls."""
from pathlib import Path
import datetime,json,subprocess,time
ROOT=Path(__file__).resolve().parents[1];ADB='G:/animates/work/android_toolchain/sdk/platform-tools/adb.exe';PKG='inc.animation.animate.selfuse.validation'
def command(*args,input=None,check=True):
    p=subprocess.run([ADB,'-s','emulator-5554',*map(str,args)],input=input,capture_output=True,timeout=120)
    if check and p.returncode:raise RuntimeError('ADB step failed')
    return p
def adb(*args,**kw):return command(*args,**kw).stdout
def main():
    source=json.loads((ROOT/'outputs/20261116-193948/build.json').read_text(encoding='utf-8'));probe=json.loads((ROOT/'build/speech-import-probe-latest.json').read_text());assert source['package']==probe['target']==PKG
    out=ROOT/'evidence'/('speech-import-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();result={'source_sha256':source['sha256'],'synthetic_only':True,'provider_calls':0,'passed':False}
    try:
        assert source['version_code']==697440 and not source['native_payload'],'Pinned synthetic-only client fixture'
        adb('install','--no-incremental','-r',source['apk']);adb('install','--no-incremental','-r',probe['apk']);component=probe['package']+'/local.animates.originalui.tests.SpeechImportInstrumentation'
        adb('shell','am','instrument','-w','-r','-e','phase','seed',component);seed=json.loads(adb('exec-out','run-as',PKG,'cat','files/speech-import-seed.json'));result['seed']=seed;assert seed['passed']
        cfg={'provider':'aliyun_bailian','api_key':'synthetic-speech-credential','tts':{'base':'wss://dashscope.aliyuncs.com/api-ws/v1/realtime','model':'qwen3-tts-flash-realtime','voice':'Cherry'},'stt':{'base':'wss://dashscope.aliyuncs.com/api-ws/v1/realtime','model':'qwen3-asr-flash-realtime'}}
        adb('shell','am','force-stop',PKG);adb('exec-in','run-as',PKG,'tee','files/speech-private.json',input=json.dumps(cfg).encode());adb('shell','am','start','-W','-n',source['component'],'--es','screen','settings')
        code=command('shell','run-as',PKG,'test','-e','files/speech-private.json',check=False).returncode;assert code in [0,1];first=code==1;result['first_Application_import_completed']=first
        adb('shell','am','force-stop',PKG);adb('shell','am','instrument','-w','-r','-e','phase','inspect','-e','first_launch_import_succeeded','true' if first else 'false',component);inspection=json.loads(adb('exec-out','run-as',PKG,'cat','files/speech-import-inspect.json'));result['inspection']=inspection;result['passed']=first and inspection['passed']
    except Exception as e:result['failure_class']=type(e).__name__
    finally:
        adb('uninstall',PKG,check=False);adb('uninstall',probe['package'],check=False);result['validation_removed']=not adb('shell','pm','path',PKG,check=False).strip();result['probe_removed']=not adb('shell','pm','path',probe['package'],check=False).strip();(out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'passed':result['passed'],'evidence':str(out),'failure_class':result.get('failure_class')}));assert result['passed']
if __name__=='__main__':main()
