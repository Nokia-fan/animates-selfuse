"""Eight actual original selector UI routes with fresh native role callback per choice."""
from pathlib import Path
import datetime,json,re,time,xml.etree.ElementTree as ET
from verify_settings import adb,tree,texts,tap,PKG
ROOT=Path(__file__).resolve().parents[1]
def main():
    b=json.loads((ROOT/'build/latest.json').read_text());assert b['native_payload'] and b['package']==PKG
    out=ROOT/'evidence'/('selector-native-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();result={'passed':False,'source_sha256':b['sha256'],'provider_calls':0,'checks':[]};pid=adb('shell','pidof',PKG).decode().strip()
    def save():(out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    def check(v,n):result['checks'].append({'name':n,'passed':bool(v)});save();assert v,n
    def logs():return adb('logcat','-d','--pid='+pid,'-s','SelfUseNative:I').decode('utf-8',errors='replace')
    try:
        rows=json.loads((ROOT/'resources/character-catalog.json').read_text(encoding='utf-8'))['characters'];roles=rows[1:]+rows[:1]
        for row in roles:
            role,name=row['id'],row['name'];marker='角色已载入：'+role;before=logs().count(marker);t=tree();check(any(n.get('class')=='android.widget.EditText' for n in t.iter('node')),role+'_starts_in_original_conversation');adb('shell','input','tap',57,87);t=tree();tap(t,'切换伙伴');t=tree()
            label=next(n for n in t.iter('node') if n.get('text')==name);bounds=lambda n:list(map(int,re.findall(r'\d+',n.get('bounds'))));lb=bounds(label);x=(lb[0]+lb[2])//2
            buttons=[bounds(n) for n in t.iter('node') if n.get('clickable')=='true' and bounds(n)[0]<=x<=bounds(n)[2] and 0<=lb[1]-bounds(n)[3]<40]
            assert len(buttons)==1,'Reviewed circular avatar immediately above role label';v=buttons[0];adb('shell','input','tap',(v[0]+v[2])//2,(v[1]+v[3])//2);t=tree();check('切换' in texts(t),role+'_actual_selector_choice_enabled');tap(t,'切换');deadline=time.monotonic()+90
            while time.monotonic()<deadline:
                log=logs()
                if log.count(marker)>before:break
                time.sleep(2)
            check(log.count(marker)>before,role+'_fresh_original_JNI_loaded_callback');t=tree();(out/(role+'.xml')).write_bytes(ET.tostring(t,encoding='utf-8'));(out/(role+'.png')).write_bytes(adb('exec-out','screencap','-p'));check(any(n.get('class')=='android.widget.EditText' for n in t.iter('node')),role+'_returns_original_chat_input')
            print(json.dumps({'role':role,'passed':True}),flush=True)
        result['passed']=True
    except Exception as e:result['error']=str(e)[:300]
    finally:save()
    print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')}),flush=True);assert result['passed']
if __name__=='__main__':main()
