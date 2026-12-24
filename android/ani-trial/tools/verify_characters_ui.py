"""Eight original selector callbacks, cancellation and character-isolated draft persistence."""
from pathlib import Path
import datetime,json,re,subprocess,time,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];PKG='inc.animation.animate.selfuse.validation';ADB='G:/animates/work/android_toolchain/sdk/platform-tools/adb.exe'
NAMES={'Yuki':'由纪','Ani':'阿妮','Valentine':'瓦伦丁','Mika':'米卡','Jareth':'杰瑞斯','Nixie':'妮克茜','Bot':'克拉特','Raccoon':'本尼'}
def adb(*args):
    p=subprocess.run([ADB,'-s','emulator-5554',*map(str,args)],capture_output=True,timeout=60);assert not p.returncode,'ADB failed';return p.stdout
def tree():
    path='/sdcard/character-qa-'+str(time.monotonic_ns())+'.xml'
    try:adb('shell','uiautomator','dump',path);return ET.fromstring(adb('exec-out','cat',path))
    finally:adb('shell','rm','-f',path)
def bounds(n):return list(map(int,re.findall(r'\d+',n.get('bounds'))))
def tap(n):
    b=bounds(n);assert b[2]>b[0] and b[3]>b[1];adb('shell','input','tap',(b[0]+b[2])//2,(b[1]+b[3])//2)
def text(t,label):return next(n for n in t.iter('node') if n.get('text')==label)
def gear(t):return next(n for n in t.iter('node') if n.get('clickable')=='true' and n.get('bounds')=='[21,51][93,123]')
def role():
    exists=subprocess.run([ADB,'-s','emulator-5554','shell','run-as',PKG,'test','-e','shared_prefs/selfuse_config.xml'],capture_output=True,timeout=30)
    if exists.returncode==1:return 'Yuki' # The original local default precedes the first saved choice.
    assert exists.returncode==0,'Cannot inspect QA profile'
    data=adb('exec-out','run-as',PKG,'cat','shared_prefs/selfuse_config.xml');return next((n.text for n in ET.fromstring(data) if n.get('name')=='character'),'Yuki')
def avatar(t,name):
    label=next(n for n in t.iter('node') if n.get('text')==NAMES[name] and bounds(n)[1]>1400);b=bounds(label);x=(b[0]+b[2])//2
    return next(n for n in t.iter('node') if n.get('clickable')=='true' and bounds(n)[0]<=x<=bounds(n)[2] and 0<=b[1]-bounds(n)[3]<30 and bounds(n)[1]>1300)
def preview(t,name):return any(n.get('text')==NAMES[name] and bounds(n)[1]<1400 for n in t.iter('node')) and any(n.get('text')=='切换' for n in t.iter('node'))
def main():
    build=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'));assert build['client_probe'] and not build['native_payload'];out=ROOT/'evidence'/('characters-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();checks=[];result={'source_sha256':build['sha256'],'passed':False,'original_selector':True,'native_scenes_tested':False,'provider_calls':0,'checks':checks}
    def save():(out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    def check(v,name):checks.append({'name':name,'passed':bool(v)});save();assert v,name
    def snap(name,t):(out/(name+'.xml')).write_bytes(ET.tostring(t,encoding='utf-8'));(out/(name+'.png')).write_bytes(adb('exec-out','screencap','-p'))
    def settings():
        t=tree();tap(gear(t));t=tree();check(any(n.get('text')=='设置' for n in t.iter('node')),'original_settings_route_active');return t
    def selector(t):tap(text(t,'切换伙伴'));return tree()
    try:
        path=adb('shell','pm','path',PKG).decode().strip().removeprefix('package:');check(adb('shell','sha256sum',path).decode().split()[0]==build['sha256'],'installed_source_matches')
        adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',build['component'],'--es','screen','conversation');t=tree();inp=next(n for n in t.iter('node') if n.get('class')=='android.widget.EditText');check(inp.get('text','') in ['', 'draftYuki'],'only_expected_fixture_draft_present')
        if not inp.get('text'):tap(inp);adb('shell','input','text','draftYuki');adb('shell','input','keyevent','4')
        t=selector(settings());check(role()=='Yuki','initial_role_unchanged')
        check(all(any(n.get('text')==NAMES[name] for n in t.iter('node')) for name in ['Yuki','Nixie','Bot','Raccoon','Jareth','Ani','Mika','Valentine']),'all_eight_original_selector_cards_present');check(all(any(n.get('text')==v for n in t.iter('node')) for v in ['咖啡','EVA','罗马帝国','乐高','玛丽珍鞋','雪车']),'Yuki_reference_tags_displayed');check(any('像枕头一样柔软' in n.get('text','') for n in t.iter('node')),'Yuki_reference_intro_displayed');tap(avatar(t,'Mika'));t=tree();check(preview(t,'Mika'),'original_preview_changes_selected_card');snap('mika-preview',t);adb('shell','input','keyevent','4');t=tree();check(role()=='Yuki' and any(n.get('text')=='设置' for n in t.iter('node')),'system_back_cancels_preview_without_persisting_role')
        for name in ['Mika','Nixie','Bot','Raccoon','Jareth','Ani','Valentine','Yuki']:
            t=selector(t);tap(avatar(t,name));t=tree();check(preview(t,name),'original_preview_'+name);snap('preview-'+name,t);tap(text(t,'切换'));t=tree();check(role()==name,'original_confirm_persists_'+name)
            if name=='Mika':check(not any(n.get('class')=='android.widget.EditText' and 'draftYuki' in n.get('text','') for n in t.iter('node')),'new_role_does_not_inherit_previous_draft')
            t=settings();check(any(n.get('text')==NAMES[name] for n in t.iter('node')),'settings_caption_tracks_'+name)
        adb('shell','input','keyevent','4');t=tree();check(any(n.get('class')=='android.widget.EditText' and n.get('text')=='draftYuki' for n in t.iter('node')),'original_role_draft_restored_after_eight_switches');snap('draft-restored',t)
        adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',build['component'],'--es','screen','conversation');t=tree();check(role()=='Yuki' and any(n.get('class')=='android.widget.EditText' and n.get('text')=='draftYuki' for n in t.iter('node')),'role_and_draft_survive_cold_process');result['passed']=True
    except Exception as e:result['error']=type(e).__name__+': '+str(e)[:200]
    save();print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')},ensure_ascii=False));assert result['passed']
if __name__=='__main__':main()
