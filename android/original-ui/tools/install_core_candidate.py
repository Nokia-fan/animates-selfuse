"""Install fixed QA candidate after closing old task, await real fresh native readiness."""
from pathlib import Path
import datetime,json,subprocess,time
from verify_business_blackbox import tree,PKG
R=Path(__file__).resolve().parents[1];ADB='G:/animates/work/android_toolchain/sdk/platform-tools/adb.exe'
def run(*args,timeout=30,check=True):
    p=subprocess.run([ADB,'-s','emulator-5554',*map(str,args)],capture_output=True,timeout=timeout)
    if check and p.returncode:raise RuntimeError('ADB '+str(args[0])+' failed')
    return p.stdout
def main():
    b=json.loads((R/'build/latest.json').read_text());assert b['package']==PKG and b['native_payload'];out=R/'evidence'/('core-install-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();result={'passed':False,'source_sha256':b['sha256'],'formal_app_untouched':True}
    try:
        old=run('shell','pidof',PKG,check=False).decode().strip()
        if old:
            assert old.isdigit();run('shell','run-as',PKG,'kill','-9',old)
        run('shell','am','force-stop',PKG)
        start=time.monotonic();raw=run('install','--no-incremental','-r',b['apk'],timeout=600);assert b'Success' in raw;result['install_seconds']=round(time.monotonic()-start,2);print(json.dumps({'phase':'installed','seconds':result['install_seconds']}),flush=True)
        start=time.monotonic();(out/'launch.txt').write_bytes(run('shell','am','start','-n',b['component'],'--es','screen','conversation'));end=time.monotonic()+240;pid='';ready=False
        while time.monotonic()<end:
            pid=run('shell','pidof',PKG,check=False).decode().strip()
            if pid.isdigit() and pid!=old:
                log=run('logcat','-d','--pid='+pid,'-s','SelfUseNative:I').decode('utf-8',errors='replace')
                if '角色已载入：Yuki' in log:
                    t=tree();ready=any(n.get('class')=='android.widget.EditText' for n in t.iter('node'))
                    if ready:(out/'native.log').write_text(log,encoding='utf-8');break
            time.sleep(1)
        result.update(new_pid=pid,old_pid=old,launch_seconds=round(time.monotonic()-start,2),native_and_UI_ready=ready,within_120_second_startup=round(time.monotonic()-start,2)<=120);assert ready,'Fresh native/UI readiness not observed'
        (out/'scene.png').write_bytes(run('exec-out','screencap','-p'));result['passed']=True
    except Exception as e:result['error']=str(e)[:300]
    (out/'results.json').write_text(json.dumps(result,indent=2));print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')}),flush=True);assert result['passed']
if __name__=='__main__':main()
