"""Exercise the private restart button in disposable validation UID only."""
import hashlib,json,time,sys
import acceptance as q
def main():
    assert q.PKG=='inc.animation.animate.selfuse.validation'
    q.adb('shell','am','start','-W','-n',q.v.COMP)
    role=q.current_config().get('character','Yuki');assert q.wait_role(role,90)=='loaded'
    q.v.click('selfuse-input');q.adb('shell','input','keycombination','113','29');q.adb('shell','input','text','QA_RESTART_DRAFT');q.adb('shell','input','keyevent','4')
    before=q.history(role);cfg=q.current_config();old=q.adb('shell','pidof',q.PKG).strip()
    q.v.click('selfuse-restart');time.sleep(3);assert q.wait_role(role,90)=='loaded'
    new=q.adb('shell','pidof',q.PKG).strip();assert new and old!=new and q.history(role)==before and q.current_config()==cfg
    assert q.text('selfuse-input')=='QA_RESTART_DRAFT'
    result={'passed':True,'source_release_sha256':q.META['source_release']['sha256'],'test_uid_only':True,'old_process_replaced':True,'history_preserved':True,'configuration_preserved':True,'draft_preserved':True,'native_role_loaded_after_restart':role,'data_cleared':False}
    (q.OUT/'private-restart.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
