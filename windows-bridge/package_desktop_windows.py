"""Explicit, secret-free Windows lifecycle delta and synchronized documentation."""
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
    stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
    out=ROOT/'outputs/20261119/desktop-windows'/stamp;stage=out/'payload';stage.mkdir(parents=True,exist_ok=False)
    docs=['AGENTS.md','HANDOFF.md','CHANGELOG.md','reverse/00-report/DESKTOP_WINDOW_INPUT_20261119.md']
    for rel in docs:
        source=ROOT/rel;copy=WORK/'mod_workspace/docs'/rel;target=stage/'docs'/rel
        for p in (copy,target):p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,p)
        assert source.read_bytes()==copy.read_bytes()==target.read_bytes()
    updates=['native-settings/LocalDesktop.cs','native-settings/LocalWindowActions.cs','native-settings/LocalRuntime.cs',
        'native-settings/LocalActivity.cs','native-settings/LocalWardrobe.cs','compile_runtime_depth.ps1','patch_desktop_windows.ps1',
        'verify_desktop_windows.py','verify_desktop_contract.ps1','verify_desktop_il.ps1','verify_voice_ui_runtime.py','test_voice_ui.cjs','test_local_activity.ps1',
        'native-settings/local-input.js','native-settings/local-diary.js','client_features.json','package_desktop_windows.py',
        'mod_workspace/Animates_Data/Managed/Animates.LocalWindows.dll','mod_workspace/Animates_Data/Managed/Assembly-CSharp.dll']
    for rel in updates:
        target=stage/'update/work'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(WORK/rel,target)
    verify=stage/'verification';verify.mkdir()
    for pointer,name in [('desktop-window-check-path.txt','desktop-native.json'),('voice-ui-live-path.txt','voice-native.json')]:
        folder=Path((WORK/'native_runtime'/pointer).read_text(encoding='utf-8-sig').strip())
        result=json.loads((folder/'results.json').read_text(encoding='utf-8-sig'));assert result['passed']
        shutil.copy2(folder/'results.json',verify/name)
    for pointer,name in [('desktop-contract-path.txt','desktop-contract.json'),('voice-ui-contract-path.txt','activity-contract.json')]:
        file=Path((WORK/'native_runtime'/pointer).read_text(encoding='utf-8-sig').strip())
        checks=json.loads(file.read_text(encoding='utf-8-sig'));assert all(checks.values())
        (verify/name).write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for name in ('desktop-il-20261119.json','desktop-il-delta-20261119.json','desktop-deployment-20261119.json','voice-ui-dom-20261116.json'):
        shutil.copy2(WORK/'native_runtime'/name,verify/name)
    summary={'built_at':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec='seconds'),
        'source_sha256':{rel:sha(WORK/rel) for rel in updates},'human_game_controller_verified':False,
        'scope':'Windows desktop hide/restore/focus delta; original resources, Python bridge, WebView2 and matching previous client required. Not standalone installer.'}
    (verify/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (stage/'README.md').write_text('''# Windows 收起残留与输入焦点修正

2026-11-19 UTC+8。当前本机副本已部署并重启。收起角色改为隐藏至原托盘，点击原托盘恢复正常尺寸；原生最小化也会由本机守护隐藏残留标题条。被动语音小窗一起隐藏，显式设置/日记与托盘菜单保持可操作。

桌面角色和折叠麦克风使用不激活窗口样式。明确文字/设置操作仍可请求焦点，但移除附加输入队列和模拟Alt的升级；外部全屏应用优先，桌宠让出置顶，回到普通桌面时恢复。桌面/后台仅禁用Unity UI导航事件，不更改设备驱动/系统设置，不拦截或独占游戏手柄。真实游戏与手柄未验收。

本包依赖已有匹配Windows改造副本，非完整安装器。已修补Assembly-CSharp与辅助DLL应成对使用。其他匹配副本升级前停止work/stop_mod.ps1，完整备份后按update/work原相对路径覆盖；个人配置、用户数据库和资源不在覆盖清单。运行work/start_mod.ps1；源码构建需Windows PowerShell 5及现有dnlib。回滚用本机work/native_runtime/desktop-window-backup-path.txt记录的备份，同步还原两个DLL及本轮源/编译脚本。

验证细节、当前哈希、恢复说明和限制见docs/reverse/00-report/DESKTOP_WINDOW_INPUT_20261119.md。verification为原进程窗口状态、合成状态/托管契约与IL检查，未把它们当真人游戏输入或视觉截图验收。没有LLM/语音/记忆策略更新；DeepSeek配置保持，本轮不判断其网关恢复。

docs与本轮源文档/副本一致。包不含密钥、用户配置、聊天DB、录音或原始日志。manifest排除自身，ZIP哈希另附。历史包保留。
''',encoding='utf-8')
    cfg=json.loads((WORK/'bridge_config.json').read_text(encoding='utf-8-sig'))
    keys=[v.encode() for k,v in cfg.items() if ('key' in k.lower() or 'token' in k.lower()) and isinstance(v,str) and len(v)>=16]
    for p in stage.rglob('*'):
        if p.is_file() and any(k in p.read_bytes() for k in keys):raise RuntimeError('Configured secret found in package')
    manifest={p.relative_to(stage).as_posix():sha(p) for p in sorted(stage.rglob('*')) if p.is_file()}
    (stage/'manifest.sha256.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    archive=out/('Animates-desktop-window-fix-'+stamp+'.zip')
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(stage.rglob('*')):
            if p.is_file():z.write(p,p.relative_to(stage).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for rel in docs:assert z.read('docs/'+rel)==(ROOT/rel).read_bytes()==(WORK/'mod_workspace/docs'/rel).read_bytes()
        for rel,digest in manifest.items():assert hashlib.sha256(z.read(rel)).hexdigest()==digest
    receipt={'archive':str(archive),'sha256':sha(archive),'bytes':archive.stat().st_size,'docs_equal':True,
        'manifest_excludes_self':True,'zip_integrity_verified':True,'configured_secret_scan_passed':True,'incremental_not_installer':True}
    archive.with_suffix('.zip.sha256.txt').write_text(receipt['sha256']+'  '+archive.name+'\n',encoding='utf-8')
    (out/'delivery.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(receipt,ensure_ascii=False))

if __name__=='__main__':main()
