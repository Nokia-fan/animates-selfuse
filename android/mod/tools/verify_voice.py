"""Synthetic speech fixture plus actual native inference and AudioTrack acceptance."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import hashlib,json,threading,sys
import verify_usability as u
REQUESTS=[]
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def do_POST(self):
        data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        REQUESTS.append({'path':self.path,'model':data['model'],'authorization_expected':self.headers.get('Authorization')=='Bearer dummy-voice-tts'})
        self.send_response(200);self.send_header('Content-Type','audio/wav');self.end_headers();self.wfile.write((u.ROOT/'fixtures/speech-test.wav').read_bytes())
def main():
    assert u.PKG=='inc.animation.animate.selfuse.validation'
    u.qa.adb('shell','am','force-stop',u.PKG);u.qa.adb('shell','run-as',u.PKG,'rm','-f','shared_prefs/selfuse_voice.xml')
    server=ThreadingHTTPServer(('127.0.0.1',18767),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();u.qa.adb('reverse','tcp:18767','tcp:18767')
    try:
        first=u.instrumentation('voice');assert len(REQUESTS)==2 and all(r['authorization_expected'] and r['model']=='ui-fixture-tts' and r['path']=='/v1/audio/speech' for r in REQUESTS)
        second=u.instrumentation('voicepersist');assert len(REQUESTS)==2
        result={'passed':True,'source_release_sha256':u.qa.META['source_release']['sha256'],'real_voice_provider_used':False,'human_hearing_verified':False,'actual_user_audio_used':False,'configuration_save_and_disabled_services_made_no_requests':True,'synthetic_requests':REQUESTS,'voice':first,'new_process_configuration':second}
        (u.OUT/'voice-acceptance.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'passed':True,'synthetic_requests':len(REQUESTS),'evidence':str(u.OUT)},ensure_ascii=False))
    finally:server.shutdown();u.qa.adb('reverse','--remove','tcp:18767',check=False)
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
