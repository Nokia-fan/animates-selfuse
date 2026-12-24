"""Execute real candidate speech clients against a local synthetic HTTP service.

The fixed WAV was synthesized locally for a test fixture, not obtained from a TTS API.
No user audio, credentials or actual model service is used.
"""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import datetime,email.parser,email.policy,hashlib,io,json,os,shlex,subprocess,sys,threading,wave
ROOT=Path(__file__).resolve().parents[1];TC=ROOT.parent/'android_toolchain';ADB=Path('G:/LDPlayer14/adb.exe');PORT=18766;REQUESTS=[]
SOURCE='''import local.animates.selfuse.*;
import java.io.*;
import org.json.*;
public class SpeechApiAudit {
 public static void main(String[] args) throws Exception {
  JSONArray cases=new JSONArray();VoiceConfig.Endpoint t=new VoiceConfig.Endpoint();t.enabled=true;t.base=args[0];t.model="fixture-tts";t.key="dummy-tts-test-key";t.voice="fixture";
  SpeechApi.Audio a=new SpeechApi().synthesize(t,"synthetic speech fixture");cases.put(new JSONObject().put("case","tts_wav").put("rate",a.sampleRate).put("channels",a.channels).put("bytes",a.pcm16.length).put("mono24k_bytes",a.mono24kPcm16().length));
  t.format="pcm";a=new SpeechApi().synthesize(t,"synthetic pcm fixture");cases.put(new JSONObject().put("case","tts_pcm").put("rate",a.sampleRate).put("bytes",a.pcm16.length));
  t.format="wav";t.model="bad_wav";boolean rejected=false;try{new SpeechApi().synthesize(t,"synthetic malformed audio");}catch(Exception e){rejected=true;}cases.put(new JSONObject().put("case","invalid_wav_rejected").put("passed",rejected));
  t.model="http_401";rejected=false;try{new SpeechApi().synthesize(t,"synthetic auth error");}catch(Exception e){rejected=e.getMessage().contains("401")&&!e.getMessage().contains(t.key);}cases.put(new JSONObject().put("case","http401_and_error_redaction").put("passed",rejected));
  t.model="fixture-tts";SpeechApi cancelled=new SpeechApi();cancelled.cancel();rejected=false;try{cancelled.synthesize(t,"cancelled");}catch(Exception e){rejected=true;}cases.put(new JSONObject().put("case","cancel_before_network").put("passed",rejected));
  t.base="http://example.invalid/v1";rejected=false;try{new SpeechApi().synthesize(t,"invalid insecure remote");}catch(Exception e){rejected=true;}cases.put(new JSONObject().put("case","remote_plain_http_rejected").put("passed",rejected));
  VoiceConfig.Endpoint s=new VoiceConfig.Endpoint();s.enabled=true;s.base=args[0];s.model="fixture-stt";s.key="dummy-stt-test-key";String text=new SpeechApi().transcribe(s,new File(args[1]));cases.put(new JSONObject().put("case","stt_multipart").put("text",text));System.out.println(cases.toString());
 }
}'''
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_POST(self):
        body=self.rfile.read(int(self.headers['Content-Length']))
        if self.path.endswith('/audio/speech'):
            data=json.loads(body);REQUESTS.append({'kind':'tts','model':data['model'],'voice':data['voice'],'response_format':data['response_format'],'authorization_expected':self.headers.get('Authorization')=='Bearer dummy-tts-test-key'})
            if data['model']=='http_401':self.send_response(401);self.end_headers();return
            response=b'{"error":"synthetic not audio"}' if data['model']=='bad_wav' else PCM if data['response_format']=='pcm' else WAV
            self.send_response(200);self.send_header('Content-Type','application/json' if data['model']=='bad_wav' else 'audio/wav');self.end_headers();self.wfile.write(response)
        elif self.path.endswith('/audio/transcriptions'):
            message=email.parser.BytesParser(policy=email.policy.default).parsebytes(('Content-Type: '+self.headers['Content-Type']+'\r\nMIME-Version: 1.0\r\n\r\n').encode()+body);parts={p.get_param('name',header='content-disposition'):p.get_payload(decode=True) for p in message.iter_parts()}
            REQUESTS.append({'kind':'stt','model':parts['model'].decode(),'language':parts['language'].decode(),'format':parts['response_format'].decode(),'wav_sha256':hashlib.sha256(parts['file']).hexdigest(),'authorization_expected':self.headers.get('Authorization')=='Bearer dummy-stt-test-key'})
            self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(json.dumps({'text':'合成识别测试结果'},ensure_ascii=False).encode())
        else:self.send_response(404);self.end_headers()
