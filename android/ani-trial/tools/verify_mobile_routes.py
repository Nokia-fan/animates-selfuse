"""Real original settings -> cold start, PiP, capture consent cancellation; QA only."""
from pathlib import Path
import datetime,json,xml.etree.ElementTree as ET
from verify_settings import adb,tree,texts,tap,PKG
ROOT=Path(__file__).resolve().parents[1]
def main():
    build=json.loads((ROOT/'build/latest.json').read_text());assert build['package']==PKG
    out=ROOT/'evidence'/('mobile-routes-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir()
    result={'passed':False,'native_scene':False,'provider_calls':0,'checks':[],'source_sha256':build['sha256']}
    def save():(out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    def check(ok,label):result['checks'].append({'name':label,'passed':bool(ok)});save();assert ok,label
    def snap(label,t):(out/(label+'.xml')).write_bytes(ET.tostring(t,encoding='utf-8'));(out/(label+'.png')).write_bytes(adb('exec-out','screencap','-p'))
    def launch(screen=None):
        adb('shell','am','force-stop',PKG);args=['shell','am','start','-W','-n',build['component']]
        if screen:args+=['--es','screen',screen]
        adb(*args);return tree()
    def mobile():
        t=launch('settings')
        for _ in range(8):
            if '手机功能与本机资料' in texts(t):break
            adb('shell','input','swipe',450,1400,450,430,350);t=tree()
        tap(t,'手机功能与本机资料');return tree()
    try:
        t=launch('settings');tap(t,'应用启动时');t=tree();tap(t,'选择伙伴');t=launch();snap('cold-selector',t)
        check('由纪' in texts(t) and any(x in ('选择','已选择') for x in texts(t)),'saved_start_mode_really_opens_original_selector')
        t=mobile();snap('mobile-menu',t);check('人物小窗' in texts(t) and '屏幕授权 / 单帧预览' in texts(t),'mobile_controls_reachable_from_original_settings')
        tap(t,'屏幕授权 / 单帧预览');t=tree();snap('capture-explanation',t);check('请求系统授权' in texts(t),'capture_requires_explicit_system_consent_step');tap(t,'请求系统授权');t=tree();snap('system-consent',t)
        check(any(n.get('package')=='com.android.systemui' for n in t.iter('node')),'real_system_projection_consent_displayed')
        adb('shell','input','keyevent','4');t=tree();check('local.animates.selfuse.ScreenCaptureService' not in adb('shell','dumpsys','activity','services',PKG).decode(errors='replace'),'denied_consent_does_not_start_capture_service')
        t=mobile();tap(t,'人物小窗');t=tree();snap('pip',t);state=adb('shell','dumpsys','activity','activities').decode(errors='replace');(out/'pip-state.txt').write_text(state,encoding='utf-8')
        check('mode=pinned' in state or 'windowingMode=2' in state,'original_activity_enters_system_picture_in_picture')
        adb('shell','am','start','-W','-n',build['component']);t=tree();snap('returned',t);check(any(n.get('class')=='android.widget.EditText' for n in t.iter('node')),'return_restores_original_conversation_controls')
        result['passed']=True
    except Exception as e:result['error']=str(e)[:300]
    finally:save()
    print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')},ensure_ascii=False),flush=True);assert result['passed']
if __name__=='__main__':main()
