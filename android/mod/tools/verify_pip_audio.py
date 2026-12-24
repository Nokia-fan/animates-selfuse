"""Fixed synthesized WAV through actual native/AudioTrack in system PiP. Not real TTS."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json,threading,sys
import verify_usability as u
REQUESTS=[]
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def do_POST(self):
        p=json.loads(self.rfile.read(int(self.headers['Content-Length'])));REQUESTS.append({'path':self.path,'model':p['model'],'dummy_key_expected':self.headers.get('Authorization')=='Bearer dummy-voice-tts'});self.send_response(200);self.send_header('Content-Type','audio/wav');self.end_headers();self.wfile.write((u.ROOT/'fixtures/speech-test.wav').read_bytes())
def main():
    server=ThreadingHTTPServer(('127.0.0.1',18767),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();u.qa.adb('reverse','tcp:18767','tcp:18767')
    try:
        result=u.instrumentation('pipaudio');assert len(REQUESTS)==2 and all(x['dummy_key_expected'] for x in REQUESTS)
        report={'passed':True,'source_release_sha256':u.qa.META['source_release']['sha256'],'real_tts_provider_used':False,'human_hearing_verified':False,'requests':REQUESTS,'runtime':result};(u.OUT/'pip-audio.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'passed':True,'synthetic_tts_requests':2}))
    finally:server.shutdown();u.qa.adb('reverse','--remove','tcp:18767',check=False)
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
