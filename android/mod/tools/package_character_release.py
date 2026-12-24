"""Ship v3 companion documentation, sources and nonprivate resource receipts."""
from pathlib import Path
import datetime,hashlib,json,shutil,sys,zipfile
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    build=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'));meta=json.loads((ROOT/'build/validation-latest.json').read_text(encoding='utf-8'));qa=Path(meta['output']);out=Path(build['apk']).parent
    final=json.loads((qa/'final-release.json').read_text(encoding='utf-8'));runtime=json.loads((qa/'bundled-characters.json').read_text(encoding='utf-8'))
    visual=json.loads((qa/'visual-review.json').read_text(encoding='utf-8'));assert len(visual['screenshots'])==8 and all(x['matching_character_visible'] and not x['whole_model_magenta_or_blank'] for x in visual['screenshots'])
    assert runtime['passed'] and final['release_updated'] and final['validation_package_removed'] and final['api_configuration_preserved'] and final['same_role_history_preserved']
    assert build['version_code']==697403 and not build['debuggable'] and sha(Path(build['apk']))==build['sha256']
    for name,h in build['source_sha256'].items():assert sha(ROOT/name)==h
    mapping={};shared=PROJECT/'work/mod_workspace/docs';docs=ROOT/'docs'
    for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:
        src=PROJECT/name;mapping['docs/'+name]=src
        for d in [docs,shared]:d.mkdir(exist_ok=True);shutil.copy2(src,d/name)
    reports=['MOBILE_CHARACTER_RESOURCES_20261115.md','MOBILE_ACCEPTANCE_20261115.md','ANDROID_SELF_USE_PHASE1_20261115.md','MOBILE_SELF_USE_SPEC_20261114.md','MOBILE_DESKTOP_PORTABILITY_20261115.md','MOBILE_TOOLCHAIN_READINESS_20261115.md','MOBILE_MEMORY_DIARY_CONTEXT_20261115.md','LDPLAYER14_RUNTIME_VALIDATION_20261115.md','STATUS.md','README.md']
    for name in reports:
        src=PROJECT/'apk-reverse'/name;mapping['docs/apk-reverse/'+name]=src
        for d in [docs/'apk-reverse',shared/'android']:d.mkdir(parents=True,exist_ok=True);shutil.copy2(src,d/name)
        if name not in ['STATUS.md','README.md']:shutil.copy2(src,shared/name)
    for p in (ROOT/'src').rglob('*.java'):mapping['src/'+p.relative_to(ROOT/'src').as_posix()]=p
    for name in ['build.py','build_validation.py','verify_bundled_characters.py','inspect_mobile_catalog.py','prepare_character_resources.py','finalize_acceptance.py','document_character_release.py','package_character_release.py','acceptance.py','verify_runtime.py']:mapping['tools/'+name]=ROOT/'tools'/name
    for name in ['Use-AndroidToolchain.ps1','apktool.ps1','toolchain.json']:mapping['toolchain/'+name]=ROOT.parent/'android_toolchain'/name
    pointer=json.loads((ROOT/'build/character-resources.json').read_text());resourcepath=Path(pointer['manifest']);mapping['verification/character-resources.json']=resourcepath
    for name in ['bundled-characters.json','final-release.json','validation-build.json','visual-review.json']:mapping['verification/'+name]=qa/name
    mapping['verification/preparation-notes.json']=resourcepath.parent/'process-notes.json'
    for p in qa.glob('bundled-*.png'):mapping['verification/screenshots/'+p.name]=p
    mapping['verification/build.json']=out/'build.json'
    readme=out/'README.md';readme.write_text('''# Animates Android 自用预览 v3 · 2026-11-15

1.7.2-selfuse.3 / 697403。八角色原Android资源随包。新增六角色使用原手机版catalog记录的九个Android bundle；工作区原九包是Windows64版本，未混装。新目录将九个远端bundle引用改为APK内路径，关闭自用副本启动目录更新；基线原包保留。

独立验收包去掉INTERNET权限且与正式包四DEX、native/assets逐字节或CRC长度压缩一致：八角色两轮切换、Ani新进程冷启动通过，并逐张检查截图。此离线结论仅指角色资源，不是文字模型/语音/全部产品离线。正式包仍有联网权限供自有API。

可同签名覆盖自用旧版，保留配置和聊天。APK不带API Key，新装设备需填写；不要卸载或清数据来更新。桌面与原版不改。Android11+/ARM64，本轮仅雷电14/Android14+Houdini实测，真机未测。语音、PiP、屏幕、通知、记忆日记及完整原界面未因补资源而完成；所有外观组合/长时占用未验收。

本ZIP含根三文档、专题报告、新增Java/构建/下载/验收源码、无密钥回执和测试截图；不含私钥、配置、用户聊天、原始日志或调试APK。构建需本机baseline、G盘工具链、private签名，以及verification/character-resources.json记录的G盘下载与patched catalog；这些本机依赖不随文档ZIP分发。工具/下载/临时文件全部G盘。旧APK与旧ZIP保留；哈希清单排除自身。

当前依据：docs/apk-reverse/MOBILE_CHARACTER_RESOURCES_20261115.md。
''',encoding='utf-8');mapping['README.md']=readme
    config=json.loads((PROJECT/'work/bridge_config.json').read_text(encoding='utf-8-sig'));key=config['llm_api_key'].encode()
    for name,p in mapping.items():
        assert '/private/' not in name and not name.endswith(('.p12','.db'))
        if key and key in p.read_bytes():raise ValueError('Secret in package content')
    hashes={n:sha(p) for n,p in mapping.items()};archive=out/'Animates-android-selfuse-v3-support.zip'
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,p in mapping.items():z.write(p,n)
        z.writestr('SHA256SUMS.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in hashes.items())
        assert all(z.read('docs/'+n)==(PROJECT/n).read_bytes() for n in ['AGENTS.md','HANDOFF.md','CHANGELOG.md'])
    delivery={'date':datetime.datetime.now().isoformat(),'apk':Path(build['apk']).name,'apk_sha256':build['sha256'],'apk_bytes':Path(build['apk']).stat().st_size,'support':archive.name,'support_sha256':sha(archive),'support_bytes':archive.stat().st_size,'root_docs_match':True,'private_data_excluded':True,'validation_evidence':str(qa),'validation_uid_uninstalled':True,'role_resources_offline_test_passed':True}
    (out/'delivery.json').write_text(json.dumps(delivery,ensure_ascii=False,indent=2),encoding='utf-8')
    (out/'SHA256SUMS.txt').write_text('\n'.join(f'{sha(p)}  {p.name}' for p in [Path(build['apk']),archive,out/'build.json',readme,out/'delivery.json'])+'\n',encoding='utf-8')
    print(json.dumps({'output':str(out),'files':len(mapping),'support_sha256':delivery['support_sha256'],'docs_match':True}))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
