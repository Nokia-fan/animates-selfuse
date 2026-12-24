"""Native voice/diary UI delta with docs and scoped verification, no secrets."""
import datetime
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT=Path(__file__).resolve().parent.parent
WORK=ROOT/'work'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
    out=ROOT/'outputs/20261116/mic-drag'/stamp;stage=out/'payload';stage.mkdir(parents=True,exist_ok=False)
    docs=['AGENTS.md','HANDOFF.md','CHANGELOG.md','reverse/00-report/CONTINUOUS_VOICE_UI_20261116.md','reverse/00-report/MIC_BADGE_PLACEMENT_20261116.md']
    for rel in docs:
        source=ROOT/rel;copy=WORK/'mod_workspace/docs'/rel;target=stage/'docs'/rel
        copy.parent.mkdir(parents=True,exist_ok=True);target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(source,copy);shutil.copy2(source,target)
        assert source.read_bytes()==copy.read_bytes()==target.read_bytes()
    updates=['native-settings/LocalActivity.cs','native-settings/LocalRuntime.cs','native-settings/LocalWindowActions.cs',
        'native-settings/LocalWardrobe.cs','native-settings/local-input.js','native-settings/local-diary.js','compile_runtime_depth.ps1',
        'test_local_activity.ps1','test_voice_ui.cjs','verify_voice_ui_runtime.py','verify_voice_reply.py','audit_activity_assets.py','package_mic_drag_update.py',
        'client_features.json','mod_workspace/Animates_Data/Managed/Animates.LocalWindows.dll',
        'mod_workspace/WebUI/local-settings/local-input.js','mod_workspace/WebUI/local-settings/local-diary.js',
        'mod_workspace/WebUI/src/renderer/input/index.html','mod_workspace/WebUI/src/renderer/diary/index.html']
    for rel in updates:
        target=stage/'update/work'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(WORK/rel,target)
    verify=stage/'verification';verify.mkdir()
    folder=Path((WORK/'native_runtime/voice-ui-live-path.txt').read_text(encoding='utf-8'))
    result=json.loads((folder/'results.json').read_text(encoding='utf-8'));assert result['passed']
    shutil.copy2(folder/'results.json',verify/'native-ui.json')
    contract=Path((WORK/'native_runtime/voice-ui-contract-path.txt').read_text(encoding='utf-8'))
    checks=json.loads(contract.read_text(encoding='utf-8-sig'));assert all(checks.values())
    (verify/'activity-contract.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
    dom=json.loads((WORK/'native_runtime/voice-ui-dom-20261116.json').read_text(encoding='utf-8'));assert dom['passed']
    shutil.copy2(WORK/'native_runtime/voice-ui-dom-20261116.json',verify/'dom.json')
    audit=Path((WORK/'native_runtime/voice-ui-audit-path.txt').read_text(encoding='utf-8'))
    shutil.copy2(audit/'activity-assets.json',verify/'original-animation-assets.json')
    reply=Path((WORK/'native_runtime/voice-reply-path.txt').read_text(encoding='utf-8'))
    shutil.copy2(reply/'results.json',verify/'actual-chat-failed.json')
    for name in ('voice-ui-deployment-20261116.json','voice-ui-network-20261116.json','voice-ui-proxy-20261116.json','voice-ui-proxy-7897-20261116.json','voice-ui-network-final-20261116.json','voice-ui-post-diagnostic-20261116.json'):
        shutil.copy2(WORK/'native_runtime'/name,verify/name)
    summary={'built_at':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec='seconds'),
        'native_ui_checks':len(result['checks']),'native_ui_passed':result['passed'],'activity_contract_checks':len(checks),
        'dom_checks':dom['checks'],'live_dialogue_reply_restored':False,
        'known_blocker':'Original LLM inference POST fails despite transient models GET 200; user chose to keep DeepSeek and wait for gateway recovery',
        'assembly_csharp_sha256':sha(WORK/'mod_workspace/Animates_Data/Managed/Assembly-CSharp.dll'),
        'native_helper_sha256':sha(WORK/'mod_workspace/Animates_Data/Managed/Animates.LocalWindows.dll'),
        'source_sha256':{rel:sha(WORK/rel) for rel in updates},
        'scope':'Windows incremental UI/native helper; original modified client/resources/Python/WebView2 required; not installer, no new dependency or Android changes'}
    assert summary['assembly_csharp_sha256']=='18bb1e2b48b1a1f51ba50871f0c03a264ea4beb322f72ea28bd2bb81574f08e5'
    (verify/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (stage/'README.md').write_text('''# 实时语音动作与窗口增量更新

2026-11-16 UTC+8。本机已部署。实时语音等待不再自动使用phone/typing；有原倾听状态则复用，没有则保留原自然待机，600ms后最多出现一次短暂的原疑问粒子提示。它是自用等候提示，不冒充原厂思考动画。

默认麦克风图标贴在角色旁边并跟随；按住左键拖动后固定并保存自选位置，拖动不会误展开。默认仅保留麦克风小图标，“正在听/听到”和原输入框均在展开后查看；再点收起回小图标，草稿保留。错误会用小图标颜色/提示表示，展开能看到具体原因。名字入口的原日记页支持收起、再次点名字恢复、最大化/还原；收起不销毁原页面。窗口/角色/表情保持原应用链路。

当前原DeepSeek聊天网关推理连接失败，无回复尚未恢复；模型目录曾200但原生短测试和独立POST仍失败。百炼识别和目录连通性有实测。用户明确保持DeepSeek等待恢复，本轮未更换聊天模型。本包只证明UI/原生窗口及动作状态检查通过，不是完整对话端到端通过。人工可视/听感、全角色实际外观仍未全面验收。

依赖已有匹配Windows自用副本、原资源、Python桥接与WebView2，不是完整安装器，也不含LLM网络修复。其他匹配副本更新先work/stop_mod.ps1，备份后将update/work按原相对位置复制到项目work，保留个人配置/数据库和环境，运行work/start_mod.ps1。不要只替换辅助DLL或单个JS。源码编译需要Windows PowerShell 5运行compile_runtime_depth.ps1；原Assembly-CSharp应为summary.json的匹配哈希。

当前位置修正见docs/reverse/00-report/MIC_BADGE_PLACEMENT_20261116.md；其余见CONTINUOUS_VOICE_UI_20261116.md。docs携本轮源文档；verification为静态资源、合成DOM/契约、真实原生几何/状态及脱敏网络结果，不含密钥、配置、用户DB/对话/录音/原始日志。旧历史报告链接回原项目。SHA清单排除自身，ZIP哈希另附，历史交付不覆盖；Android保留。
''',encoding='utf-8')
    cfg=json.loads((WORK/'bridge_config.json').read_text(encoding='utf-8-sig'))
    secrets=[v.encode() for k,v in cfg.items() if k.endswith('_api_key') and isinstance(v,str) and len(v)>=16]
    for p in stage.rglob('*'):
        if p.is_file() and any(key in p.read_bytes() for key in secrets):raise RuntimeError('Configured key found in delivery')
    manifest={p.relative_to(stage).as_posix():sha(p) for p in sorted(stage.rglob('*')) if p.is_file()}
    (stage/'manifest.sha256.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    archive=out/('Animates-mic-drag-'+stamp+'.zip')
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(stage.rglob('*')):
            if p.is_file():z.write(p,p.relative_to(stage).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for rel in docs:assert z.read('docs/'+rel)==(ROOT/rel).read_bytes()==(WORK/'mod_workspace/docs'/rel).read_bytes()
        for rel,digest in manifest.items():assert hashlib.sha256(z.read(rel)).hexdigest()==digest
    receipt={'archive':str(archive),'sha256':sha(archive),'bytes':archive.stat().st_size,'docs_equal':True,
        'manifest_excludes_self':True,'zip_crc_and_hashes_verified':True,'configured_key_scan_passed':True,
        'incremental_not_installer':True,'dialogue_reply_restored':False}
    archive.with_suffix('.zip.sha256.txt').write_text(receipt['sha256']+'  '+archive.name+'\n',encoding='utf-8')
    (out/'delivery.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(receipt,ensure_ascii=False))


if __name__=='__main__':main()
