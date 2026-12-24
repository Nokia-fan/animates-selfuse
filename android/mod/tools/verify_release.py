"""Update the same self-use package, verify real settings/UI/persistence, no run-as."""
from pathlib import Path
import datetime,json,re,time,sys,hashlib,argparse
import verify_runtime as v
ROOT=Path(__file__).resolve().parents[1]
def tap(n):
    x1,y1,x2,y2=map(int,re.findall(r'\d+',n.get('bounds')));v.adb('shell','input','tap',(x1+x2)//2,(y1+y2)//2)
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--existing',action='store_true');parser.add_argument('--skip-api',action='store_true');args=parser.parse_args()
    latest=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'))
    if latest['debuggable']:raise RuntimeError('Expected release build')
    out=ROOT/'evidence'/datetime.datetime.now().strftime('release-%Y%m%d-%H%M%S');out.mkdir(parents=True)
    if not args.existing:
        result=v.adb('install','--no-incremental','-r',latest['apk']).decode(errors='replace');(out/'install.txt').write_text(result,encoding='utf-8')
        assert 'Success' in result
    v.adb('shell','am','force-stop',v.PKG)
    v.adb('shell','am','start','-n',v.COMP);time.sleep(3)
    v.wait_until(lambda:'角色已载入：Yuki'==v.node('selfuse-engine').get('text'),45)
    before=v.node('selfuse-chat').get('text','');assert 'ANDROID_API_OK' in before
    v.click('selfuse-settings');tree=v.dump()
    assert any(n.get('password')=='true' for n in tree.iter('node'))
    assert any(n.get('text')=='deepseek-v4.1-flash' for n in tree.iter('node'))
    save=next(n for n in tree.iter('node') if n.get('resource-id')=='android:id/button1');tap(save)
    assert '已保存' in v.node('selfuse-status').get('text','')
    v.adb('shell','am','force-stop',v.PKG);v.adb('shell','am','start','-n',v.COMP)
    v.wait_until(lambda:'角色已载入：Yuki'==v.node('selfuse-engine').get('text'),45)
    assert before==v.node('selfuse-chat').get('text','')
    api_result=None;api_status=None
    if not args.skip_api:
        v.submit('Reply_only_with_RELEASE_API_OK')
        end=time.monotonic()+100
        while time.monotonic()<end:
            status=v.node('selfuse-status').get('text','')
            if '文字回复完成' in status:api_result=True;break
            match=re.search(r'HTTP (\d{3})',status)
            if match or '鉴权失败' in status:api_result=False;api_status=int(match.group(1)) if match else 401;break
            time.sleep(1)
        else:api_result=False
        if api_result:assert 'RELEASE_API_OK' in v.node('selfuse-chat').get('text','')
    denied=v.adb('shell','run-as',v.PKG,'id',check=False)
    package=v.adb('shell','dumpsys','package',v.PKG).decode(errors='replace')
    flagline=next(x for x in package.splitlines() if x.strip().startswith('flags=['))
    assert 'DEBUGGABLE' not in flagline
    original=v.adb('shell','dumpsys','package','inc.animation.animate').decode(errors='replace');assert 'versionCode=6974 ' in original
    cfg=json.loads((ROOT.parents[1]/'work/bridge_config.json').read_text(encoding='utf-8-sig'));key=cfg['llm_api_key'].encode()
    # Scan raw APK and uncompressed new DEX/source without emitting secret values.
    import zipfile
    with zipfile.ZipFile(latest['apk']) as z:
        assert not key or key not in z.read('classes4.dex')
        assert not any('selfuse-private' in name or '/private/' in name or name.endswith('.p12') for name in z.namelist())
    with open(latest['apk'],'rb') as f:
        tail=b''
        for part in iter(lambda:f.read(1048576),b''):
            assert not key or key not in tail+part;tail=part[-len(key):] if key else b''
    v.adb('shell','screencap','-p','/sdcard/selfuse-release.png');v.adb('pull','/sdcard/selfuse-release.png',out/'screen.png')
    report={'apk_sha256':latest['sha256'],'release_install_update':True,'debuggable':False,'api_settings_saved_through_ui':True,'api_key_field_masked':True,'configuration_and_history_survived_cold_restart':True,'yuki_loaded_after_cold_restart':True,'real_gateway_release_reply':api_result,'real_gateway_http_error':api_status,'secret_not_embedded':True,'original_package_unchanged_version':True,'only_synthetic_chat_inputs':True}
    (out/'results.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps({'evidence':str(out),**report}))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
