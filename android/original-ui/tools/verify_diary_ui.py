"""Original diary page -> actual PersonalStore; fictional QA records only."""
from pathlib import Path
import datetime,json,re,subprocess,time,xml.etree.ElementTree as ET
from verify_conversation_ui import adb,tree,visible,PKG
ROOT=Path(__file__).resolve().parents[1]
def main():
    build=json.loads((ROOT/'build/latest.json').read_text());probe=json.loads((ROOT/'build/diary-probe-latest.json').read_text())
    assert build['package']==PKG=='inc.animation.animate.selfuse.validation'
    out=ROOT/'evidence'/('diary-functional-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir()
    result={'passed':False,'synthetic_only':True,'provider_calls':0,'source_sha256':build['sha256'],'checks':[]}
    def save():(out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    def check(ok,name):result['checks'].append({'name':name,'passed':bool(ok)});save();assert ok,name
    def snapshot(name,t):
        (out/(name+'.xml')).write_bytes(ET.tostring(t,encoding='utf-8'));(out/(name+'.png')).write_bytes(adb('exec-out','screencap','-p'))
    def instrument(phase,role=None):
        adb('shell','am','force-stop',PKG)
        args=['shell','am','instrument','-w','-e','phase',phase]
        if role:args+=['-e','character',role]
        args+=['local.animates.originalui.tests/local.animates.originalui.tests.DiaryInstrumentation']
        data=adb(*args).decode('utf-8',errors='replace');(out/(phase+'-'+str(role)+'.txt')).write_text(data,encoding='utf-8')
        assert 'INSTRUMENTATION_CODE: -1' in data,data[-500:]
        return json.loads(re.search(r'INSTRUMENTATION_RESULT: receipt=(.+)',data).group(1))
    def launch_diary():
        adb('shell','am','start','-W','-n',build['component'],'--es','screen','conversation');t=tree()
        # Existing original diary control, verified in prior screenshots.
        adb('shell','input','tap',843,87);return tree()
    def tap_text(t,label):
        n=next(n for n in t.iter('node') if label in n.get('text',''));b=list(map(int,re.findall(r'\d+',n.get('bounds'))));adb('shell','input','tap',(b[0]+b[2])//2,(b[1]+b[3])//2)
    try:
        adb('install','--no-incremental','-r',probe['apk']);adb('shell','am','force-stop',PKG);adb('shell','pm','clear',PKG)
        initial=instrument('seed');check(len(initial['Yuki'])==1 and len(initial['Ani'])==1,'actual_storage_api_creates_two_role_fixtures');check(initial['shared']=='','fixtures_not_shared')
        t=launch_diary();snapshot('yuki-list',t);check(visible(t,'Yuki diary fixture'),'original_diary_displays_saved_title');check(not visible(t,'Ani diary fixture'),'other_role_absent_from_list')
        tap_text(t,'Yuki diary fixture');t=tree();snapshot('yuki-opened',t);check(visible(t,'Synthetic diary body for Yuki UI verification.'),'original_opened_entry_displays_body')
        adb('shell','input','keyevent','4');t=tree();snapshot('back',t);check(visible(t,'由纪'),'back_keeps_original_diary_route')
        inspected=instrument('inspect');check(inspected['Yuki'][0]['read_ms']>initial['Yuki'][0]['read_ms'],'opening_marks_current_role_read');check(inspected['Ani'][0]['read_ms']==initial['Ani'][0]['read_ms'],'other_role_read_state_unchanged');check(inspected['Yuki'][0]['send_to_api']==0 and inspected['shared']=='','reading_does_not_grant_sharing')
        instrument('inspect','Ani');t=launch_diary();snapshot('ani-list',t);check(visible(t,'Ani diary fixture') and not visible(t,'Yuki diary fixture'),'cold_launch_role_isolation_in_original_UI')
        instrument('inspect','Yuki');result['passed']=True
    except Exception as e:result['error']=str(e)[:500]
    finally:save()
    print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')},ensure_ascii=False),flush=True)
    assert result['passed']
if __name__=='__main__':main()
