"""Upgrade the non-debug self-use app, compare UI history hashes, remove test UID."""
from pathlib import Path
import argparse,hashlib,json,subprocess,time,sys,zipfile
import acceptance as qa
v=qa.v;ROOT=qa.ROOT;OUT=qa.OUT;BASE='inc.animation.animate.selfuse'
def summary():
    tree=qa.fresh_dump();values={n.get('content-desc'):n.get('text','') for n in tree.iter('node') if n.get('content-desc') in ['selfuse-engine','selfuse-chat']}
    if 'selfuse-chat' not in values:raise RuntimeError('Self-use conversation UI absent')
    return {'engine':values.get('selfuse-engine',''),'chat_sha256':hashlib.sha256(values['selfuse-chat'].encode()).hexdigest(),'chat_characters':len(values['selfuse-chat'])}
def loaded(timeout=50):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        s=summary()
        if s['engine'].startswith('角色已载入：'):return s
        time.sleep(.5)
    raise TimeoutError('Release native character not ready')
def config_summary():
    v.click('selfuse-settings');tree=qa.fresh_dump();nodes={n.get('content-desc'):n for n in tree.iter('node') if n.get('content-desc','').startswith('config-')}
    base=nodes['config-API 基础地址'].get('text','');model=nodes['config-模型'].get('text','');key=nodes['config-API Key（仅本机加密保存）']
    result={'base_sha256':hashlib.sha256(base.encode()).hexdigest(),'model_sha256':hashlib.sha256(model.encode()).hexdigest(),'key_nonempty':bool(key.get('text','')),'key_field_masked':key.get('password')=='true'}
    qa.tap(next(n for n in tree.iter('node') if n.get('resource-id')=='android:id/button2'));return result
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--postcheck',action='store_true');args=parser.parse_args()
    latest=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'));apk=Path(latest['apk']);report=json.loads((OUT/'final-release.json').read_text(encoding='utf-8')) if args.postcheck else {'new_apk_sha256':latest['sha256']}
    v.PKG=BASE;v.COMP=BASE+'/local.animates.selfuse.SelfUseActivity'
    try:
        if not args.postcheck:
            qa.adb('shell','am','start','-W','-n',v.COMP);before=loaded();report['before']=before
            unsent=qa.text('selfuse-input');assert unsent in ('','和角色说点什么'),'Existing unsent draft must be preserved before upgrading'
            report['no_unsent_input_before_upgrade']=True;report['config_before']=config_summary()
            result=qa.adb('install','--no-incremental','-r',apk).decode(errors='replace');(OUT/'release-update.txt').write_text(result,encoding='utf-8');assert 'Success' in result
            time.sleep(2)
            qa.adb('shell','am','start','-W','-n',v.COMP);after=loaded();report['after']=after;report['config_after']=config_summary();assert report['config_before']==report['config_after'];report['api_configuration_preserved']=True
            if before['engine']==after['engine']:assert before['chat_sha256']==after['chat_sha256'];report['same_role_history_preserved']=True
            else:report['selected_role_changed']=True
        else:
            assert summary()['chat_sha256']==report['after']['chat_sha256'];assert config_summary()==report['config_after'];assert report['api_configuration_preserved']
        package=qa.adb('shell','dumpsys','package',BASE).decode(errors='replace');flags=next(x for x in package.splitlines() if x.strip().startswith('flags=['));assert 'DEBUGGABLE' not in flags and ('versionCode='+str(latest.get('version_code',697402))+' ') in package
        denied=subprocess.run([str(v.ADB),'-s','emulator-5554','shell','run-as',BASE,'id'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
        assert denied.returncode!=0 and b'not debuggable' in (denied.stdout+denied.stderr).lower()
        # Scan exact current host key without printing/copying configuration.
        config=json.loads((ROOT.parents[1]/'work/bridge_config.json').read_text(encoding='utf-8-sig'));key=config['llm_api_key'].encode()
        with zipfile.ZipFile(apk) as z:
            assert not key or key not in z.read('classes4.dex');assert not any(n.endswith('.p12') or 'selfuse-private' in n for n in z.namelist())
        with apk.open('rb') as f:
            tail=b''
            for part in iter(lambda:f.read(1048576),b''):
                assert not key or key not in tail+part;tail=part[-len(key):] if key else b''
        report.update(release_updated=True,debuggable=False,run_as_denied=True,secret_not_embedded=True,real_api_request_sent_from_existing_user_history=False)
    finally:
        if qa.adb('shell','pm','path',qa.PKG,check=False).strip():qa.adb('uninstall',qa.PKG,check=False)
        report['validation_package_removed']=not qa.adb('shell','pm','path',qa.PKG,check=False).strip()
        qa.adb('reverse','--remove',f'tcp:{qa.PORT}',check=False)
        (OUT/'final-release.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    assert report['validation_package_removed'];integrity=qa.integrity(final=True);report['final_fidelity']=integrity;(OUT/'final-release.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'evidence':str(OUT),'release_updated':True,'history_preserved':report.get('same_role_history_preserved'),'validation_removed':True,'debuggable':False}))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
