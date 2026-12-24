"""Actual original settings -> wardrobe dialog -> default reload -> native acknowledgement."""
from pathlib import Path
import datetime,json,time,xml.etree.ElementTree as ET
from verify_settings import adb,tree,texts,tap,PKG
ROOT=Path(__file__).resolve().parents[1]
def main():
    build=json.loads((ROOT/'build/latest.json').read_text());assert build['native_payload'] and build['package']==PKG
    out=ROOT/'evidence'/('appearance-ui-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();result={'passed':False,'checks':[],'source_sha256':build['sha256'],'provider_calls':0}
    def save():(out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    def check(v,n):result['checks'].append({'name':n,'passed':bool(v)});save();assert v,n
    def snap(n,t):(out/(n+'.xml')).write_bytes(ET.tostring(t,encoding='utf-8'));(out/(n+'.png')).write_bytes(adb('exec-out','screencap','-p'))
    def menu():
        t=tree();assert any(n.get('bounds')=='[21,51][93,123]' and n.get('clickable')=='true' for n in t.iter('node'));adb('shell','input','tap',57,87)
        for _ in range(8):
            t=tree()
            if '手机功能与本机资料' in texts(t):break
            adb('shell','input','swipe',450,1400,450,430,350)
        tap(t,'手机功能与本机资料');return tree()
    try:
        adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',build['component'],'--es','screen','conversation');pid=adb('shell','pidof',PKG).strip().decode();deadline=time.monotonic()+100
        while time.monotonic()<deadline:
            logs=adb('logcat','-d','--pid='+pid,'-s','SelfUseNative:I').decode(errors='replace')
            if '角色已载入：Yuki' in logs:break
            time.sleep(2)
        check('角色已载入：Yuki' in logs,'fresh_native_scene_loaded');t=menu();tap(t,'服装 / 发型');t=tree();snap('wardrobe',t)
        check(any(n.get('content-desc')=='wardrobe-cloth' for n in t.iter('node')) and any(n.get('content-desc')=='wardrobe-hair' for n in t.iter('node')),'both_wardrobe_controls_reached_from_original_settings')
        tap(t,'恢复原场景默认外观');deadline=time.monotonic()+90
        while time.monotonic()<deadline:
            t=tree()
            if '外观已应用并保存' in texts(t):break
        snap('default-restored',t);check('外观已应用并保存' in texts(t),'UI_default_reload_receives_native_success')
        raw=adb('exec-out','run-as',PKG,'cat','shared_prefs/selfuse_appearance.xml');prefs={n.get('name'):n.text for n in ET.fromstring(raw)};check('Yuki' not in prefs,'defaults_remove_only_current_role_override');check('Ani' in prefs,'other_role_appearance_preserved')
        tap(t,'关闭');t=menu();tap(t,'人物小窗');t=tree();snap('native-pip',t);state=adb('shell','dumpsys','activity','activities').decode(errors='replace');check('mode=pinned' in state or 'windowingMode=2' in state,'real_native_activity_enters_PiP')
        adb('shell','am','start','-W','-n',build['component']);t=tree();snap('native-returned',t);check(any(n.get('class')=='android.widget.EditText' for n in t.iter('node')),'native_PiP_returns_to_original_controls');result['passed']=True
    except Exception as e:result['error']=str(e)[:300]
    finally:save()
    print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')},ensure_ascii=False),flush=True);assert result['passed']
if __name__=='__main__':main()