def main():
    global WAV,PCM
    meta=json.loads((ROOT/'build/validation-latest.json').read_text(encoding='utf-8'));build=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'));assert meta['source_release']['sha256']==build['sha256'] and meta['all_dex_identical_to_release']
    out=Path(meta['output']);probe=out/'speech-api-probe';probe.mkdir(exist_ok=True);classes=probe/'classes';classes.mkdir(exist_ok=True);dex=probe/'dex';dex.mkdir(exist_ok=True)
    WAV=(ROOT/'fixtures/speech-test.wav').read_bytes()
    with wave.open(io.BytesIO(WAV),'rb') as w:assert w.getnchannels()==1 and w.getsampwidth()==2 and w.getframerate()==24000;PCM=w.readframes(w.getnframes())
    source=probe/'SpeechApiAudit.java';source.write_text(SOURCE,encoding='utf-8');env=os.environ.copy();env.update(TEMP=str(ROOT.parent/'download_tmp/android_toolchain'),TMP=str(ROOT.parent/'download_tmp/android_toolchain'))
    def run(cmd,timeout=150):
        p=subprocess.run(list(map(str,cmd)),env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
        if p.returncode:raise RuntimeError(p.stderr.decode('utf-8',errors='replace')[:1800])
        return p.stdout
    def adb(*args):return run([ADB,'-s','emulator-5554',*args])
    java=TC/'jdk/bin/java.exe';jar=TC/'sdk/platforms/android-36/android.jar';run([TC/'jdk/bin/javac.exe','-encoding','UTF-8','--release','11','-cp',str(jar)+os.pathsep+str(ROOT/'build/java-classes'),'-d',classes,source]);run([java,'-Djava.io.tmpdir='+env['TEMP'],'-cp',TC/'sdk/build-tools/36.1.0/lib/d8.jar','com.android.tools.r8.D8','--min-api','30','--lib',jar,'--output',dex,*classes.glob('*.class')])
    installed=adb('shell','pm','path',meta['package']).decode().strip().split(':',1)[1];assert adb('shell','sha256sum',installed).decode().split()[0]==meta['sha256']
    server=ThreadingHTTPServer(('127.0.0.1',PORT),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();remote='/data/local/tmp/animates-speech-api-probe.dex';audio='/data/local/tmp/animates-speech-api-fixture.wav'
    try:
        adb('push',dex/'classes.dex',remote);adb('push',ROOT/'fixtures/speech-test.wav',audio);adb('reverse',f'tcp:{PORT}',f'tcp:{PORT}');raw=adb('shell','CLASSPATH='+shlex.quote(installed+':'+remote)+' app_process /data/local/tmp SpeechApiAudit '+shlex.quote(f'http://127.0.0.1:{PORT}/v1')+' '+shlex.quote(audio)).decode('utf-8',errors='replace');cases=json.loads(next(s for s in raw.splitlines() if s.startswith('[{')))
        assert all(x.get('passed',True) for x in cases);assert len(REQUESTS)==5 and all(x['authorization_expected'] for x in REQUESTS);assert REQUESTS[-1]['wav_sha256']==hashlib.sha256(WAV).hexdigest();assert cases[-1]['text']=='合成识别测试结果';assert cases[0]['bytes']==len(PCM)==cases[0]['mono24k_bytes']==cases[1]['bytes']
        result={'time':datetime.datetime.now().isoformat(),'source_release_sha256':build['sha256'],'same_dex_validation':True,'real_voice_services_used':False,'actual_user_audio_used':False,'fixture':'Locally synthesized Windows sample returned by a synthetic API; production does not depend on Windows','cases':cases,'requests':REQUESTS,'passed':True};(out/'speech-api-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'evidence':str(out),'passed':True,'cases':len(cases),'synthetic_requests':len(REQUESTS)},ensure_ascii=False))
    finally:
        server.shutdown()
        try:adb('reverse','--remove',f'tcp:{PORT}');adb('shell','rm','-f',remote,audio)
        except Exception:pass
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
