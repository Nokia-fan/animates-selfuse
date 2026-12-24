from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import argparse,datetime,json,re,subprocess,threading
ROOT=Path(__file__).resolve().parents[1];PKG='inc.animation.animate.selfuse.validation';ADB='G:/animates/work/android_toolchain/sdk/platform-tools/adb.exe'
def adb(*args,input=None,timeout=90,check=True):
    r=subprocess.run([ADB,'-s','emulator-5554',*map(str,args)],input=input,capture_output=True,timeout=timeout)
    if check and r.returncode:raise RuntimeError('ADB step failed')
    return r.stdout
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--installed',action='store_true');args=parser.parse_args()
    b=json.loads((ROOT/'build/latest.json').read_text());p=json.loads((ROOT/'build/continuous-probe-latest.json').read_text());assert b['version_code']>=697449 and b['native_payload'] and b['package']==p['target']==PKG
    requests=[]
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_POST(self):
            data=json.loads(self.rfile.read(int(self.headers['Content-Length'])));q=data['messages'][-1]['content'];requests.append({'question':q,'auth_absent':not bool(self.headers.get('Authorization'))})
            if q=='CONTINUOUS_FIXED_ERROR':self.send_response(500);self.end_headers();self.wfile.write(b'{"error":{"message":"fixed failure"}}');return
            assert q=='CONTINUOUS_FIXED_SUCCESS';raw=json.dumps({'choices':[{'message':{'role':'assistant','content':'CONTINUOUS_FIXED_REPLY'},'finish_reason':'stop'}]}).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler);port=server.server_port;threading.Thread(target=server.serve_forever,daemon=True).start()
    out=ROOT/'evidence'/('continuous-voice-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();result={'passed':False,'source_sha256':b['sha256'],'real_microphone':False,'real_provider':False}
    try:
        if args.installed:
            installed=adb('shell','pm','path',PKG).decode().strip().removeprefix('package:');assert adb('shell','sha256sum',installed).decode().split()[0]==b['sha256']
            adb('shell','am','force-stop',PKG)
        else:
            adb('uninstall',PKG,check=False);assert b'Success' in adb('install','--no-incremental','-r',b['apk'],timeout=600)
        adb('install','--no-incremental','-r',p['apk']);adb('reverse','tcp:'+str(port),'tcp:'+str(port));adb('shell','run-as',PKG,'mkdir','-p','files')
        cfg={'base':'http://127.0.0.1:'+str(port)+'/v1','model':'fixture','key':'','stream':False,'contextTurns':0,'character':'Yuki'};adb('exec-in','run-as',PKG,'tee','files/selfuse-private.json',input=json.dumps(cfg).encode())
        raw=adb('shell','am','instrument','-w',p['package']+'/local.animates.originalui.tests.ContinuousVoiceInstrumentation',timeout=180);(out/'instrumentation.txt').write_bytes(raw);m=re.search(rb'INSTRUMENTATION_RESULT: receipt=(.+)',raw);assert m,'No instrumentation receipt';result['runtime']=json.loads(m.group(1));result['passed']=result['runtime']['passed'] and len(requests)==2 and all(x['auth_absent'] for x in requests)
    except Exception as e:result['error']=str(e)
    finally:
        server.shutdown();server.server_close();result['requests']=requests
        try:adb('reverse','--remove','tcp:'+str(port),check=False)
        except Exception:pass
        (out/'results.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')}),flush=True);assert result['passed']
if __name__=='__main__':main()
