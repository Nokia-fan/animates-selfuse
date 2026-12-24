"""Original shipped licenses UI: actual touch, recomposition, collapse and back."""
from pathlib import Path
import datetime,json,re,subprocess,time,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];ADB='G:/animates/work/android_toolchain/sdk/platform-tools/adb.exe';PKG='inc.animation.animate.selfuse.validation'
def adb(*args):
    p=subprocess.run([ADB,'-s','emulator-5554',*map(str,args)],capture_output=True,timeout=45)
    if p.returncode:raise RuntimeError('ADB step failed')
    return p.stdout
def tree():
    path='/sdcard/original-ui-test-'+str(time.monotonic_ns())+'.xml'
    try:adb('shell','uiautomator','dump',path);return ET.fromstring(adb('exec-out','cat',path))
    finally:adb('shell','rm','-f',path)
def tap(node):
    p=list(map(int,re.findall(r'\d+',node.get('bounds'))));assert p[2]>p[0] and p[3]>p[1];adb('shell','input','tap',(p[0]+p[2])//2,(p[1]+p[3])//2)
def body_visible(t):return any('TERMS AND CONDITIONS FOR USE' in n.get('text','') for n in t.iter('node'))
def main():
    build=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'));out=ROOT/'evidence'/('licenses-20261116-'+datetime.datetime.now().strftime('%H%M%S'));out.mkdir();checks=[]
    def check(value,name):checks.append({'name':name,'passed':bool(value)});assert value,name
    result={'source_apk_sha256':build['sha256'],'original_three_dex_unchanged':build['original_three_dex_unchanged'],'passed':False}
    try:
        adb('shell','am','start','-W','-n',build['component']);t=tree();check(any(n.get('package')==PKG for n in t.iter('node')),'original_component_in_active_window');check(not any(n.get('resource-id')=='android:id/aerr_close' for n in t.iter('node')),'system_ANR_not_blocking');check(not body_visible(t),'original_notice_initially_collapsed')
        title=next(n for n in t.iter('node') if n.get('text')=='LiteRT (Google AI Edge)');tap(title);end=time.monotonic()+15
        while time.monotonic()<end:
            t=tree()
            if body_visible(t):break
            time.sleep(.2)
        check(body_visible(t),'original_card_tap_dispatches_and_recomposes_expanded');(out/'expanded.xml').write_bytes(ET.tostring(t,encoding='utf-8'));(out/'expanded.png').write_bytes(adb('exec-out','screencap','-p'))
        tap(next(n for n in t.iter('node') if n.get('text')=='LiteRT (Google AI Edge)'));end=time.monotonic()+15
        while time.monotonic()<end:
            t=tree()
            if not body_visible(t):break
            time.sleep(.2)
        check(not body_visible(t),'original_card_can_collapse');(out/'collapsed.png').write_bytes(adb('exec-out','screencap','-p'))
        backs=[n for n in t.iter('node') if n.get('content-desc') in ['Back','返回']];check(len(backs)==1,'original_back_accessibility_control');tap(backs[0]);t=tree();check(not any(n.get('package')==PKG for n in t.iter('node')),'original_back_callback_finishes_probe');result['passed']=True
    except Exception as exc:result['error']=str(exc)[:300]
    result['checks']=checks;(out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')}));assert result['passed']
if __name__=='__main__':main()
