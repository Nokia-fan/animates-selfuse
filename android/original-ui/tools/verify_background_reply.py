"""Actual API settings + original send + background completion + notification return; loopback only."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import argparse,datetime,json,re,threading,time,xml.etree.ElementTree as ET
from verify_conversation_ui import adb,tree,visible,PKG
ROOT=Path(__file__).resolve().parents[1]
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--build',type=Path,default=ROOT/'build/latest.json');options=parser.parse_args();b=json.loads(options.build.read_text());assert b['native_payload'] and b['package']==PKG
    installed=adb('shell','pm','path',PKG).decode().strip().removeprefix('package:');assert adb('shell','sha256sum',installed).decode().split()[0]==b['sha256']
    out=ROOT/'evidence'/('background-reply-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();requests=[];received=threading.Event();release=threading.Event();completed=threading.Event();result={'passed':False,'source_sha256':b['sha256'],'real_provider':False,'checks':[]}
    def save():(out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    def check(v,n):result['checks'].append({'name':n,'passed':bool(v)});save();assert v,n
    def snap(n,t):(out/(n+'.xml')).write_bytes(ET.tostring(t,encoding='utf-8'));(out/(n+'.png')).write_bytes(adb('exec-out','screencap','-p'))
    def tap_node(n):
        v=list(map(int,re.findall(r'\d+',n.get('bounds'))));adb('shell','input','tap',(v[0]+v[2])//2,(v[1]+v[3])//2)
    def tap(t,text):tap_node(next(n for n in t.iter('node') if n.get('text')==text))
    def size(t):
        boxes=[list(map(int,re.findall(r'\d+',n.get('bounds')))) for n in t.iter('node')];return max(v[2] for v in boxes),max(v[3] for v in boxes)
    def back(t):
        width,height=size(t);x=max(0,(width-900)//2)+57;assert any(n.get('clickable')=='true' and n.get('bounds')==f'[{x-36},51][{x+36},123]' for n in t.iter('node'));adb('shell','input','tap',x,87)
    def edit(t,desc,value):
        n=next(n for n in t.iter('node') if n.get('content-desc')==desc);tap_node(n);adb('shell','input','keyevent','KEYCODE_MOVE_END');old=n.get('text','')
        if old:adb('shell','input','keyevent',*(['67']*len(old)))
        adb('shell','input','text',value);adb('shell','input','keyevent','4')
    class Receiver(BaseHTTPRequestHandler):
        def log_message(self,*a):pass
        def do_POST(self):
            body=json.loads(self.rfile.read(int(self.headers['Content-Length'])));requests.append({'question':body['messages'][-1]['content'],'model':body['model'],'has_auth':bool(self.headers.get('Authorization'))});received.set();release.wait(30);time.sleep(2)
            self.send_response(200);self.send_header('Content-Type','text/event-stream');self.end_headers();self.wfile.write(('data: '+json.dumps({'choices':[{'delta':{'content':'BACKGROUND_FIXTURE_COMPLETE'},'finish_reason':'stop'}]})+'\n\ndata: [DONE]\n\n').encode());self.wfile.flush();completed.set()
    server=ThreadingHTTPServer(('127.0.0.1',0),Receiver);port=server.server_port;threading.Thread(target=server.serve_forever,daemon=True).start()
    rotation=adb('shell','settings','get','system','user_rotation').decode().strip()
    try:
        adb('shell','settings','put','system','user_rotation',0);adb('shell','settings','put','system','user_rotation',3);time.sleep(.5)
        adb('reverse','tcp:'+str(port),'tcp:'+str(port));adb('shell','pm','grant',PKG,'android.permission.POST_NOTIFICATIONS');t=tree();check(any(n.get('class')=='android.widget.EditText' for n in t.iter('node')),'starts_original_conversation');back(t)
        for _ in range(8):
            t=tree()
            if visible(t,'聊天模型 API'):break
            width,height=size(t);adb('shell','input','swipe',width//2,int(height*.87),width//2,int(height*.27),350)
        tap(t,'聊天模型 API');t=tree();edit(t,'llm-base','http://127.0.0.1:'+str(port)+'/v1');t=tree();edit(t,'llm-model','background-fixture');t=tree();tap(t,'保存');t=tree();check(not visible(t,'自有聊天 API'),'actual_API_form_saves_loopback_profile')
        tap(t,'手机功能与本机资料');t=tree()
        if visible(t,'开启回复通知'):tap(t,'开启回复通知')
        else:tap(t,'关闭')
        t=tree();back(t);t=tree();n=next(n for n in t.iter('node') if n.get('class')=='android.widget.EditText');tap_node(n);adb('shell','input','text','background_fixture_question');adb('shell','input','keyevent','4');t=tree();snap('question-ready',t);width,height=size(t);x=max(0,(width-900)//2)+588;y=height-45;check(any(n.get('bounds')==f'[{x-36},{y-36}][{x+36},{y+36}]' and n.get('clickable')=='true' for n in t.iter('node')),'reviewed_original_send_control_present');adb('shell','input','tap',x,y);check(received.wait(15),'original_send_reaches_configured_own_API')
        adb('shell','input','keyevent','3');release.set();check(completed.wait(20),'response_completes_while_app_backgrounded');adb('shell','cmd','statusbar','expand-notifications');deadline=time.monotonic()+30
        while time.monotonic()<deadline:
            t=tree()
            if visible(t,'Yuki 有新回复'):break
            time.sleep(.5)
        snap('background-notification',t);check(visible(t,'Yuki 有新回复'),'actual_background_completion_posts_role_notification');tap(t,'Yuki 有新回复');t=tree();snap('returned-reply',t);check(visible(t,'BACKGROUND_FIXTURE_COMPLETE'),'notification_returns_completed_original_reply');check(len(requests)==1 and requests[0]['question']=='background_fixture_question' and not requests[0]['has_auth'],'single_synthetic_request_no_real_credential')
        result['passed']=True;result['requests']=requests
    except Exception as e:
        import traceback
        result['error']=type(e).__name__+': '+str(e)[:300];result['traceback']=traceback.format_exc()[-1500:]
    finally:
        release.set();server.shutdown();server.server_close();adb('reverse','--remove','tcp:'+str(port),ok=False)
        if rotation!='null':adb('shell','settings','put','system','user_rotation',rotation,ok=False)
        save()
    print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')}),flush=True);assert result['passed']
if __name__=='__main__':main()
