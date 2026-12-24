"""Exercise shipped SettingsScreen callbacks in the disposable offline UI app."""
from pathlib import Path
import datetime,json,re,subprocess,time,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];ADB='G:/animates/work/android_toolchain/sdk/platform-tools/adb.exe';PKG='inc.animation.animate.selfuse.validation'
def adb(*args):
    p=subprocess.run([ADB,'-s','emulator-5554',*map(str,args)],capture_output=True,timeout=120)
    if p.returncode:raise RuntimeError('ADB step failed')
    return p.stdout
def tree():
    path='/sdcard/settings-qa-'+str(time.monotonic_ns())+'.xml'
    try:adb('shell','uiautomator','dump',path);return ET.fromstring(adb('exec-out','cat',path))
    finally:adb('shell','rm','-f',path)
def texts(t):return [n.get('text','') for n in t.iter('node') if n.get('text')]
def tap(t,text):
    n=next(n for n in t.iter('node') if n.get('text')==text)
    b=list(map(int,re.findall(r'\d+',n.get('bounds'))));assert b[2]>b[0] and b[3]>b[1]
    adb('shell','input','tap',(b[0]+b[2])//2,(b[1]+b[3])//2)
def main():
    b=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'));assert b['package']==PKG and b['no_internet_permission']
    out=ROOT/'evidence'/('settings-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();checks=[]
    result={'apk_sha256':b['sha256'],'package':PKG,'passed':False,'real_native_engine':False,'checks':checks}
    def save(): (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    def check(v,name):checks.append({'name':name,'passed':bool(v)});save();assert v,name
    def snapshot(name,t):
        (out/(name+'.xml')).write_bytes(ET.tostring(t,encoding='utf-8'));(out/(name+'.png')).write_bytes(adb('exec-out','screencap','-p'))
    def launch():
        adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',b['component'],'--es','screen','settings');return tree()
    try:
        t=launch();check('应用启动时' in texts(t) and '设置' in texts(t),'shipped_settings_renders');snapshot('initial',t)
        tap(t,'应用启动时');t=tree();check('选择伙伴' in texts(t),'original_start_mode_dropdown_opens');snapshot('dropdown',t)
        tap(t,'选择伙伴');t=tree();check('应用启动时' in texts(t) and '选择伙伴' in texts(t),'original_selection_callback_recomposes');snapshot('selected',t)
        t=launch();check('选择伙伴' in texts(t),'local_start_mode_survives_cold_process_restart')
        observed=set(texts(t));prior=None
        for i in range(8):
            adb('shell','input','swipe',450,1420,450,480,450);t=tree();snapshot('scroll-'+str(i),t);now=texts(t);observed.update(now)
            if now==prior:break
            prior=now
        check(not any('订阅' in s or '恢复购买' in s for s in observed),'subscription_entries_absent_without_fake_paid_state')
        check(not any('退出登录' in s or '删除账户' in s for s in observed),'vendor_account_section_absent_in_no_login_state')
        check('第三方许可证' in observed,'original_license_row_reachable')
        tap(t,'第三方许可证');t=tree();check('LiteRT (Google AI Edge)' in texts(t),'settings_original_license_action_navigates');snapshot('licenses',t)
        # The original arrow has no accessibility label; this bound was reviewed in the
        # actual screenshot and is also required to exist in the fresh tree.
        arrow=[n for n in t.iter('node') if n.get('bounds')=='[21,51][93,123]' and n.get('clickable')=='true']
        check(len(arrow)==1,'reviewed_original_back_bounds_in_fresh_tree');adb('shell','input','tap',57,87);t=tree();check('设置' in texts(t),'original_license_back_returns_to_settings');snapshot('returned',t)
        result['passed']=True
    except Exception as exc:result['error']=str(exc)[:300]
    save();print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')},ensure_ascii=False));assert result['passed']
if __name__=='__main__':main()
