"""Own persona persistence, archive browsing and current-role startup; QA only."""
from pathlib import Path
import datetime,json,re,sqlite3,xml.etree.ElementTree as ET
from verify_settings import adb,tree,texts,tap,PKG
ROOT=Path(__file__).resolve().parents[1]
def main():
    b=json.loads((ROOT/'build/latest.json').read_text());assert b['package']==PKG and b['client_probe'] and not b['native_payload']
    out=ROOT/'evidence'/('local-data-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();result={'passed':False,'checks':[],'source_sha256':b['sha256'],'real_provider':False}
    def save():(out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    def check(v,n):result['checks'].append({'name':n,'passed':bool(v)});save();assert v,n
    def snap(n,t):(out/(n+'.xml')).write_bytes(ET.tostring(t,encoding='utf-8'));(out/(n+'.png')).write_bytes(adb('exec-out','screencap','-p'))
    def launch(screen=None):
        adb('shell','am','force-stop',PKG);args=['shell','am','start','-W','-n',b['component']]
        if screen:args+=['--es','screen',screen]
        adb(*args);return tree()
    def mobile():
        t=launch('settings')
        for _ in range(8):
            if '手机功能与本机资料' in texts(t):break
            adb('shell','input','swipe',450,1400,450,430,350);t=tree()
        tap(t,'手机功能与本机资料');return tree()
    try:
        adb('install','--no-incremental','-r',b['apk']);t=mobile();check('角色设定' in texts(t) and '本机聊天记录' in texts(t),'local_data_entries_reachable')
        tap(t,'角色设定');t=tree();check(any('不是已恢复的原厂隐藏人设' in x for x in texts(t)),'persona_provenance_explicit')
        n=next(n for n in t.iter('node') if n.get('class')=='android.widget.EditText');bounds=list(map(int,re.findall(r'\d+',n.get('bounds'))));adb('shell','input','tap',(bounds[0]+bounds[2])//2,(bounds[1]+bounds[3])//2)
        adb('shell','input','keyevent','KEYCODE_MOVE_END');adb('shell','input','keyevent','--longpress','KEYCODE_DEL');adb('shell','input','text','FICTIONAL_PERSONA_LOCAL_QA');adb('shell','input','keyevent','4');t=tree();tap(t,'保存')
        t=mobile();tap(t,'角色设定');t=tree();snap('persona-reopened',t);check(any('FICTIONAL_PERSONA_LOCAL_QA' in x for x in texts(t)),'persona_survives_real_process_restart');tap(t,'取消')
        t=mobile();tap(t,'本机聊天记录');t=tree();snap('archive',t);check(any('本机聊天记录（共' in x for x in texts(t)),'current_role_local_archive_opens');tap(t,'关闭')
        t=launch('settings');tap(t,'应用启动时');t=tree();tap(t,'选择伙伴');t=launch();snap('startup-current-role',t);check('选择' in texts(t),'startup_current_role_is_selectable');tap(t,'选择');t=tree();snap('startup-conversation',t);check(any(n.get('class')=='android.widget.EditText' for n in t.iter('node')),'startup_current_role_button_enters_original_conversation')
        result['passed']=True
    except Exception as e:result['error']=str(e)[:300]
    finally:save()
    print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')},ensure_ascii=False),flush=True);assert result['passed']
if __name__=='__main__':main()
