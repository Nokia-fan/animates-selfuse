"""UI switch while reply is pending, stale response isolation, original role restoration."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import datetime,json,re,threading,time
from verify_business_blackbox import adb,tree,visible,PKG,nav,tap,textnode,enter,send,dimensions,box,input_value
from verify_voice_blackbox import seek
R=Path(__file__).resolve().parents[1]
def main():
    b=json.loads((R/'build/latest.json').read_text());out=R/'evidence'/('role-blackbox-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();checks=[];requests=[];late_reply='ROLE_LATE_'+out.name[-6:];received=threading.Event();release=threading.Event();result={'passed':False,'source_sha256':b['sha256'],'UI_driven':True,'real_provider':False,'checks':checks}
    def save():(out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    def check(v,n):checks.append({'name':n,'passed':bool(v)});save();assert v,n
    pid=adb('shell','pidof',PKG).decode().strip();assert pid.isdigit()
    def logs():return adb('logcat','-d','--pid='+pid,'-s','SelfUseNative:I').decode('utf-8',errors='replace')
    def switch(role,name):
        marker='角色已载入：'+role;before=logs().count(marker);nav(tree());t=tree()
        for _ in range(5):
            if visible(t,'切换伙伴'):break
            w,h=dimensions(t);adb('shell','input','swipe',w//2,int(h*.3),w//2,int(h*.85),300);t=tree()
        tap(textnode(t,'切换伙伴'));t=tree()
        # Original jr.n supplies custom horizontal drag; UIAutomator does not mark it scrollable.
        for direction in [1,-1]:
            for attempt in range(5):
                if any(n.get('text')==name for n in t.iter('node')):break
                labels=[n for n in t.iter('node') if n.get('text') in ['由纪','阿妮','瓦伦丁','米卡','杰瑞斯','妮克茜','克拉特','本尼'] and box(n)[1]>dimensions(t)[1]*.7]
                assert labels,'Avatar row not visible'
                y=min(box(n)[1] for n in labels)-35;w,h=dimensions(t)
                adb('shell','input','swipe',w//2-direction*110,y,w//2+direction*150,y,500);t=tree()
            if any(n.get('text')==name for n in t.iter('node')):break
        label=box(textnode(t,name));x=(label[0]+label[2])//2
        buttons=[n for n in t.iter('node') if n.get('clickable')=='true' and box(n)[0]<=x<=box(n)[2] and 0<=label[1]-box(n)[3]<40];assert len(buttons)==1;tap(buttons[0]);tap(textnode(tree(),'切换'))
        end=time.monotonic()+90
        while time.monotonic()<end:
            if logs().count(marker)>before:break
            time.sleep(1)
        check(logs().count(marker)>before,role+'_fresh_native_role_loaded');return tree()
    class Server(BaseHTTPRequestHandler):
        def log_message(self,*a):pass
        def do_POST(self):
            body=json.loads(self.rfile.read(int(self.headers['Content-Length'])));requests.append({'question':body['messages'][-1]['content'],'auth_absent':not bool(self.headers.get('Authorization'))});received.set();release.wait(180)
            try:self.send_response(200);self.send_header('Content-Type','text/event-stream');self.end_headers();self.wfile.write(('data: '+json.dumps({'choices':[{'delta':{'content':late_reply},'finish_reason':'stop'}]})+'\n\ndata: [DONE]\n\n').encode())
            except ConnectionError:pass
    server=ThreadingHTTPServer(('127.0.0.1',0),Server);port=server.server_port;threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        adb('reverse','tcp:'+str(port),'tcp:'+str(port));nav(tree());tap(seek('text','聊天模型 API'));enter('http://127.0.0.1:'+str(port)+'/v1','llm-base');enter('role-fixture','llm-model');enter('','llm-key');tap(textnode(tree(),'保存'));nav(tree())
        enter('role_cancel_fixture');send();check(received.wait(15),'original_send_received');enter('role_switch_saved_draft');t=switch('Ani','阿妮');release.set();time.sleep(1);t=tree();check(not visible(t,late_reply) and input_value(t)!='role_switch_saved_draft','late_reply_and_draft_do_not_cross_into_Ani');(out/'Ani.png').write_bytes(adb('exec-out','screencap','-p'))
        t=switch('Yuki','由纪');check(input_value(t)=='role_switch_saved_draft','Yuki_draft_restored_after_return');check(not visible(t,late_reply),'cancelled_reply_does_not_replace_Yuki_history');(out/'Yuki.png').write_bytes(adb('exec-out','screencap','-p'));check(len(requests)==1 and requests[0]['auth_absent'],'single_fixture_request_without_credentials')
        rows=json.loads((R/'resources/character-catalog.json').read_text(encoding='utf-8'))['characters']
        for row in rows[1:]+rows[:1]:
            t=switch(row['id'],row['name']);check(any(n.get('class')=='android.widget.EditText' for n in t.iter('node')),row['id']+'_original_chat_returns');(out/(row['id']+'-all.png')).write_bytes(adb('exec-out','screencap','-p'));print(json.dumps({'role':row['id'],'passed':True}),flush=True)
        result['passed']=True
    except Exception as e:result['error']=type(e).__name__+': '+str(e)[:300]
    finally:release.set();server.shutdown();server.server_close();adb('reverse','--remove','tcp:'+str(port),ok=False);result['requests']=requests;save()
    print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')}),flush=True);assert result['passed']
if __name__=='__main__':main()
