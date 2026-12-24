"""One fixed real TTS call through original avatar inference; always remove credential UID."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import datetime,hashlib,json,subprocess,sys,threading,time,zipfile
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1];PKG='inc.animation.animate.selfuse.validation';ADB='G:/animates/work/android_toolchain/sdk/platform-tools/adb.exe'
def adb(*args,input=None,timeout=60,check=True):
    p=subprocess.run([ADB,'-s','emulator-5554',*map(str,args)],input=input,capture_output=True,timeout=timeout)
    if check and p.returncode:raise RuntimeError('ADB step failed: '+str(args[0]))
    return p.stdout
def main():
    build=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'));probe=json.loads((ROOT/'build/native-speech-probe-latest.json').read_text(encoding='utf-8'));assert build['native_payload'] and build['package']==PKG and probe['target']==PKG
    cfg=json.loads((PROJECT/'work/android_mod/private/aliyun-speech-20261116.json').read_text(encoding='utf-8'));key=cfg['api_key'].encode();out=ROOT/'evidence'/('native-speech-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();frames=out/'frames';frames.mkdir();result={'source_sha256':build['sha256'],'passed':False,'fixed_public_phrase_only':True,'human_microphone':False,'human_hearing':False,'mouth_visual_review':False,'credential_logged':False};requests=[];stop=threading.Event()
    wav=(ROOT/'evidence/android-speech-20261116-122926/bailian-android-fixed.wav').read_bytes();assert wav[:4]==b'RIFF'
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_POST(self):
            payload=json.loads(self.rfile.read(int(self.headers['Content-Length'])));requests.append({'fixed_input':payload.get('input')=='固定取消测试','authorization_absent':not bool(self.headers.get('Authorization'))})
            self.send_response(200);self.send_header('Content-Type','audio/wav');self.send_header('Content-Length',str(len(wav)));self.end_headers();self.wfile.write(wav)
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler);port=server.server_port;threading.Thread(target=server.serve_forever,daemon=True).start()
    def captures():
        counts={}
        while not stop.is_set():
            try:
                raw=adb('exec-out','run-as',PKG,'cat','files/native-speech-phase.json',timeout=10,check=False)
                phase=json.loads(raw).get('phase')
                if phase in ['real_tts_wait','real_playing'] and counts.get(phase,0)<(1 if phase=='real_tts_wait' else 7):
                    data=adb('exec-out','screencap','-p',timeout=10);index=counts.get(phase,0);counts[phase]=index+1
                    if data.startswith(b'\x89PNG'):(frames/(phase+'-'+str(index)+'.png')).write_bytes(data)
            except Exception:pass
            stop.wait(.15)
    capture=None
    try:
        installed=adb('shell','pm','path',PKG,check=False).decode().strip().removeprefix('package:')
        if not installed:
            print(json.dumps({'phase':'reinstalling_disposable_native_app','evidence':str(out)}),flush=True);assert b'Success' in adb('install','--no-incremental','-r',build['apk'],timeout=600);installed=adb('shell','pm','path',PKG).decode().strip().removeprefix('package:');result['disposable_app_reinstalled']=True
            adb('shell','run-as',PKG,'mkdir','-p','files')
        assert adb('shell','sha256sum',installed).decode().split()[0]==build['sha256']
        with zipfile.ZipFile(probe['apk']) as z:assert all(key not in z.read(n) for n in z.namelist())
        adb('install','--no-incremental','-r',probe['apk'],timeout=120);adb('reverse','tcp:'+str(port),'tcp:'+str(port));adb('shell','am','force-stop',PKG);adb('exec-in','run-as',PKG,'tee','files/speech-private.json',input=json.dumps(cfg).encode())
        capture=threading.Thread(target=captures,daemon=True);capture.start();print(json.dumps({'phase':'running_fixed_real_TTS_with_original_native_pipeline','evidence':str(out)}),flush=True)
        raw=adb('shell','am','instrument','-w','-r','-e','fixture_base','http://127.0.0.1:'+str(port)+'/v1',probe['package']+'/local.animates.originalui.tests.NativeSpeechInstrumentation',timeout=300);assert key not in raw;(out/'instrumentation.txt').write_bytes(raw)
        pid=adb('shell','pidof',PKG,check=False).decode().strip()
        if pid.isdigit():
            flow=adb('logcat','-d','--pid='+pid,'-s','SelfUseVoiceFlow:I');assert key not in flow;(out/'flow-timing.txt').write_bytes(flow)
        runtime=json.loads(adb('exec-out','run-as',PKG,'cat','files/native-speech-instrumentation.json'));assert key not in json.dumps(runtime).encode();result['runtime']=runtime;result['cancel_fixture_requests']=requests;result['passed']=runtime['passed'] and len(requests)==1 and all(r['fixed_input'] and r['authorization_absent'] for r in requests)
    except Exception as e:result['host_failure_class']=type(e).__name__
    finally:
        stop.set()
        if capture:capture.join(12)
        server.shutdown();server.server_close();adb('reverse','--remove','tcp:'+str(port),check=False)
        for package in [PKG,probe['package']]:
            try:adb('uninstall',package,check=False)
            except Exception as e:result.setdefault('cleanup_errors',[]).append(type(e).__name__)
        for package,label in [(PKG,'validation_removed'),(probe['package'],'probe_removed')]:
            try:result[label]=('package:'+package) not in adb('shell','pm','list','packages',package).decode().splitlines()
            except Exception:result[label]=False
        assert key not in json.dumps(result).encode();(out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'passed':result['passed'],'evidence':str(out),'validation_removed':result['validation_removed'],'failure_class':result.get('host_failure_class')}),flush=True);assert result['passed'] and result['validation_removed'] and result['probe_removed']
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
