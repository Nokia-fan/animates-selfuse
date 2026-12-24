"""Verify the disposable v4->v5 upgrade, then reset only that synthetic test UID."""
import json,hashlib,subprocess,time,sys
import acceptance as q
from verify_usability import database_query
def main():
    assert q.PKG=='inc.animation.animate.selfuse.validation';before=q.history();personas=database_query('SELECT character,prompt FROM personas ORDER BY character');appearance=q.adb('exec-out','run-as',q.PKG,'cat','shared_prefs/selfuse_appearance.xml',check=False)
    result=subprocess.run([str(q.v.ADB),'-s','emulator-5554','install','--no-incremental','-r',q.META['apk']],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180);(q.OUT/'install.txt').write_bytes(result.stdout);assert result.returncode==0 and b'Success' in result.stdout
    time.sleep(2);q.adb('shell','am','start','-W','-n',q.v.COMP);assert q.wait_role('Yuki',90)=='loaded';assert q.history()==before and database_query('SELECT character,prompt FROM personas ORDER BY character')==personas
    after=q.adb('exec-out','run-as',q.PKG,'cat','shared_prefs/selfuse_appearance.xml',check=False);assert hashlib.sha256(after).digest()==hashlib.sha256(appearance).digest()
    record={'test_uid_only':True,'source_release_sha256':q.META['source_release']['sha256'],'sqlite_history_preserved':True,'message_count':len(before),'persona_preserved':True,'appearance_preferences_preserved':True,'real_user_data_used':False,'reset_after_upgrade_test':False}
    assert b'Success' in q.adb('shell','pm','clear',q.PKG);record['reset_after_upgrade_test']=True;(q.OUT/'validation-upgrade.json').write_text(json.dumps(record,indent=2),encoding='utf-8');print(json.dumps(record))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
