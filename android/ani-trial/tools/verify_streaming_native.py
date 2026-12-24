"""Delayed loopback Qwen protocol -> real original JNI/AudioTrack; no provider or secrets."""
from pathlib import Path
from websockets.sync.server import serve
import base64,datetime,json,re,struct,subprocess,threading,time,urllib.parse,wave
ROOT=Path(__file__).resolve().parents[1];PKG='inc.animation.animate.selfuse.validation';ADB='G:/animates/work/android_toolchain/sdk/platform-tools/adb.exe'
def adb(*args,timeout=90,check=True):
    r=subprocess.run([ADB,'-s','emulator-5554',*map(str,args)],capture_output=True,timeout=timeout)
    if check and r.returncode:raise RuntimeError('ADB step failed')
    return r.stdout
def main():
    b=json.loads((ROOT/'build/latest.json').read_text());probe=json.loads((ROOT/'build/streaming-probe-latest.json').read_text());assert b['native_payload'] and b['package']==PKG
    out=ROOT/'evidence'/('streaming-native-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();sessions=[];result={'passed':False,'source_sha256':b['sha256'],'provider_calls':0,'native_inference':True}
    with wave.open(str(ROOT/'evidence/android-speech-20261116-122926/bailian-android-fixed.wav'),'rb') as w:
        assert w.getframerate()==24000 and w.getnchannels()==1 and w.getsampwidth()==2;pcm=w.readframes(w.getnframes())
    def handler(ws):
        model=urllib.parse.parse_qs(urllib.parse.urlparse(ws.request.path).query)['model'][0];record={'model':model,'auth_absent':not bool(ws.request.headers.get('Authorization')),'finish_sent':False};sessions.append(record)
        def send(kind,**kw):ws.send(json.dumps({'type':kind,**kw}))
        try:
            send('session.created');assert json.loads(ws.recv())['type']=='session.update';send('session.updated');assert json.loads(ws.recv())['type']=='input_text_buffer.append';assert json.loads(ws.recv())['type']=='input_text_buffer.commit'
            first=9600 if model.startswith('fixture-buffer-') else min(len(pcm)//2//2*2,144000);assert first>=9600
            for offset in range(0,first,9600):send('response.audio.delta',delta=base64.b64encode(pcm[offset:min(first,offset+9600)]).decode());time.sleep(.02)
            record['first_part_bytes']=first
            if model=='fixture-buffer-failure':ws.close();record['deliberate_disconnect']=True;return
            time.sleep(12)
            if model=='fixture-failure':ws.close();record['deliberate_disconnect']=True;return
            for offset in range(first,len(pcm),9600):send('response.audio.delta',delta=base64.b64encode(pcm[offset:offset+9600]).decode());time.sleep(.02)
            send('response.done',response={'status':'completed'});record['finish_sent']=True;assert json.loads(ws.recv())['type']=='session.finish';send('session.finished')
        except Exception:record['connection_closed']=True
    server=serve(handler,'127.0.0.1',0);port=server.socket.getsockname()[1];threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        installed=adb('shell','pm','path',PKG,check=False).decode().strip().removeprefix('package:')
        same=bool(installed) and adb('shell','sha256sum',installed).decode().split()[0]==b['sha256']
        if not same:assert b'Success' in adb('install','--no-incremental','-r',b['apk'],timeout=600)
        result['existing_exact_apk_reused']=same
        adb('install','--no-incremental','-r',probe['apk']);adb('reverse','tcp:'+str(port),'tcp:'+str(port));
        adb('shell','am','force-stop',PKG)
        raw=adb('shell','am','instrument','-w','-e','fixture_base','ws://127.0.0.1:'+str(port)+'/realtime',probe['package']+'/local.animates.originalui.tests.StreamingNativeInstrumentation',timeout=240);(out/'instrumentation.txt').write_bytes(raw);match=re.search(rb'INSTRUMENTATION_RESULT: receipt=(.+)',raw);assert match,'Instrumentation process ended without receipt';receipt=json.loads(match.group(1));result['runtime']=receipt;result['passed']=receipt['passed'] and len(sessions)==7 and all(s['auth_absent'] for s in sessions)
    except Exception as e:result['error']=str(e)[:300]
    finally:
        server.shutdown()
        result['sessions']=sessions
        try:result['progress']=json.loads(adb('exec-out','run-as',PKG,'cat','files/streaming-progress.json'))
        except Exception:pass
        try:adb('reverse','--remove','tcp:'+str(port))
        except Exception:pass
        (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')}),flush=True);assert result['passed']
if __name__=='__main__':main()
