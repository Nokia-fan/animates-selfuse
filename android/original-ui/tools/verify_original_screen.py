"""Only disposable original UI with fictional data, loopback image receiver; no real provider."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import base64,datetime,hashlib,json,re,sqlite3,threading,time,xml.etree.ElementTree as ET
from verify_conversation_ui import adb,tree,visible,PKG
ROOT=Path(__file__).resolve().parents[1]
def main():
    build=json.loads((ROOT/'build/latest.json').read_text());assert build['package']==PKG
    out=ROOT/'evidence'/('original-screen-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();requests=[];received=threading.Event();checks=[];result={'passed':False,'source_sha256':build['sha256'],'real_provider':False,'only_disposable_fixture_app':True,'checks':checks}
    def save():(out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    def check(v,n):checks.append({'name':n,'passed':bool(v)});save();assert v,n
    def snap(n,t):(out/(n+'.xml')).write_bytes(ET.tostring(t,encoding='utf-8'));(out/(n+'.png')).write_bytes(adb('exec-out','screencap','-p'))
    def tap(t,text):
        n=next(n for n in t.iter('node') if n.get('text')==text);b=list(map(int,re.findall(r'\d+',n.get('bounds'))));adb('shell','input','tap',(b[0]+b[2])//2,(b[1]+b[3])//2)
    def screen():
        t=tree()
        if not any(n.get('text')=='设置' for n in t.iter('node')):
            assert any(n.get('bounds')=='[21,51][93,123]' and n.get('clickable')=='true' for n in t.iter('node'));adb('shell','input','tap',57,87)
        for _ in range(8):
            t=tree()
            if visible(t,'手机功能与本机资料'):break
            adb('shell','input','swipe',450,1400,450,430,350)
        tap(t,'手机功能与本机资料');t=tree();tap(t,'屏幕授权 / 单帧预览');return tree()
    class Receiver(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_POST(self):
            p=json.loads(self.rfile.read(int(self.headers['Content-Length'])));content=p['messages'][-1]['content'];assert isinstance(content,list);data=base64.b64decode(content[1]['image_url']['url'].split(',',1)[1],validate=True);assert data[:2]==b'\xff\xd8'
            requests.append({'jpeg_bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'dummy_auth':self.headers.get('Authorization')=='Bearer validation-screen-fixture'})
            self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(json.dumps({'choices':[{'message':{'content':'ORIGINAL_SCREEN_FIXTURE_OK'},'finish_reason':'stop'}]}).encode());received.set()
    server=ThreadingHTTPServer(('127.0.0.1',0),Receiver);port=server.server_port;threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        adb('reverse','tcp:'+str(port),'tcp:'+str(port));adb('shell','am','force-stop',PKG);adb('shell','run-as',PKG,'mkdir','-p','files')
        cfg={'base':'http://127.0.0.1:'+str(port)+'/v1','key':'validation-screen-fixture','model':'synthetic-vision','character':'Yuki','stream':False,'contextTurns':0};adb('exec-in','run-as',PKG,'tee','files/selfuse-private.json',input=json.dumps(cfg).encode())
        adb('shell','am','start','-W','-n',build['component'],'--es','screen','conversation');t=screen();tap(t,'请求系统授权');t=tree();snap('system-consent',t);check(any(n.get('package')=='com.android.systemui' for n in t.iter('node')),'fresh_real_system_consent_visible');tap(t,'立即开始')
        t=screen();check(visible(t,'取新帧预览'),'authorized_session_reaches_capture_control');tap(t,'取新帧预览');deadline=time.monotonic()+20
        while time.monotonic()<deadline:
            t=tree()
            if visible(t,'屏幕截图 · 本机预览'):break
        snap('local-preview',t);check(visible(t,'屏幕截图 · 本机预览'),'actual_fresh_frame_preview_visible');check(len(requests)==0,'preview_does_not_upload');tap(t,'发送给当前模型');check(received.wait(25),'explicit_send_reaches_loopback_receiver');check(len(requests)==1 and requests[0]['dummy_auth'],'exactly_one_explicit_image_request')
        t=screen();tap(t,'取新帧预览');t=tree();check(visible(t,'屏幕截图 · 本机预览'),'second_preview_open_before_system_stop')
        adb('shell','cmd','statusbar','expand-notifications');t=tree();snap('stop-notification',t);tap(t,'停止共享');adb('shell','cmd','statusbar','collapse');time.sleep(1);t=tree();snap('stopped-preview',t);check(not visible(t,'发送给当前模型'),'stopping_capture_dismisses_old_frame_send_control')
        check('local.animates.selfuse.ScreenCaptureService' not in adb('shell','dumpsys','activity','services',PKG).decode(errors='replace'),'stop_ends_projection_service');check(len(requests)==1,'stop_and_stale_preview_do_not_upload_more_frames')
        # Read-only stable snapshot; native force-stop hang is tracked separately.
        def snapshot():
            data={}
            for suffix in ['','-wal']:
                raw=adb('exec-out','run-as',PKG,'cat','databases/selfuse_chat.db'+suffix,ok=False)
                if raw and not raw.startswith(b'cat:'):data[suffix]=raw
            return data
        first=snapshot();second=snapshot();check(first==second and '' in first,'two_read_only_archive_snapshots_identical');dbpath=out/'synthetic-chat.db'
        for suffix,data in second.items():(out/('synthetic-chat.db'+suffix)).write_bytes(data)
        with sqlite3.connect(dbpath) as db:
            check(db.execute('pragma integrity_check').fetchone()[0]=='ok','archive_snapshot_integrity');rows=db.execute('select content from messages').fetchall()
        check(any(r[0]=='ORIGINAL_SCREEN_FIXTURE_OK' for r in rows),'image_reply_archived');check(not any('data:image' in r[0] for r in rows),'image_bytes_not_saved_in_chat_history');result.update(passed=True,requests=requests)
    except Exception as e:result['error']=str(e)[:300]
    finally:server.shutdown();server.server_close();adb('reverse','--remove','tcp:'+str(port),ok=False);save()
    print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')},ensure_ascii=False),flush=True);assert result['passed']
if __name__=='__main__':main()
