"""Allowlisted Windows speech update with matching docs, excluding credentials."""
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
    out=ROOT/'outputs/20261116/bailian-speech'/stamp;stage=out/'payload';stage.mkdir(parents=True,exist_ok=False)
    docs=['AGENTS.md','HANDOFF.md','CHANGELOG.md','reverse/00-report/BAILIAN_SPEECH_20261116.md']
    for rel in docs:
        source=ROOT/rel;copy=WORK/'mod_workspace/docs'/rel;target=stage/'docs'/rel
        copy.parent.mkdir(parents=True,exist_ok=True);target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(source,copy);shutil.copy2(source,target)
        assert source.read_bytes()==copy.read_bytes()==target.read_bytes()
    updates=['bailian_speech.py','bridge_engine.py','bridge_settings.py','native-settings/local-settings.js',
        'test_bailian_speech.py','verify_bailian_live.py','verify_bailian_protocol.py','verify_bailian_deployment.py','verify_bailian_native.py',
        'package_bailian_update.py','client_features.json','mod_workspace/WebUI/local-settings/local-settings.js',
        'mod_workspace/WebUI/src/renderer/settings/index.html']
    for rel in updates:
        target=stage/'update/work'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(WORK/rel,target)
    verification=stage/'verification';verification.mkdir()
    for label,pointer in [('cloud-roundtrip','bailian-live-path.txt'),('bridge-protocol','bailian-protocol-path.txt')]:
        folder=Path((WORK/'native_runtime'/pointer).read_text(encoding='utf-8'))
        result=json.loads((folder/'verification.json').read_text(encoding='utf-8'));assert result['passed']
        (verification/(label+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    deployed=json.loads((WORK/'native_runtime/bailian-deployed-20261116.json').read_text(encoding='utf-8'));assert deployed['passed']
    shutil.copy2(WORK/'native_runtime/bailian-deployed-20261116.json',verification/'deployment.json')
    native=json.loads((WORK/'native_runtime/bailian-native-20261116.json').read_text(encoding='utf-8'));assert native['passed']
    shutil.copy2(WORK/'native_runtime/bailian-native-20261116.json',verification/'native-transport.json')
    tests={}
    for name in ('tests-bailian-final-20261116.log','tests-bailian-final-guard-20261116.log'):
        text=(WORK/'native_runtime'/name).read_text(encoding='utf-8-sig')
        match=re.search(r'Ran (\d+) tests in ([\d.]+)s',text)
        assert match and '\nOK' in text and 'FAILED' not in text
        tests[name]={'tests':int(match[1]),'seconds':float(match[2])}
    summary={'built_at':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec='seconds'),
        'tests':tests,'source_sha256':{rel:sha(WORK/rel) for rel in updates},
        'dependencies':'Existing Windows modified client/Python aiohttp/WebView2; no new dependencies or model downloads',
        'scope':'Incremental Windows update, not standalone installer; no Android change or human microphone/listening acceptance'}
    (verification/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (stage/'README.md').write_text('''# 百炼TTS/STT增量交接

2026-11-16，UTC+8。本机Windows工作副本已部署。原设置→API/语音中，TTS/STT来源均可选“阿里百炼”，可用“填入百炼 TTS / STT 配置”预填北京地域地址/模型。当前系统音色Cherry，尚未克隆；克隆需要目标录音并创建与实时模型兼容的音色ID。

TTS：qwen3-tts-flash-realtime，地址仅地域域名（https://dashscope.aliyuncs.com），语速0；专用WebSocket接收24kHz PCM，按原句子缓冲/预缓冲/角色音频链发回。不是把云端首个音频包直接播放。
STT：qwen3-asr-flash，https://dashscope.aliyuncs.com/compatible-mode/v1，音频输入chat/completions；松开或VAD停顿后获取最终文本，本机临时字幕可保留，尚非云端实时听写/全双工。

本ZIP是增量源码/页面和文档，依赖现有匹配自用版及Python环境，不是完整安装器；不含配置密钥、用户DB/对话、录音或原始日志。在其他匹配副本更新时，先执行work/stop_mod.ps1、备份，再按update/work相对位置复制到项目work，保留个人配置/数据库/环境，运行work/start_mod.ps1；原设置填入自己的地域、Key并启用所需语音。TTS与STT密钥均只保存在本机，不自动复用聊天Key或导入手机。

验证：固定测试文本真实TTS→ASR，原PTT/连续VAD→真实ASR→固定测试回复→真实TTS→原音频帧，禁用微软回退。测试不是用户麦克风/扬声器听感、原口型画面或完整LLM延迟验收。详情、时序、成本范围、回退和缺口见docs/reverse/00-report/BAILIAN_SPEECH_20261116.md。

docs含当前根规则/交接/变更及本轮专题；历史其他专题链接回原工程，不重复打包全部历史。verification只含固定测试/配置布尔和公开模型元数据。清单排除自身，ZIP SHA另附，历史包不覆盖。
''',encoding='utf-8')
    cfg=json.loads((WORK/'bridge_config.json').read_text(encoding='utf-8-sig'))
    secrets=[v.encode() for k,v in cfg.items() if k.endswith('_api_key') and isinstance(v,str) and len(v)>=16]
    for p in stage.rglob('*'):
        if p.is_file() and any(key in p.read_bytes() for key in secrets):raise RuntimeError('Configured credential found in package')
    manifest={p.relative_to(stage).as_posix():sha(p) for p in sorted(stage.rglob('*')) if p.is_file()}
    (stage/'manifest.sha256.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    archive=out/('Animates-bailian-speech-'+stamp+'.zip')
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
