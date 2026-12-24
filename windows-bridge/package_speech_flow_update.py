"""Allowlisted speech-flow code/docs/dependency and synthetic listening samples."""
import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil
import zipfile

ROOT=Path(__file__).resolve().parent.parent
WORK=ROOT/'work'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
    out=ROOT/'outputs/20261116/speech-flow'/stamp;stage=out/'payload';stage.mkdir(parents=True,exist_ok=False)
    docs=['AGENTS.md','HANDOFF.md','CHANGELOG.md','reverse/00-report/SPEECH_FLOW_EXPERIMENTS_20261116.md']
    for rel in docs:
        source=ROOT/rel;copy=WORK/'mod_workspace/docs'/rel;target=stage/'docs'/rel
        copy.parent.mkdir(parents=True,exist_ok=True);target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(source,copy);shutil.copy2(source,target)
        assert source.read_bytes()==copy.read_bytes()==target.read_bytes()
    updates=['speech_buffer.py','speech_words.py','speech_edges.py','bridge_engine.py','bridge_settings.py','bridge-requirements.txt',
        'native-settings/local-settings.js','test_speech_buffer.py','test_speech_flow.py','experiment_speech_planners.py',
        'experiment_speech_audio.py','experiment_speech_ab.py','experiment_speech_pipeline.py','verify_speech_flow_live.py',
        'verify_speech_flow_deployment.py','package_speech_flow_update.py','client_features.json',
        'mod_workspace/WebUI/local-settings/local-settings.js','mod_workspace/WebUI/src/renderer/settings/index.html']
    for rel in updates:
        target=stage/'update/work'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(WORK/rel,target)
    verification=stage/'verification';verification.mkdir()
    for name in ('speech-planner-experiment','speech-audio-experiment','speech-pipeline-experiment','speech-ab','speech-flow-live'):
        folder=Path((WORK/'native_runtime'/(name+'-path.txt')).read_text(encoding='utf-8'))
        data=json.loads((folder/'results.json').read_text(encoding='utf-8'))
        if 'passed' in data:assert data['passed']
        shutil.copy2(folder/'results.json',verification/(name+'.json'))
        if name=='speech-ab':
            (stage/'samples').mkdir()
            for policy in ('baseline','hybrid'):shutil.copy2(folder/(policy+'.wav'),stage/'samples'/(policy+'.wav'))
    deploy=json.loads((WORK/'native_runtime/speech-flow-deployed-20261116.json').read_text(encoding='utf-8'));assert deploy['passed']
    shutil.copy2(WORK/'native_runtime/speech-flow-deployed-20261116.json',verification/'deployment.json')
    log=(WORK/'native_runtime/tests-speech-flow-final-20261116.log').read_text(encoding='utf-8-sig')
    match=re.search(r'Ran (\d+) tests in ([\d.]+)s',log);assert match and '\nOK' in log and 'FAILED' not in log
    backup=Path((WORK/'native_runtime/speech-flow-backup-path.txt').read_text(encoding='utf-8'))
    shutil.copy2(backup/'speech_buffer.py',verification/'original-speech_buffer.py')
    wheels=list((WORK/'download_cache/wheels').rglob('jieba-0.42.1-py3-none-any.whl'));assert len(wheels)==1
    (stage/'dependencies').mkdir();shutil.copy2(wheels[0],stage/'dependencies'/wheels[0].name)
    summary={'built_at':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec='seconds'),
        'python_tests':int(match[1]),'test_seconds':float(match[2]),'source_sha256':{rel:sha(WORK/rel) for rel in updates},
        'jieba_wheel_sha256':sha(wheels[0]),'benchmark_baseline_sha256':sha(backup/'speech_buffer.py'),
        'scope':'Existing modified Windows client required; synthetic WAV only, no real recordings or private config; no human listening verdict'}
    (verification/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (stage/'README.md').write_text('''# 语音连贯性增量更新与实验

2026-11-16 UTC+8。本机已部署：融合分句、6字符尾部预读、目标1200ms已备音频、最多等待900ms；音频足够则立即起播。原设置→API/语音可以填入推荐值，或恢复“原分句/固定450ms”后保存。没有改语速、裁剪波形或增加LLM总结/分词调用。

这是增量代码/页面、文档和依赖，必须已有匹配自用客户端、Python桥接和WebView2；不是完整安装器。本机jieba==0.42.1已在G盘桥接环境安装，缓存/临时G盘。其他匹配副本更新前先停止桥接、备份，使用可用pip/uv将dependencies中的离线wheel安装到work/bridge_env，设置TEMP/TMP/PIP_CACHE_DIR为项目G盘目录，再按update/work相对位置复制文件，保留密钥/数据库，运行work/start_mod.ps1。不要在缺依赖时只复制代码。字典首次启动预热，不需要GPU/模型下载。

samples/baseline.wav与hybrid.wav是同一固定内容按实际旧/新分段分别百炼合成后拼接；不含网络等待，供比较语气分段，不能当实时断档实录。未由人工判定新音频一定更自然。verification中清楚区分模拟72组回放、9次真实桥接/mock PCM及真实TTS，详见主报告。可用复制回工程后的experiment_speech_planners.py --baseline 本包verification/original-speech_buffer.py重跑纯本机回放；供应商实验脚本会产生API用量，不自动重跑。

需要回退可先在原设置选择legacy、音频储备0、最多等待450并保存；源码回退与新依赖见主报告。未改原DLL/角色/Android/聊天API、记忆日记与分享许可。超长模型停顿、未知词、角色实际播放缓冲及真人听感仍有边界，不保证全部无卡顿。

docs包含规则/交接/变更/新专题，历史其他专题链接回原工程。没有配置密钥、用户DB/对话/录音或原日志；samples只有固定合成测试音频。manifest排除自身，ZIP哈希另附，历史包不覆盖。
''',encoding='utf-8')
    cfg=json.loads((WORK/'bridge_config.json').read_text(encoding='utf-8-sig'))
    secrets=[v.encode() for k,v in cfg.items() if k.endswith('_api_key') and isinstance(v,str) and len(v)>=16]
    for p in stage.rglob('*'):
        if p.is_file() and any(key in p.read_bytes() for key in secrets):raise RuntimeError('Configured secret found in package')
    manifest={p.relative_to(stage).as_posix():sha(p) for p in sorted(stage.rglob('*')) if p.is_file()}
    (stage/'manifest.sha256.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    archive=out/('Animates-speech-flow-'+stamp+'.zip')
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(stage.rglob('*')):
            if p.is_file():z.write(p,p.relative_to(stage).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for rel in docs:assert z.read('docs/'+rel)==(ROOT/rel).read_bytes()==(WORK/'mod_workspace/docs'/rel).read_bytes()
        for rel,digest in manifest.items():assert hashlib.sha256(z.read(rel)).hexdigest()==digest
    receipt={'archive':str(archive),'sha256':sha(archive),'bytes':archive.stat().st_size,'docs_equal':True,
        'manifest_excludes_self':True,'zip_crc_and_hashes_verified':True,'configured_key_scan_passed':True,'incremental_not_installer':True}
    archive.with_suffix('.zip.sha256.txt').write_text(receipt['sha256']+'  '+archive.name+'\n',encoding='utf-8')
    (out/'delivery.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(receipt,ensure_ascii=False))


if __name__=='__main__':main()
