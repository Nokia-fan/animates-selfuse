"""Only fixed fixture or disposable validation UI with synthetic data; no user app content."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import base64,hashlib,json,threading,sys
import verify_usability as u
REQUESTS=[]
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_POST(self):
        p=json.loads(self.rfile.read(int(self.headers['Content-Length'])));content=p['messages'][-1]['content'];assert isinstance(content,list) and [x['type'] for x in content]==['text','image_url'];data=content[1]['image_url']['url'];assert data.startswith('data:image/jpeg;base64,');jpeg=base64.b64decode(data.split(',',1)[1],validate=True);assert jpeg.startswith(b'\xff\xd8') and len(jpeg)<=2*1024*1024
        REQUESTS.append({'jpeg_sha256':hashlib.sha256(jpeg).hexdigest(),'bytes':len(jpeg),'path':self.path,'correct_dummy_key':self.headers.get('Authorization')=='Bearer dummy-acceptance-key'})
        self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(json.dumps({'choices':[{'message':{'content':'QA_SCREEN_OK'},'finish_reason':'stop'}]}).encode())
def main():
    server=ThreadingHTTPServer(('127.0.0.1',18768),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();u.qa.adb('reverse','tcp:18768','tcp:18768')
    try:
        u.qa.config(base='http://127.0.0.1:18768/v1',stream=False,contextTurns=0)
        result=u.instrumentation('screen');assert len(REQUESTS)==1 and REQUESTS[0]['correct_dummy_key'];rows=u.database_query("SELECT content FROM messages WHERE character='Yuki'");assert not any('data:image' in r[0] for r in rows)
        report={'passed':True,'source_release_sha256':u.qa.META['source_release']['sha256'],'real_vision_provider_used':False,'only_synthetic_fixture_captured':True,'requests':REQUESTS,'image_bytes_not_in_archive':True,'runtime':result};(u.OUT/'screen-frames.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'passed':True,'requests':1,'evidence':str(u.OUT)},ensure_ascii=False))
    finally:server.shutdown();u.qa.adb('reverse','--remove','tcp:18768',check=False)
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
