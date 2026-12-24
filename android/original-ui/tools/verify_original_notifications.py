"""Own generic notification -> actual Android shade click -> original role route."""
from pathlib import Path
import datetime,json,re,time,xml.etree.ElementTree as ET
from verify_conversation_ui import adb,tree,visible,PKG
ROOT=Path(__file__).resolve().parents[1]
def main():
    build=json.loads((ROOT/'build/latest.json').read_text());probe=json.loads((ROOT/'build/notification-probe-latest.json').read_text());assert build['native_payload'] and build['package']==PKG
    out=ROOT/'evidence'/('original-notifications-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();result={'passed':False,'checks':[],'source_sha256':build['sha256'],'provider_calls':0}
    def save():(out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    def check(v,n):result['checks'].append({'name':n,'passed':bool(v)});save();assert v,n
    def snap(n,t):(out/(n+'.xml')).write_bytes(ET.tostring(t,encoding='utf-8'));(out/(n+'.png')).write_bytes(adb('exec-out','screencap','-p'))
    def tap(t,text):
        n=next(n for n in t.iter('node') if n.get('text')==text);b=list(map(int,re.findall(r'\d+',n.get('bounds'))));adb('shell','input','tap',(b[0]+b[2])//2,(b[1]+b[3])//2)
    try:
        adb('install','--no-incremental','-r',probe['apk']);adb('shell','pm','grant',PKG,'android.permission.POST_NOTIFICATIONS')
        raw=adb('shell','am','instrument','-w','local.animates.originalui.tests/local.animates.originalui.tests.NotificationInstrumentation').decode('utf-8',errors='replace');(out/'post-receipt.txt').write_text(raw,encoding='utf-8');check('INSTRUMENTATION_CODE: -1' in raw,'actual_app_notification_implementation_posted');receipt=json.loads(re.search(r'INSTRUMENTATION_RESULT: receipt=(.+)',raw).group(1));notices=receipt['notices'];check(len(notices)==1 and notices[0]['private'] and notices[0]['pendingIntent'],'private_notification_with_real_pending_intent');check(notices[0]['text']=='点击返回对应角色会话','notification_body_contains_no_chat_content')
        adb('shell','am','start','-W','-n',build['component'],'--es','screen','conversation');adb('shell','cmd','statusbar','expand-notifications');t=tree();snap('notification-shade',t);check(visible(t,'Ani 有新回复'),'actual_system_notification_visible');tap(t,'Ani 有新回复');deadline=time.monotonic()+90
        while time.monotonic()<deadline:
            raw=adb('exec-out','run-as',PKG,'cat','shared_prefs/selfuse_config.xml');pref={n.get('name'):n.text or n.get('value') for n in ET.fromstring(raw)}
            if pref.get('character')=='Ani':break
            time.sleep(.2)
        check(pref.get('character')=='Ani','real_notification_click_selects_correct_local_role');t=tree();snap('returned-ani',t);check(any(n.get('class')=='android.widget.EditText' for n in t.iter('node')),'notification_returns_original_conversation')
        # Restore the opt-in switch through its real local UI, without stopping the process.
        adb('shell','input','tap',57,87)
        for _ in range(8):
            t=tree()
            if visible(t,'手机功能与本机资料'):break
            adb('shell','input','swipe',450,1400,450,430,350)
        tap(t,'手机功能与本机资料');t=tree();tap(t,'关闭回复通知');t=tree();raw=adb('exec-out','run-as',PKG,'cat','shared_prefs/selfuse_mobile.xml');pref={n.get('name'):n.get('value') for n in ET.fromstring(raw)};check(pref.get('reply_notifications')=='false','actual_UI_disables_notifications_and_persists');result['passed']=True
    except Exception as e:result['error']=str(e)[:300]
    finally:save()
    print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')},ensure_ascii=False),flush=True);assert result['passed']
if __name__=='__main__':main()
