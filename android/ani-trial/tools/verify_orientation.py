"""Restore original tablet orientation policy and verify original UI rotates; restores device settings."""
from pathlib import Path
import datetime,json,struct,time,xml.etree.ElementTree as ET
from verify_settings import adb,tree,texts,tap,PKG
ROOT=Path(__file__).resolve().parents[1]
def main():
    b=json.loads((ROOT/'build/latest.json').read_text());assert b['package']==PKG
    out=ROOT/'evidence'/('orientation-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();result={'passed':False,'checks':[],'source_sha256':b['sha256'],'native_payload':b['native_payload']}
    before={k:adb('shell','settings','get','system',k).decode().strip() for k in ['accelerometer_rotation','user_rotation']}
    def check(v,n):result['checks'].append({'name':n,'passed':bool(v)});assert v,n
    def state(name):
        t=tree();(out/(name+'.xml')).write_bytes(ET.tostring(t,encoding='utf-8'));png=adb('exec-out','screencap','-p');(out/(name+'.png')).write_bytes(png);return t,struct.unpack('>II',png[16:24])
    try:
        if b['native_payload']:
            t=tree();assert any(n.get('class')=='android.widget.EditText' for n in t.iter('node')),'Start native test from original conversation';adb('shell','input','tap',57,87)
        else:
            adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',b['component'],'--es','screen','settings')
        adb('shell','settings','put','system','accelerometer_rotation',0);adb('shell','settings','put','system','user_rotation',0)
        time.sleep(1);t,dim=state('landscape');check(dim[0]>dim[1],'sw600dp_original_settings_really_landscape');check('设置' in texts(t) and '切换伙伴' in texts(t),'original_settings_remains_usable_after_rotation')
        for _ in range(6):
            if '应用启动时' in texts(t):break
            adb('shell','input','swipe',800,780,800,300,350);t=tree()
        tap(t,'应用启动时');t=tree();check('选择伙伴' in texts(t),'original_dropdown_interactive_in_landscape');adb('shell','input','keyevent','4')
        adb('shell','settings','put','system','user_rotation',3);time.sleep(1);t,dim=state('portrait');check(dim[1]>dim[0],'returns_portrait_without_crash');check('设置' in texts(t),'original_screen_survives_return_rotation')
        if b['native_payload']:
            adb('shell','input','tap',57,87);adb('shell','settings','put','system','user_rotation',0);time.sleep(1);t,dim=state('native-conversation-landscape');check(dim[0]>dim[1] and any(n.get('class')=='android.widget.EditText' for n in t.iter('node')),'original_native_conversation_survives_landscape')
        result['passed']=True
    except Exception as e:result['error']=str(e)[:300]
    finally:
        for k,v in before.items():adb('shell','settings','delete','system',k) if v=='null' else adb('shell','settings','put','system',k,v)
        result['device_rotation_restored']=all(adb('shell','settings','get','system',k).decode().strip()==v for k,v in before.items());(out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')}),flush=True);assert result['passed'] and result['device_rotation_restored']
if __name__=='__main__':main()
