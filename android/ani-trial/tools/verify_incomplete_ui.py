"""Actual original Compose input -> own ApiClient -> SSE -> local SQLite, synthetic only."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import argparse,datetime,json,re,sqlite3,subprocess,threading,time,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];PKG='inc.animation.animate.selfuse.validation';ADB='G:/animates/work/android_toolchain/sdk/platform-tools/adb.exe'
QUESTION='original_ui_fixture';ANSWER='Original UI fixture reply.'
def adb(*args,input=None,ok=True):
    p=subprocess.run([ADB,'-s','emulator-5554',*map(str,args)],input=input,capture_output=True,timeout=90)
    if ok and p.returncode:raise RuntimeError('ADB step failed')
    return p.stdout
def tree():
    path='/sdcard/conversation-qa-'+str(time.monotonic_ns())+'.xml'
    try:adb('shell','uiautomator','dump',path);return ET.fromstring(adb('exec-out','cat',path))
    finally:adb('shell','rm','-f',path)
def visible(t,text):return text in ''.join(n.get('text','') for n in t.iter('node'))
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--continue-generation',action='store_true');options=parser.parse_args()
    build=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'));assert build['client_probe'] and build['package']==PKG
    out=ROOT/'evidence'/('incomplete-recovery-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();checks=[];requests=[];received=threading.Event()
    result={'source_sha256':build['sha256'],'synthetic_only':True,'real_provider':False,'native_role':False,'passed':False,'checks':checks}
    def save(): (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    def check(v,name):checks.append({'name':name,'passed':bool(v)});save();assert v,name
    def snap(name,t):
        (out/(name+'.xml')).write_bytes(ET.tostring(t,encoding='utf-8'));(out/(name+'.png')).write_bytes(adb('exec-out','screencap','-p'))
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*a):pass
        def do_POST(self):
            body=json.loads(self.rfile.read(int(self.headers['Content-Length'])));requests.append(body)
            self.send_response(200);self.send_header('Content-Type','text/event-stream');self.end_headers()
            chunks=[('Continuation fixture completed.',None),('', 'stop')] if len(requests)>1 else [('Original UI ',None),('fixture reply.',None),('', 'length')]
            for text,finish in chunks:
                self.wfile.write(('data: '+json.dumps({'choices':[{'delta':{'content':text},'finish_reason':finish}]})+'\n\n').encode());self.wfile.flush();time.sleep(.15)
            self.wfile.write(b'data: [DONE]\n\n');self.wfile.flush();received.set()
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler);port=server.server_port;threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        adb('reverse','tcp:'+str(port),'tcp:'+str(port));adb('shell','am','force-stop',PKG)
        # This fixed QA UID contains only fixtures from this tool, never the formal app.
        assert PKG=='inc.animation.animate.selfuse.validation';adb('shell','pm','clear',PKG);adb('shell','run-as',PKG,'mkdir','-p','files')
        config={'base':'http://127.0.0.1:'+str(port)+'/v1','model':'original-ui-fixture','key':'validation-fixture','character':'Yuki','stream':True,'maxTokens':64,'systemPrompt':'Synthetic UI fixture.','contextTurns':0}
        adb('exec-in','run-as',PKG,'tee','files/selfuse-private.json',input=json.dumps(config).encode())
        adb('shell','am','start','-W','-n',build['component'],'--es','screen','conversation')
        t=tree();check(any(n.get('class')=='android.widget.EditText' and n.get('enabled')=='true' for n in t.iter('node')),'original_editable_input_present');snap('initial',t)
        n=next(n for n in t.iter('node') if n.get('class')=='android.widget.EditText');b=list(map(int,re.findall(r'\d+',n.get('bounds'))));adb('shell','input','tap',(b[0]+b[2])//2,(b[1]+b[3])//2);adb('shell','input','text',QUESTION)
        t=tree();check(any(n.get('text')==QUESTION for n in t.iter('node')),'real_original_text_input_callback_recomposes');snap('typed',t)
        adb('shell','input','keyevent','66');time.sleep(.5);t=tree();snap('after-enter',t)
        # Original Enter inserts a newline. Submit through the actual arrow reviewed
        # in after-enter.png, after checking the fresh tree has the same control.
        arrow=[n for n in t.iter('node') if n.get('bounds')=='[708,1519][780,1591]' and n.get('clickable')=='true']
        check(len(arrow)==1,'reviewed_original_send_arrow_in_fresh_tree');adb('shell','input','tap',744,1555)
        print(json.dumps({'phase':'awaiting_original_send','evidence':str(out),'request_received':received.is_set()}),flush=True)
        if not received.wait(90):raise AssertionError('Original submit was not activated')
        end=time.monotonic()+15
        while time.monotonic()<end:
            t=tree()
            if visible(t,ANSWER):break
            time.sleep(.2)
        check(visible(t,ANSWER),'original_transcript_displays_streamed_fixture_reply');snap('reply',t)
        check(len(requests)==1 and requests[0]['messages'][-1]['content']==QUESTION,'one_real_UI_send_reaches_only_fixture_server')
        messages=requests[0]['messages'];fallback='你是名为Yuki的陪伴型助手。自然地用中文交流，保持角色一致。未接入的功能应如实说明。'
        check(len(messages)==2 and [m['role'] for m in messages]==['system','user'] and messages[0]['content'] in ['Synthetic UI fixture.',fallback],'no_formal_history_or_private_context_sent')
        # Pending answer must be resolvable from the original send control.
        t=tree();check(any(n.get('bounds')=='[552,1519][624,1591]' and n.get('clickable')=='true' for n in t.iter('node')),'reviewed_send_arrow_after_keyboard_hides');adb('shell','input','tap',588,1555);t=tree()
        check(visible(t,'上一条回复尚未完成'),'pending_resolution_dialog_visible')
        node=next(n for n in t.iter('node') if n.get('text')==('继续生成' if options.continue_generation else '保存为未完成'))
        box=list(map(int,re.findall(r'\d+',node.get('bounds'))));adb('shell','input','tap',(box[0]+box[2])//2,(box[1]+box[3])//2)
        if options.continue_generation:
            deadline=time.monotonic()+25
            while time.monotonic()<deadline:
                t=tree()
                if visible(t,'Continuation fixture completed.'):break
            check(visible(t,'Continuation fixture completed.'),'continuation_reply_visible');snap('continued',t)
            check(len(requests)==2,'explicit_continue_calls_provider_once')
            current=requests[1]['messages'][-1]['content'];check(QUESTION in current and ANSWER in current,'continuation_includes_question_and_partial_even_with_zero_context')
        else:
            t=tree();check(visible(t,'已保存为未完成'),'explicit_incomplete_save_feedback');check(len(requests)==1,'saving_partial_does_not_call_provider')
        adb('shell','am','force-stop',PKG)
        (out/'synthetic-chat.db').write_bytes(adb('exec-out','run-as',PKG,'cat','databases/selfuse_chat.db'))
        for suffix in ['-wal','-shm']:
            data=adb('exec-out','run-as',PKG,'cat','databases/selfuse_chat.db'+suffix,ok=False)
            if data and not data.startswith(b'cat:'):(out/('synthetic-chat.db'+suffix)).write_bytes(data)
        with sqlite3.connect(out/'synthetic-chat.db') as db:rows=db.execute('select role,content,incomplete from messages order by id').fetchall()
        check(rows[:2]==[('user',QUESTION,0),('assistant',ANSWER,1)],'partial_archived_with_incomplete_flag')
        if options.continue_generation:check(len(rows)==4 and rows[-1]==('assistant','Continuation fixture completed.',0),'continuation_archived_once_as_complete')
        adb('shell','run-as',PKG,'test','!','-e','files/selfuse-private.json');check(True,'private_fixture_staging_removed')
        result['passed']=True
    except Exception as e:result['error']=str(e)[:250]
    finally:server.shutdown();server.server_close();adb('reverse','--remove','tcp:'+str(port),ok=False);save()
    print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')},ensure_ascii=False),flush=True);assert result['passed']
if __name__=='__main__':main()
