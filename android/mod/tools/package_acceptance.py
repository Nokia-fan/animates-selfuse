"""Ship v2 APK companion docs/source and selected safe acceptance receipts."""
from pathlib import Path
import datetime,hashlib,json,shutil,sys,zipfile
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1]
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def main():
    latest=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'));meta=json.loads((ROOT/'build/validation-latest.json').read_text(encoding='utf-8'));qa=Path(meta['output']);out=Path(latest['apk']).parent
    final=json.loads((qa/'final-release.json').read_text(encoding='utf-8'));assert final['release_updated'] and final['validation_package_removed'] and final['api_configuration_preserved']
    assert sha(Path(latest['apk']))==latest['sha256'] and not latest['debuggable']
    for name,h in latest['source_sha256'].items():assert sha(ROOT/name)==h
    files={};docs=ROOT/'docs';shared=PROJECT/'work/mod_workspace/docs'
    for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:
        src=PROJECT/name;files['docs/'+name]=src
        for d in [docs,shared]:d.mkdir(exist_ok=True);shutil.copy2(src,d/name)
    reports=['MOBILE_ACCEPTANCE_20261115.md','ANDROID_SELF_USE_PHASE1_20261115.md','MOBILE_SELF_USE_SPEC_20261114.md','MOBILE_MEMORY_DIARY_CONTEXT_20261115.md','MOBILE_DESKTOP_PORTABILITY_20261115.md','MOBILE_TOOLCHAIN_READINESS_20261115.md','LDPLAYER14_RUNTIME_VALIDATION_20261115.md','STATUS.md','README.md']
    for name in reports:
        src=PROJECT/'apk-reverse'/name;files['docs/apk-reverse/'+name]=src
        for d in [docs/'apk-reverse',shared/'android']:d.mkdir(parents=True,exist_ok=True);shutil.copy2(src,d/name)
        if name not in ['STATUS.md','README.md']:shutil.copy2(src,shared/name)
    for p in (ROOT/'src').rglob('*.java'):files['src/'+p.relative_to(ROOT/'src').as_posix()]=p
    for name in ['build.py','build_validation.py','acceptance.py','finalize_acceptance.py','package_acceptance.py','verify_runtime.py']:
        files['tools/'+name]=ROOT/'tools'/name
    for name in ['Use-AndroidToolchain.ps1','apktool.ps1','toolchain.json']:files['toolchain/'+name]=ROOT.parent/'android_toolchain'/name
    for folder in [ROOT/'evidence/acceptance-20261115-122543',qa]:
        for name in ['results.json','character-matrix.json','guarded-character-matrix.json','lifecycle-observation.json','rotation-observation.json','real-api-observation.json','final-release.json']:
            if (folder/name).is_file():files['verification/'+folder.name+'/'+name]=folder/name
    files['verification/build.json']=out/'build.json'
    source_checks={'apk_sha256':latest['sha256'],'source_sha256':latest['source_sha256'],'original_runtime_members':latest['runtime_member_fidelity'],'same_code_validation':meta['all_dex_identical_to_release'],'real_api_test_package_removed':final['validation_package_removed']}
    sourcepath=out/'validation-summary.json';sourcepath.write_text(json.dumps(source_checks,ensure_ascii=False,indent=2),encoding='utf-8');files['verification/validation-summary.json']=sourcepath
    readme=out/'README.md';readme.write_text('''# Animates Android 自用预览 v2

2026-11-15，1.7.2-selfuse.2 / 697402。免厂商登录、自有文字API，当前Yuki/Nixie可用。角色列表的另外六项显示“本地资源未安装”，用于防止旧版加载卡住；资源尚未补齐。原版与自用包并存。

同目录APK可覆盖同签名自用版，保留配置/历史；APK不带真实Key，新装设备需在API设置填写。当前模拟器自有API配置仍为本机加密保存。此包不是完整原界面/全功能版本，语音、小窗、屏幕、通知、记忆/日记等未接入。首次模型启动可能较慢；原50秒窗口超时和后续干净启动实际时间见报告，不承诺固定延迟。

本ZIP包含根三文档、当前验收报告、新增Java/构建与测试脚本、安全回执；不含Key、配置、签名私钥、用户历史、原始日志或调试验收APK。独立验收包已卸载，合成测试不覆盖用户自用数据。测试脚本仅使用固定.validation包，避免改指向正式用户包。

详细结果读docs/apk-reverse/MOBILE_ACCEPTANCE_20261115.md。直接构建使用G盘项目环境脚本＋Python tools/build.py --release；原始四包baseline与本机private签名须另保留，不随本ZIP分发。历史包不覆盖，SHA256SUMS排除自身。
''',encoding='utf-8');files['README.md']=readme
    # Exact current gateway key is only read to reject accidental inclusion.
    private=json.loads((PROJECT/'work/bridge_config.json').read_text(encoding='utf-8-sig'));key=private['llm_api_key'].encode()
    for name,p in files.items():
        if key and key in p.read_bytes():raise RuntimeError('Secret in support content')
        assert not name.endswith('.p12') and '/private/' not in name
    hashes={n:sha(p) for n,p in files.items()};archive=out/'Animates-android-selfuse-v2-support.zip'
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,p in files.items():z.write(p,n)
        z.writestr('SHA256SUMS.json',json.dumps(hashes,ensure_ascii=False,indent=2))
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for n,h in hashes.items():assert hashlib.sha256(z.read(n)).hexdigest()==h
        assert all(z.read('docs/'+n)==(PROJECT/n).read_bytes() for n in ['AGENTS.md','HANDOFF.md','CHANGELOG.md'])
    delivery={'date':datetime.datetime.now().isoformat(),'apk':Path(latest['apk']).name,'apk_sha256':latest['sha256'],'apk_bytes':Path(latest['apk']).stat().st_size,'support':archive.name,'support_sha256':sha(archive),'support_bytes':archive.stat().st_size,'root_docs_match':True,'private_data_excluded':True,'validation_evidence':str(qa),'validation_uid_uninstalled':True}
    (out/'delivery.json').write_text(json.dumps(delivery,ensure_ascii=False,indent=2),encoding='utf-8');(out/'SHA256SUMS.txt').write_text('\n'.join(f'{sha(p)}  {p.name}' for p in [Path(latest['apk']),archive,out/'build.json',sourcepath,readme,out/'delivery.json'])+'\n',encoding='utf-8');print(json.dumps({'output':str(out),'support_sha256':delivery['support_sha256'],'files':len(files),'docs_match':True}))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
