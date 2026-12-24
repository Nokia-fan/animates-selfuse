"""Sequential offline render acceptance. Only the fixed disposable test UID is used."""
import json,re,time,sys
import acceptance as qa
v=qa.v;OUT=qa.OUT;PKG=qa.PKG
ROLES=['Yuki','Nixie','Bot','Raccoon','Jareth','Ani','Mika','Valentine']
def main():
    assert PKG=='inc.animation.animate.selfuse.validation'
    assert qa.META['internet_permission_removed_for_offline_validation']
    report={'package':PKG,'release_sha256':qa.META['source_release']['sha256'],'all_dex_identical':qa.META['all_dex_identical_to_release'],'offline_permission_denied':False,'roles':[],'second_switch_cycle':[]}
    def save():(OUT/'bundled-characters.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    try:
        report['protected_apps_before']=qa.integrity()
        result=qa.adb('install','--no-incremental','-r',qa.META['apk']);(OUT/'install.txt').write_bytes(result);assert b'Success' in result
        package=qa.adb('shell','dumpsys','package',PKG).decode(errors='replace');assert 'android.permission.INTERNET' not in package
        report['offline_permission_denied']=True;save()
        time.sleep(2);began=time.monotonic();qa.adb('shell','am','start','-W','-n',v.COMP)
        assert qa.wait_role('Yuki',90)=='loaded';report['fresh_yuki_startup_s']=round(time.monotonic()-began,2)
        pid=qa.adb('shell','pidof',PKG).strip().decode();report['pid']=pid
        for role in ROLES:
            began=time.monotonic();qa.choose(role);loaded=qa.wait_role(role,45)=='loaded';qa.screenshot('bundled-'+role)
            row={'role':role,'loaded':loaded,'switch_s':round(time.monotonic()-began,2),'same_process':qa.adb('shell','pidof',PKG).strip().decode()==pid};report['roles'].append(row);save()
            assert loaded and row['same_process']
        for role in ROLES:
            qa.choose(role);loaded=qa.wait_role(role,35)=='loaded';report['second_switch_cycle'].append({'role':role,'loaded':loaded});save();assert loaded
        # A downloaded-only character must also cold start without an Internet permission.
        qa.choose('Ani');assert qa.wait_role('Ani',35)=='loaded';qa.adb('shell','am','force-stop',PKG);time.sleep(2)
        began=time.monotonic();qa.adb('shell','am','start','-W','-n',v.COMP);assert qa.wait_role('Ani',75)=='loaded'
        newpid=qa.adb('shell','pidof',PKG).strip().decode();assert newpid!=pid;qa.screenshot('bundled-cold-Ani')
        log=qa.adb('logcat','-d','--pid='+pid,'-s','SelfUseNative:I','Unity:W','AndroidRuntime:E','*:S').decode('utf-8',errors='replace')
        (OUT/'bundled-native.txt').write_text(log,encoding='utf-8')
        assert all('角色已载入：'+role in log for role in ROLES)
        newlog=qa.adb('logcat','-d','--pid='+newpid,'-s','SelfUseNative:I','Unity:W','AndroidRuntime:E','*:S').decode('utf-8',errors='replace');(OUT/'bundled-cold-native.txt').write_text(newlog,encoding='utf-8');assert '角色已载入：Ani' in newlog
        report['cold_ani']={'loaded':True,'pid_changed':True,'native_callback_confirmed':True,'startup_s':round(time.monotonic()-began,2)}
        report['resource_error_patterns']=sorted(set(re.findall(r'(?im)^.*(?:CRC mismatch|built for another platform|Unable to open archive|Failed to load.*bundle|FATAL EXCEPTION).*$' ,log+'\n'+newlog)))
        assert not report['resource_error_patterns']
        qa.choose('Yuki');assert qa.wait_role('Yuki',35)=='loaded'
        report['protected_apps_after']=qa.integrity();report['passed']=True;save()
        print(json.dumps({'evidence':str(OUT),'roles_loaded':len(report['roles']),'second_cycle':len(report['second_switch_cycle']),'offline':True,'cold_ani':True,'passed':True}),flush=True)
    except BaseException:
        report['passed']=False;save();raise
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
