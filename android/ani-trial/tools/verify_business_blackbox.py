"""Three actual UI rounds against controlled HTTP faults; no app method calls or real keys."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import argparse,datetime,json,re,sqlite3,threading,time,xml.etree.ElementTree as ET
from verify_conversation_ui import adb,tree as fresh_tree,visible,PKG
R=Path(__file__).resolve().parents[1]
def tree():
    # Each retry produces a new UI dump; never reuse a previous window's XML.
    for attempt in range(4):
        try:return fresh_tree()
        except ET.ParseError:
            if attempt==3:raise
            time.sleep(1)
def box(n):return list(map(int,re.findall(r'\d+',n.get('bounds'))))
def tap(n):
    b=box(n);assert b[2]>b[0] and b[3]>b[1];adb('shell','input','tap',(b[0]+b[2])//2,(b[1]+b[3])//2)
def textnode(t,s):return next(n for n in t.iter('node') if n.get('text')==s)
def dimensions(t):
    b=[box(n) for n in t.iter('node')];return max(v[2] for v in b),max(v[3] for v in b)
def nav(t):
    w,h=dimensions(t);x=max(0,(w-900)//2)+57
    tap(next(n for n in t.iter('node') if n.get('clickable')=='true' and box(n)==[x-36,51,x+36,123]))
def input_value(t):return next(n.get('text','') for n in t.iter('node') if n.get('class')=='android.widget.EditText')
def enter(value,desc=None):
    t=tree();n=next(n for n in t.iter('node') if n.get('content-desc')==desc) if desc else next(n for n in t.iter('node') if n.get('class')=='android.widget.EditText')
    old=n.get('text','');tap(n);adb('shell','input','keyevent','KEYCODE_MOVE_END')
    if old:adb('shell','input','keyevent',*(['67']*len(old)))
    if value:adb('shell','input','text',value)
    adb('shell','input','keyevent','4')
def send():
    t=tree();w,h=dimensions(t);x=max(0,(w-900)//2)+588;y=h-45
    tap(next(n for n in t.iter('node') if n.get('clickable')=='true' and box(n)==[x-36,y-36,x+36,y+36]))
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--rounds',type=int,default=3);o=parser.parse_args()
    b=json.loads((R/'build/latest.json').read_text(encoding='utf-8'));assert b['package']==PKG and b['native_payload']
    out=R/'evidence'/('business-blackbox-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();requests=[];gates={};checks=[];result={'passed':False,'source_sha256':b['sha256'],'rounds_requested':o.rounds,'UI_driven':True,'database_oracle':'read-only stable copies','real_provider':False,'checks':checks}
    def save():(out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    def check(v,n):checks.append({'name':n,'passed':bool(v)});save();assert v,n
    def snap(n,t):
        (out/(n+'.xml')).write_bytes(ET.tostring(t,encoding='utf-8'));(out/(n+'.png')).write_bytes(adb('exec-out','screencap','-p'))
    def wait_text(s):
        end=time.monotonic()+30
        while time.monotonic()<end:
            t=tree()
            if visible(t,s):return t
        snap('unexpected',t);raise AssertionError('Expected UI feedback: '+s)
    def archive(label):
        def copy():
            data={}
            for suffix in ['', '-wal']:
                raw=adb('exec-out','run-as',PKG,'cat','databases/selfuse_chat.db'+suffix,ok=False)
                if raw and not raw.startswith(b'cat:'):data[suffix]=raw
            return data
        first=copy();second=copy();assert first==second and '' in second,'Archive changed during read-only copy'
        folder=out/label;folder.mkdir()
        for suffix,data in second.items():(folder/('chat.db'+suffix)).write_bytes(data)
        with sqlite3.connect(folder/'chat.db') as db:
            assert db.execute('pragma integrity_check').fetchone()[0]=='ok'
            return db.execute('select role,content,incomplete from messages order by id').fetchall(),db.execute("select draft from scratch where character='Yuki'").fetchone()
    class Server(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_POST(self):
            body=json.loads(self.rfile.read(int(self.headers['Content-Length'])));q=body['messages'][-1]['content'];requests.append({'question':q,'auth_absent':not bool(self.headers.get('Authorization'))})
            if q.startswith('hold'):gates.setdefault(q,threading.Event()).wait(60)
            if q.startswith(('error401','error429','hold_error')):
                self.send_response(429 if q.startswith('error429') else 401);self.end_headers();self.wfile.write(b'{"error":{"message":"fixed error"}}');return
            self.send_response(200);self.send_header('Content-Type','text/event-stream');self.end_headers()
            answer=('续写完成' if q.startswith('请继续完成') else '部分回复' if q.startswith('partial') else '应丢弃的断线片段' if q.startswith('drop') else '收到 '+q+'，中文与表情🙂正常。')
            try:
                self.wfile.write(('data: '+json.dumps({'choices':[{'delta':{'content':answer},'finish_reason':None}]},ensure_ascii=False)+'\n\n').encode());self.wfile.flush()
                if q.startswith('drop'):return
                reason='length' if q.startswith('partial') else 'stop'
                self.wfile.write(('data: '+json.dumps({'choices':[{'delta':{},'finish_reason':reason}]})+'\n\ndata: [DONE]\n\n').encode());self.wfile.flush()
            except ConnectionError:pass
    server=ThreadingHTTPServer(('127.0.0.1',0),Server);port=server.server_port;threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        installed=adb('shell','pm','path',PKG).decode().strip().removeprefix('package:');check(adb('shell','sha256sum',installed).decode().split()[0]==b['sha256'],'tested_APK_identity')
        adb('reverse','tcp:'+str(port),'tcp:'+str(port));t=tree();nav(t)
        for _ in range(9):
            t=tree()
            if visible(t,'聊天模型 API'):break
            w,h=dimensions(t);adb('shell','input','swipe',w//2,int(h*.85),w//2,int(h*.25),350)
        tap(textnode(t,'聊天模型 API'));enter('http://127.0.0.1:'+str(port)+'/v1','llm-base');enter('blackbox','llm-model');enter('','llm-key');tap(textnode(tree(),'保存'));nav(tree());check(any(n.get('class')=='android.widget.EditText' for n in tree().iter('node')),'API_configured_through_real_settings')
        for turn in range(1,o.rounds+1):
            tag=f'r{turn}';before,_=archive(tag+'-before');baseline=len(before);request_start=len(requests)
            q='success_'+tag;enter(q);send();t=wait_text('收到 '+q);check(visible(t,'中文与表情🙂正常。'),tag+'_streamed_unicode_reply');rows,_=archive(tag+'-success');check(len(rows)==baseline+2 and rows[-1][2]==0,tag+'_success_archived_once')
            for kind,feedback in [('error401','401'),('error429','429'),('drop','流式连接提前结束')]:
                q=kind+'_'+tag;enter(q);send();t=wait_text(feedback);check(input_value(t)==q,tag+'_'+kind+'_preserves_question');rows,_=archive(tag+'-'+kind);check(len(rows)==baseline+2,tag+'_'+kind+'_not_archived_as_success')
            q='partial_'+tag;enter(q);send();wait_text('回复未完成');next_pending='pending_next_'+tag;enter(next_pending);send();t=wait_text('上一条回复尚未完成');tap(textnode(t,'继续生成'));t=wait_text('续写完成');rows,scratch=archive(tag+'-continued');check(len(rows)==baseline+6 and rows[-3][2]==1 and rows[-1][2]==0,tag+'_partial_and_continuation_have_correct_status');check(input_value(t)==next_pending and scratch[0]==next_pending,tag+'_continuation_preserves_next_draft')
            q='partial_save_'+tag;enter(q);send();wait_text('回复未完成');saved_draft='pending_saved_next_'+tag;enter(saved_draft);send();t=wait_text('上一条回复尚未完成');tap(textnode(t,'保存为未完成'));t=wait_text('已保存为未完成');rows,scratch=archive(tag+'-saved-partial');check(len(rows)==baseline+8 and rows[-1][2]==1 and input_value(t)==saved_draft and scratch[0]==saved_draft,tag+'_saving_partial_preserves_next_draft')
            # Next draft typed before the first response completes must survive storage/restart.
            q='hold_'+tag;gate=gates.setdefault(q,threading.Event());enter(q);send();deadline=time.monotonic()+15
            while not any(r['question']==q for r in requests) and time.monotonic()<deadline:time.sleep(.1)
            check(any(r['question']==q for r in requests),tag+'_held_request_received');draft='next_draft_'+tag;enter(draft);gate.set();t=wait_text('收到 '+q);check(input_value(t)==draft,tag+'_inflight_new_draft_visible');rows,scratch=archive(tag+'-draft');check(scratch and scratch[0]==draft,tag+'_inflight_new_draft_persisted')
            check(len(rows)==baseline+10,tag+'_expected_archive_size');snap(tag+'-complete',t)
            # A real QA-process restart, without clearing storage or changing the formal app.
            oldpid=adb('shell','pidof',PKG).decode().strip();assert oldpid.isdigit();adb('shell','run-as',PKG,'kill','-9',oldpid)
            deadline=time.monotonic()+10
            while adb('shell','pidof',PKG,ok=False).decode().strip()==oldpid and time.monotonic()<deadline:time.sleep(.2)
            # AMS can deliver a new Intent to the dead Activity before removing its task.
            # Clear that task only after the old process has actually exited.
            adb('shell','am','force-stop',PKG)
            launch=adb('shell','am','start','-n',b['component'],'--es','screen','conversation').decode(errors='replace')
            (out/(tag+'-restart.txt')).write_text(launch,encoding='utf-8');t=wait_text(draft)
            newpid=adb('shell','pidof',PKG).decode().strip();check(newpid.isdigit() and newpid!=oldpid and input_value(t)==draft,tag+'_draft_survives_actual_process_restart')
            q='hold_cancel_'+tag;gate=gates.setdefault(q,threading.Event());enter(q);send();deadline=time.monotonic()+15
            while not any(r['question']==q for r in requests) and time.monotonic()<deadline:time.sleep(.1)
            check(any(r['question']==q for r in requests),tag+'_cancel_request_received');draft='cancel_draft_'+tag;enter(draft);send();t=wait_text('已停止上一轮');check(input_value(t)==draft,tag+'_cancel_preserves_new_input');gate.set();time.sleep(.5)
            rows,scratch=archive(tag+'-cancel');check(len(rows)==baseline+10 and scratch[0]==draft,tag+'_cancel_has_no_late_archive_or_draft_loss')
            q='hold_error_'+tag;gate=gates.setdefault(q,threading.Event());enter(q);send();deadline=time.monotonic()+15
            while not any(r['question']==q for r in requests) and time.monotonic()<deadline:time.sleep(.1)
            check(any(r['question']==q for r in requests),tag+'_delayed_error_received');draft='error_draft_'+tag;enter(draft);gate.set();t=wait_text('401');rows,scratch=archive(tag+'-error-draft');check(input_value(t)==draft and scratch[0]==draft and len(rows)==baseline+10,tag+'_error_preserves_new_input_without_false_archive')
            check(len(requests)-request_start==10,tag+'_no_duplicate_requests');print(json.dumps({'round':turn,'passed':True}),flush=True)
        check(all(r['auth_absent'] for r in requests),'no_credentials_sent');result['passed']=True
    except Exception as e:result['error']=type(e).__name__+': '+str(e)[:300]
    finally:
        for gate in gates.values():gate.set()
        server.shutdown();server.server_close();adb('reverse','--remove','tcp:'+str(port),ok=False);result['requests']=requests;save()
    print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')}),flush=True);assert result['passed']
if __name__=='__main__':main()
