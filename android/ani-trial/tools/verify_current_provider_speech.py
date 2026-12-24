"""Actual Android app UID speech verification; private stdin import and mandatory cleanup."""
from pathlib import Path
import datetime,hashlib,json,subprocess,sys,zipfile
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1];PKG='inc.animation.animate.selfuse.validation';ADB='G:/animates/work/android_toolchain/sdk/platform-tools/adb.exe'
def adb(*args,input=None,check=True,timeout=60):
    p=subprocess.run([ADB,'-s','emulator-5554',*map(str,args)],input=input,capture_output=True,timeout=timeout)
    if check and p.returncode:raise RuntimeError('ADB step failed: '+str(args[0]))
    return p.stdout
def main():
    build=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'));probe=json.loads((ROOT/'build/speech-probe-latest.json').read_text(encoding='utf-8'));assert build['native_payload'] and build['package']==PKG and probe['target']==PKG
    source=Path(build['apk']);cfg=json.loads((PROJECT/'work/android_mod/private/aliyun-speech-20261116.json').read_text(encoding='utf-8'));key=cfg['api_key'].encode();out=ROOT/'evidence'/('core-provider-speech-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();report={'source_apk_sha256':build['sha256'],'passed':False,'actual_app_UID':True,'key_logged':False,'fixed_synthetic_phrase_only':True,'human_microphone':False,'human_hearing':False,'original_native_inference':False}
    try:
        with zipfile.ZipFile(source) as z:assert all(key not in z.read(n) for n in z.namelist()) and not any('/private/' in n or n.endswith('.p12') for n in z.namelist())
        installed=adb('shell','pm','path',PKG).decode().strip().removeprefix('package:');assert adb('shell','sha256sum',installed).decode().split()[0]==build['sha256'];assert b'Success' in adb('install','--no-incremental','-r',probe['apk'],timeout=120)
        adb('shell','run-as',PKG,'mkdir','-p','files');adb('exec-in','run-as',PKG,'tee','files/speech-private.json',input=json.dumps(cfg,ensure_ascii=False).encode());pid=adb('shell','pidof',PKG,check=False).decode().strip();assert not pid or pid.isdigit();
        if pid:adb('shell','run-as',PKG,'kill','-9',pid)
        adb('shell','am','force-stop',PKG)
        raw=adb('shell','am','instrument','-w','-r',probe['package']+'/local.animates.originalui.tests.SpeechInstrumentation',timeout=300)
        # Instrumentation only emits fixed text and safe category fields; still check the secret.
        assert key not in raw
        (out/'instrumentation.txt').write_bytes(raw);runtime=json.loads(adb('exec-out','run-as',PKG,'cat','files/speech-instrumentation.json'));report['runtime']=runtime;report['passed']=runtime['passed']
        audio=adb('exec-out','run-as',PKG,'cat','files/bailian-fixed-speech.wav',check=False)
        if audio.startswith(b'RIFF') and len(audio)<12*1024*1024:(out/'bailian-android-fixed.wav').write_bytes(audio);report['wav_sha256']=hashlib.sha256(audio).hexdigest()
        report['secret_not_embedded']=True
    except Exception as exc:report['host_failure_class']=type(exc).__name__
    finally:
        for package in [PKG,probe['package']]:
            try:adb('uninstall',package,check=False)
            except Exception as e:report.setdefault('cleanup_errors',[]).append(type(e).__name__)
        for package,label in [(PKG,'validation_removed'),(probe['package'],'probe_removed')]:
            try:report[label]=('package:'+package) not in [s.strip() for s in adb('shell','pm','list','packages',package,timeout=15).decode().splitlines()]
            except Exception:report[label]=False
        assert key not in json.dumps(report,ensure_ascii=False).encode();(out/'results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'passed':report['passed'],'evidence':str(out),'validation_removed':report['validation_removed'],'failure_class':report.get('host_failure_class')}),flush=True);assert report['passed'] and report['validation_removed'] and report['probe_removed']
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
