"""Package this memory/diary update and matching documents; never user data."""
import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil
import zipfile

ROOT=Path(__file__).resolve().parent.parent
WORK=ROOT/'work'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    out=ROOT/'outputs/20261115/memory-review'/stamp
    stage=out/'payload';stage.mkdir(parents=True,exist_ok=False)
    docs=['AGENTS.md','HANDOFF.md','CHANGELOG.md',
          'reverse/00-report/MEMORY_DIARY_RUNTIME_REVIEW_20261115.md',
          'reverse/00-report/MEMORY_DIARY_VISION_POLICY_20261114.md']
    for rel in docs:
        source=ROOT/rel;copy=WORK/'mod_workspace/docs'/rel;target=stage/'docs'/rel
        copy.parent.mkdir(parents=True,exist_ok=True);target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(source,copy);shutil.copy2(source,target)
        assert source.read_bytes()==copy.read_bytes()==target.read_bytes()
    updates=['bridge_engine.py','bridge_http.py','conversation_archive.py','local_reflection.py',
             'test_memory_policy.py','verify_memory_live.py','verify_diary_backlog.py','verify_memory_deployment.py','package_memory_review.py','client_features.json',
             'native-settings/local-settings.js','mod_workspace/WebUI/local-settings/local-settings.js',
             'mod_workspace/WebUI/src/renderer/settings/index.html']
    for rel in updates:
        target=stage/'update/work'/rel;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(WORK/rel,target)
    live=WORK/'memory-live-20261115-110717/verification.json'
    result=json.loads(live.read_text(encoding='utf-8'));assert result['passed']
    log=(WORK/'native_runtime/tests-memory-final-20261115.log').read_text(encoding='utf-8-sig')
    match=re.search(r'Ran (\d+) tests in ([\d.]+)s',log)
    assert match and '\nOK' in log and 'FAILED' not in log
    additional=(WORK/'native_runtime/tests-memory-final-additional-20261115.log').read_text(encoding='utf-8-sig')
    targeted=re.search(r'Ran (\d+) tests in ([\d.]+)s',additional)
    assert targeted and '\nOK' in additional and 'FAILED' not in additional
    deployed=json.loads((WORK/'native_runtime/memory-deployed-20261115.json').read_text(encoding='utf-8'))
    assert deployed['verified']
    verification=stage/'verification';verification.mkdir()
    shutil.copy2(live,verification/'real-provider.json')
    shutil.copy2(WORK/'native_runtime/memory-deployed-20261115.json',verification/'deployment.json')
    shutil.copy2(WORK/'native_runtime/diary-backlog-diagnostic-20261115.json',verification/'upstream-diagnostic.json')
    summary={'built_local':datetime.datetime.now().isoformat(timespec='seconds'),
             'python_tests':int(match[1]),'test_seconds':float(match[2]),
             'final_targeted_tests':int(targeted[1]),'final_targeted_seconds':float(targeted[2]),
             'real_provider_requests_final_probe':len(result['calls']),
             'real_provider_checks':len(result['checks']),
             'source_sha256':{rel:sha(WORK/rel) for rel in updates},
             'native_helper_sha256':sha(WORK/'mod_workspace/Animates_Data/Managed/Animates.LocalWindows.dll'),
             'assembly_csharp_sha256':sha(WORK/'mod_workspace/Animates_Data/Managed/Assembly-CSharp.dll'),
             'dependencies':'Existing modified Windows client, Python bridge environment and WebView2; no new dependencies',
             'scope':'Incremental working-copy update, not a standalone installer; no private config, database, conversation or raw log included'}
    (verification/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (stage/'README.md').write_text('''# 日记与记忆调试交接

2026-11-15（UTC+8）。本机工作副本已部署，不需要在此机重复安装。本ZIP是增量源码/设置页面及文档，依赖现有改造副本、Python环境和WebView2，不是独立安装器。

当前已开启LLM主动记忆和每日02:00日记。原设置→日记/记忆→“查看整理状态”可以查看开关、待处理请求、任务与错误。记忆必须由聊天模型调用工具；每日日记处理前一个完整自然日及积压，无对话不生成。后台每20秒检查，输入、识别、回复、播放时不启动新任务。服务未运行时不会执行，重启后在当日设定时点已到时补做。

生成允许读取对应对话并调用自有模型，会额外产生API用量。生成结果本机保存，加入日常聊天仍受总许可、单条许可和摘要逐版本批准控制。启用生成不等于批准所有历史记录对外发送。

匹配版本手动恢复/更新：先运行既有work/stop_mod.ps1，备份后将update/work按相对目录放到项目work，再运行work/start_mod.ps1。保留自己的bridge_config.json、本地数据库和环境。ZIP不携带或覆盖这些私有文件，因此其他副本需在原设置自行启用两个开关。

详情见docs/reverse/00-report/MEMORY_DIARY_RUNTIME_REVIEW_20261115.md。验证为虚构资料真实供应商调用和本机回归；未证明长期总结质量、完整语义去重/冲突处理或其他思考模式工具兼容。没有复原未知原厂服务端总结器。SHA清单排除自身，ZIP哈希另附；历史交付不覆盖。
''',encoding='utf-8')
    cfg=json.loads((WORK/'bridge_config.json').read_text(encoding='utf-8-sig'))
    secrets=[v.encode() for k,v in cfg.items() if k.endswith('_api_key') and isinstance(v,str) and len(v)>=16]
    for p in stage.rglob('*'):
        if p.is_file() and any(key in p.read_bytes() for key in secrets):raise RuntimeError('Configured secret found in delivery')
    manifest={p.relative_to(stage).as_posix():sha(p) for p in sorted(stage.rglob('*')) if p.is_file()}
    (stage/'manifest.sha256.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    archive=out/('Animates-memory-review-'+stamp+'.zip')
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(stage.rglob('*')):
            if p.is_file():z.write(p,p.relative_to(stage).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for rel in docs:assert z.read('docs/'+rel)==(ROOT/rel).read_bytes()==(WORK/'mod_workspace/docs'/rel).read_bytes()
        for rel,digest in manifest.items():assert hashlib.sha256(z.read(rel)).hexdigest()==digest
    receipt={'archive':str(archive),'sha256':sha(archive),'bytes':archive.stat().st_size,
             'docs_equal':True,'manifest_excludes_self':True,'zip_crc_and_hashes_verified':True,
             'configured_key_scan_passed':True,'incremental_update_not_installer':True}
    archive.with_suffix('.zip.sha256.txt').write_text(receipt['sha256']+'  '+archive.name+'\n',encoding='utf-8')
    (out/'delivery.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(receipt,ensure_ascii=False))


if __name__=='__main__':main()
