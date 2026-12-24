"""Install completed native probe serially; require a new PID and original JNI callback."""
from pathlib import Path
import datetime,json,subprocess,time,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];PKG='inc.animation.animate.selfuse.validation';ADB='G:/animates/work/android_toolchain/sdk/platform-tools/adb.exe'
def adb(*args,timeout=60,check=True):
    p=subprocess.run([ADB,'-s','emulator-5554',*map(str,args)],capture_output=True,timeout=timeout)
    if check and p.returncode:raise RuntimeError('ADB step failed: '+str(args[0]))
    return p.stdout
def main():
    build=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'));assert build['native_payload'] and build['package']==PKG
    out=ROOT/'evidence'/('native-ui-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();result={'source_sha256':build['sha256'],'passed':False,'native_callback':False,'frame_reviewed':False,'main_app_modified':False,'checks':[]}
    def save():(out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    def check(v,n):result['checks'].append({'name':n,'passed':bool(v)});save();assert v,n
    try:
        print(json.dumps({'phase':'installing_completed_native_build','evidence':str(out)}),flush=True);start=time.monotonic();installed=adb('install','--no-incremental','-r',build['apk'],timeout=600);check(b'Success' in installed,'native_probe_installed');result['install_seconds']=round(time.monotonic()-start,2)
        adb('shell','am','force-stop',PKG);check(not adb('shell','pidof',PKG,check=False).strip(),'previous_QA_process_stopped');start=time.monotonic();launch=adb('shell','am','start','-W','-n',build['component'],'--es','screen','conversation',timeout=90);(out/'launch.txt').write_bytes(launch)
        pid=adb('shell','pidof',PKG,check=False).strip().decode();check(pid.isdigit(),'fresh_QA_process_exists');result['pid']=int(pid);save();print(json.dumps({'phase':'waiting_original_scene_callback','pid':int(pid),'install_seconds':result['install_seconds']}),flush=True)
        log=b'';deadline=time.monotonic()+100
        while time.monotonic()<deadline:
            if adb('shell','pidof',PKG,check=False).strip().decode()!=pid:break
            log=adb('logcat','-d','--pid='+pid,'-s','SelfUseNative:I','AndroidRuntime:E')
            if '角色已载入：Yuki'.encode() in log:result['native_callback']=True;break
            if b'FATAL EXCEPTION' in log:break
            time.sleep(2)
        (out/'safe-native-log.txt').write_bytes(log);result['load_seconds']=round(time.monotonic()-start,2);save()
        (out/'scene.png').write_bytes(adb('exec-out','screencap','-p'))
        path='/sdcard/native-ui-'+str(time.monotonic_ns())+'.xml'
        try:adb('shell','uiautomator','dump',path);raw=adb('exec-out','cat',path);(out/'scene.xml').write_bytes(raw)
        finally:adb('shell','rm','-f',path)
        check(result['native_callback'],'original_JNI_character_loaded_callback');check(any(n.get('package')==PKG for n in ET.fromstring(raw).iter('node')),'original_Compose_app_remains_foreground');check(not any(n.get('resource-id')=='android:id/aerr_close' for n in ET.fromstring(raw).iter('node')),'no_system_ANR_overlay');result['passed']=True
    except Exception as e:result['error']=type(e).__name__+': '+str(e)[:300]
    save();print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error'),'frame_reviewed':False},ensure_ascii=False),flush=True);assert result['passed']
if __name__=='__main__':main()
