"""Timestamped incremental update + docs, explicit allowlist, no private runtime."""
import datetime
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT=Path(__file__).resolve().parent.parent
WORK=ROOT/'work'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    out=ROOT/'outputs/20261115/wardrobe'/stamp
    stage=out/'payload';stage.mkdir(parents=True,exist_ok=False)
    documents=['AGENTS.md','HANDOFF.md','CHANGELOG.md',*[f'reverse/00-report/{name}' for name in (
        'WARDROBE_IMPLEMENTATION_20261115.md','OUTFIT_AUDIT_20261115.md',
        'FOLLOWUP_DEBUG_20261114.md','COMPLETENESS_REVIEW_20261112.md')]]
    for rel in documents:
        source=ROOT/rel;copy=WORK/'mod_workspace/docs'/rel;copy.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,copy)
        target=stage/'docs'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
        assert source.read_bytes()==copy.read_bytes()==target.read_bytes()
    updates=['bridge_http.py','wardrobe.py','wardrobe_catalog.json','client_features.json',
             'compile_runtime_depth.ps1','native-settings/LocalWardrobe.cs','native-settings/LocalRuntime.cs',
             'native-settings/LocalWindowActions.cs','native-settings/LocalActivity.cs','native-settings/local-settings.js',
             'test_wardrobe.py','test_wardrobe_ui.cjs','verify_wardrobe_runtime.py',
             'verify_wardrobe_persistence.py','package_wardrobe_update.py',
             'mod_workspace/Animates_Data/Managed/Animates.LocalWindows.dll',
             'mod_workspace/WebUI/local-settings/local-settings.js',
             'mod_workspace/WebUI/src/renderer/settings/index.html']
    for rel in updates:
        target=stage/'update/work'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(WORK/rel,target)
    verification=stage/'verification';verification.mkdir()
    names=['wardrobe-live-20261115-095657.json','wardrobe-persistence-20261115-095955.json','wardrobe-final-20261115-100357.json','wardrobe-ui-1794708040372.json']
    for name in names:
        data=json.loads((WORK/'native_runtime'/name).read_text(encoding='utf-8'))
        if isinstance(data,dict):data.pop('followup_configuration',None)
        (verification/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    log=(WORK/'native_runtime/tests-wardrobe-20261115.log').read_text(encoding='utf-8-sig')
    assert 'Ran 108 tests in 168.771s' in log and '\nOK' in log
    persistence=json.loads((WORK/'native_runtime'/names[1]).read_text(encoding='utf-8'))
    assert persistence['restart_verified'] and persistence['defaults_restored']['saved'] is False
    assembly=sha(WORK/'mod_workspace/Animates_Data/Managed/Assembly-CSharp.dll')
    assert assembly=='18bb1e2b48b1a1f51ba50871f0c03a264ea4beb322f72ea28bd2bb81574f08e5'
    summary={'built_local':datetime.datetime.now().isoformat(timespec='seconds'),'python_tests':108,
             'python_test_seconds':168.771,'dom_host_mock_checks':6,'native_live_checks':26,'native_roles':8,
             'color_roles':6,'native_cancel_contract_checks':3,'character_reload_and_actual_restart':True,
             'native_visible_layout_acceptance':False,'all_outfit_visual_quality_acceptance':False,
             'required_assembly_csharp_sha256':assembly,'native_helper_sha256':sha(WORK/'mod_workspace/Animates_Data/Managed/Animates.LocalWindows.dll'),
             'source_sha256':{n:sha(WORK/n) for n in updates},'backup':'work/wardrobe-backup-20261115-094116',
             'dependencies':'existing modified Windows client with matching hooks, original bundles, Python bridge environment and WebView2; unchanged dependencies',
             'known_gap':'Nixie second registered clothing item unavailable and disabled; not a complete standalone installer'}
    (verification/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    readme='''# Animates 换装增量更新

构建日期：2026-11-15（Asia/Ulaanbaatar）。G:/animates/work/mod_workspace已部署本轮更新；本ZIP供备份/交接，不需要在此机重复安装。

使用：角色右键→设置→“服装 / 发型”，选择衣服、发型；调整发色时勾选“同时应用发色”，点击“应用并保存”。选择按角色保存在本机，切角/重启恢复。“恢复角色默认”恢复原资源外观并取消扩展保存。原角色/视图页也有入口，窄窗口底部可横向滚动。Nixie第二套显示资源缺失并禁用。

依赖现有自用工作副本、原资源、Python环境及WebView2。目标Assembly-CSharp SHA-256必须为18bb1e2b48b1a1f51ba50871f0c03a264ea4beb322f72ea28bd2bb81574f08e5。本包没有完整程序/资源/环境，不能直接覆盖厂商原版，也不是跨机独立安装器。

在匹配副本手动更新：先执行既有work/stop_mod.ps1，备份后将本包update/work中的文件按相同相对位置复制到项目work目录，再运行work/start_mod.ps1。保留自己的bridge_config、环境及本地数据库。不要只替换辅助DLL或单个HTTP文件。源码构建及回退见docs/reverse/00-report/WARDROBE_IMPLEMENTATION_20261115.md。

验证：108项Python回归、6项DOM/宿主模拟检查、8角色26项真实原生检查及实际重启恢复通过；可视原窗口布局和所有穿搭效果未全面验收。染色使用原控制器，会受原贴图影响；Bot/Raccoon没有独立发型。原厂服务端主题配置未恢复。

docs包含规则/交接/变更及当前专题；verification只含无用户正文/密钥的安全元数据。没有配置密钥、用户DB、会话正文或原日志。manifest.sha256.json排除自身，ZIP SHA-256另附。历史交付不覆盖。
'''
    (stage/'README.md').write_text(readme,encoding='utf-8')
    # Check known locally configured keys in RAM only; never emit values.
    cfg=json.loads((WORK/'bridge_config.json').read_text(encoding='utf-8-sig'))
    secrets=[v.encode() for k,v in cfg.items() if k.endswith('_api_key') and isinstance(v,str) and len(v)>=16]
    for p in stage.rglob('*'):
        if p.is_file() and any(key in p.read_bytes() for key in secrets):raise RuntimeError('Configured key found in package: '+p.name)
    manifest={p.relative_to(stage).as_posix():sha(p) for p in sorted(stage.rglob('*')) if p.is_file()}
    (stage/'manifest.sha256.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    archive=out/('Animates-wardrobe-update-'+stamp+'.zip')
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(stage.rglob('*')):
            if p.is_file():z.write(p,p.relative_to(stage).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for rel in documents:assert z.read('docs/'+rel)==(ROOT/rel).read_bytes()==(WORK/'mod_workspace/docs'/rel).read_bytes()
        for rel,digest in manifest.items():assert hashlib.sha256(z.read(rel)).hexdigest()==digest
    archive.with_suffix('.zip.sha256.txt').write_text(sha(archive)+'  '+archive.name+'\n',encoding='utf-8')
    receipt={'archive':str(archive),'sha256':sha(archive),'bytes':archive.stat().st_size,
             'document_equality':True,'manifest_excludes_self':True,'crc_and_hashes_verified':True,
             'configured_key_scan_passed':True,'incremental_update_not_installer':True}
    (out/'verification-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(receipt,ensure_ascii=False))


if __name__=='__main__':main()
