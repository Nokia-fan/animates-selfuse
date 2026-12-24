"""Bounded synthetic UI/API checks on the self-use APK, with no personal data."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import argparse, datetime, json, re, subprocess, threading, time, xml.etree.ElementTree as ET, sys

ROOT=Path(__file__).resolve().parents[1]
ADB=Path('G:/LDPlayer14/adb.exe')
PKG='inc.animation.animate.selfuse'
COMP=PKG+'/local.animates.selfuse.SelfUseActivity'
PORT=18763
def adb(*args,input=None,check=True):
    p=subprocess.run([str(ADB),'-s','emulator-5554',*map(str,args)],input=input,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if check and p.returncode:raise RuntimeError(p.stderr.decode(errors='replace')[:500])
    return p.stdout
def provision(config):
    # run-as/tee stdout is captured and discarded here, never logged or written
    # to a host temporary file. Android imports into its local Keystore.
    adb('exec-in','run-as',PKG,'tee','files/selfuse-private.json',input=json.dumps(config,ensure_ascii=False).encode())
    adb('shell','am','start','-n',COMP)
def desktop_config():
    c=json.loads((ROOT.parents[1]/'work/bridge_config.json').read_text(encoding='utf-8-sig'))
    p=c.get('reasoning_profiles',{}).get(c['llm_api_base']+'\n'+c['llm_model'],{})
    return {'base':c['llm_api_base'],'model':c['llm_model'],'key':c['llm_api_key'],'protocol':p.get('protocol','default'),'mode':p.get('mode','default'),'effort':p.get('effort','default'),'character':'Yuki','maxTokens':c['max_tokens'],'temperature':c['temperature'],'stream':c['stream'],'contextTurns':c['context_turns'],'budgetBytes':c['context_budget_bytes']}
def dump():
    target='/sdcard/selfuse-test-'+str(__import__('os').getpid())+'.xml'
    for attempt in range(4):
        try:adb('shell','uiautomator','dump',target);break
        except RuntimeError as e:
            if attempt==3 or 'already registered' not in str(e):raise
            time.sleep(1)
    raw=adb('exec-out','cat',target)
    return ET.fromstring(raw.decode('utf-8',errors='replace'))
def node(description):
    for n in dump().iter('node'):
        if n.get('content-desc')==description:return n
    raise RuntimeError('UI control not found: '+description)
def click(description):
    n=node(description);x1,y1,x2,y2=map(int,re.findall(r'\d+',n.get('bounds')));adb('shell','input','tap',(x1+x2)//2,(y1+y2)//2)
def submit(text):
    click('selfuse-input');adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67');adb('shell','input','text',text);adb('shell','input','keyevent','4');click('selfuse-send')
def stored():
    raw=adb('exec-out','run-as',PKG,'cat','shared_prefs/selfuse_chat.xml',check=False)
    if not raw or b'No such file' in raw:return []
    r=ET.fromstring(raw.decode('utf-8',errors='replace'))
    for n in r:
        if n.get('name')=='Yuki':return json.loads(n.text or '[]')
    return []
def wait_until(predicate,seconds=25):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        if predicate():return
        time.sleep(.5)
    raise TimeoutError('Expected result not observed')
STATE={'requests':[]}
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_POST(self):
        p=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        STATE['requests'].append(p)
        question=p['messages'][-1]['content']
        if question in ('status401','status402'):
            self.send_response(int(question[-3:]));self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(b'{"error":{"message":"synthetic"}}');return
        self.send_response(200);self.send_header('Content-Type','text/event-stream; charset=utf-8');self.end_headers()
        try:
            parts=['self-use ','stream ','OK']
            if question=='cancel_me':parts=['partial', ' stale-result']
            for part in parts:
                if question=='cancel_me' and part.startswith(' stale'):time.sleep(8)
                event={'choices':[{'delta':{'content':part},'finish_reason':None}]}
                self.wfile.write(('data: '+json.dumps(event)+'\n\n').encode());self.wfile.flush();time.sleep(.1)
            self.wfile.write(b'data: [DONE]\n\n');self.wfile.flush()
        except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):pass
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--install',action='store_true');ap.add_argument('--real-api',action='store_true');ap.add_argument('--provision-real-only',action='store_true');args=ap.parse_args()
    out=ROOT/'evidence'/datetime.datetime.now().strftime('runtime-%Y%m%d-%H%M%S');out.mkdir(parents=True)
    if args.install:
        latest=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'))
        result=adb('install','--no-incremental','-r',latest['apk']).decode(errors='replace');(out/'install.txt').write_text(result,encoding='utf-8')
        if 'Success' not in result:raise RuntimeError('Install failed')
    adb('shell','am','start','-n',COMP);time.sleep(3)
    if args.provision_real_only:provision(desktop_config());print('Current desktop LLM configuration imported locally; no model request sent.');return
    tests=[]
    if args.real_api:
        provision(desktop_config());before=len(stored());submit('Reply_only_with_ANDROID_API_OK')
        end=time.monotonic()+100
        while len(stored())!=before+2:
            time.sleep(1)
            status=node('selfuse-status').get('text','')
            code=re.search(r'HTTP (\d{3})|（(401)）',status)
            if code or time.monotonic()>end:
                result={'name':'own_gateway_real_text_reply','passed':False,'http_status':next((int(x) for x in code.groups() if x),None) if code else None}
                (out/'results.json').write_text(json.dumps({'tests':[result]},indent=2),encoding='utf-8')
                raise RuntimeError('Real API reply not completed; see results.json')
        tests.append({'name':'own_gateway_real_text_reply','passed':True,'reply_nonempty':bool(stored()[-1]['content'].strip()),'characters':len(stored()[-1]['content'])})
    else:
        server=ThreadingHTTPServer(('127.0.0.1',PORT),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();adb('reverse',f'tcp:{PORT}',f'tcp:{PORT}')
        try:
            config={'base':f'http://127.0.0.1:{PORT}/v1','model':'synthetic','key':'dummy-selfuse-test-key','protocol':'deepseek','mode':'off','character':'Yuki'}
            provision(config);before=len(stored());submit('stream_test');wait_until(lambda:len(stored())==before+2)
            assert stored()[-1]['content']=='self-use stream OK'
            payload=STATE['requests'][-1];assert payload['thinking']=={'type':'disabled'} and payload['model']=='synthetic' and payload['stream'] is True
            tests.append({'name':'ui_stream_and_deepseek_payload','passed':True})
            prefs=adb('exec-out','run-as',PKG,'cat','shared_prefs/selfuse_config.xml')
            assert b'dummy-selfuse-test-key' not in prefs
            assert 'selfuse-private.json' not in adb('shell','run-as',PKG,'ls','files').decode(errors='replace')
            tests.append({'name':'local_key_encrypted_and_staging_deleted','passed':True})
            for code in (401,402):
                submit('status'+str(code));wait_until(lambda:len(STATE['requests'])>=2+(code-401));time.sleep(1)
                status=node('selfuse-status').get('text','')
                assert str(code) in status and len(stored())==before+2
                assert adb('shell','pidof',PKG).strip()
                tests.append({'name':f'http_{code}_keeps_local_client_without_saved_failed_turn','passed':True})
            submit('cancel_me');wait_until(lambda:STATE['requests'][-1]['messages'][-1]['content']=='cancel_me');click('selfuse-cancel');time.sleep(9)
            assert len(stored())==before+2
            tests.append({'name':'cancelled_reply_not_archived_after_late_server_data','passed':True})
        finally:
            server.shutdown();adb('reverse','--remove',f'tcp:{PORT}',check=False)
    adb('shell','screencap','-p','/sdcard/selfuse-runtime.png');adb('pull','/sdcard/selfuse-runtime.png',out/'screen.png')
    raw=adb('logcat','-d','-s','SelfUseNative:I','AndroidRuntime:E','Unity:E','*:S').decode('utf-8',errors='replace')
    (out/'filtered-log.txt').write_text(raw,encoding='utf-8')
    (out/'results.json').write_text(json.dumps({'tests':tests,'time':datetime.datetime.now().isoformat(),'notes':'Synthetic tests use only artificial text. Screenshots do not establish voice/microphone acceptance.'},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'evidence':str(out),'tests':tests},ensure_ascii=False))
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
    main()
