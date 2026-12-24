"""Allowlist-only paired Windows delta; includes failures, no private runtime files."""
import datetime
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT=Path(__file__).resolve().parent.parent
W=ROOT/'work'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def pointer(name):
    p=Path((W/'native_runtime'/name).read_text(encoding='utf-8-sig').strip())
    return p if p.is_absolute() else ROOT/p

def main():
    now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8)))
    stamp=now.strftime('%Y%m%d-%H%M%S')
    out=ROOT/'outputs/20261119/voice-dock'/stamp
    stage=out/'payload';stage.mkdir(parents=True,exist_ok=False)
    def copy(source,rel):
        target=stage/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
    docs=['AGENTS.md','HANDOFF.md','CHANGELOG.md',
        'reverse/00-report/VOICE_DOCK_FLOW_INPUT_20261119.md',
        'reverse/00-report/DESKTOP_WINDOW_INPUT_20261119.md']
    for rel in docs:
        source=ROOT/rel;local=W/'mod_workspace/docs'/rel
        local.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,local)
        copy(source,'docs/'+rel)
        assert source.read_bytes()==local.read_bytes()
    updates=[
        *['native-settings/'+n+'.cs' for n in ('LocalActivity','LocalDesktop','LocalRuntime','LocalVoiceDock','LocalWardrobe','LocalWindowActions')],
        *['native-settings/'+n+'.js' for n in ('local-input','local-context','local-settings')],
        'compile_runtime_depth.ps1','patch_voice_dock.ps1','patch_desktop_windows.ps1',
        'continuous_voice.py','bridge_engine.py','bridge_settings.py','bailian_speech.py','speech_prefetch.py','speech_tail.py',
        'verify_voice_dock_native.py','verify_voice_dock_il.ps1','verify_game_input_contract.ps1',
        'verify_continuous_wire.py','verify_latency_current.py','verify_speech_naturalness.py','verify_voice_reply.py',
        'verify_desktop_contract.ps1','verify_followup_native.ps1',
        'test_continuous_voice.py','test_speech_prefetch_tail.py','test_speech_buffer.py','test_bailian_speech.py',
        'test_voice_dock_ui.cjs','test_local_activity.ps1','run_voice_flow_units.py',
        'client_features.json','update_voice_dock_docs.py','package_voice_dock.py',
        'mod_workspace/Animates_Data/Managed/Animates.LocalWindows.dll',
        'mod_workspace/Animates_Data/Managed/Assembly-CSharp.dll',
        *['mod_workspace/WebUI/local-settings/'+n+'.js' for n in ('local-input','local-context','local-settings')],
        *['mod_workspace/WebUI/src/renderer/'+n+'/index.html' for n in ('input','context-menu','settings')],
    ]
    for rel in updates:copy(W/rel,'update/work/'+rel)
    checks={}
    for name,filename,kind in [
        ('voice-dock-check-path.txt','native-dock.json','folder'),
        ('voice-wire-real-path.txt','real-fixed-wire.json','folder'),
        ('voice-wire-mock-path.txt','mock-muted-wire.json','folder'),
        ('voice-reply-path.txt','native-reply-cloud-timeout.json','folder'),
        ('latency-check-path.txt','fixed-provider-latency.json','folder'),
        ('speech-naturalness-path.txt','fixed-cadence-cloud-experiment.json','folder'),
        ('game-input-contract-path.txt','input-contract.json','file'),
        ('voice-ui-contract-path.txt','activity-contract.json','file'),
        ('desktop-contract-path.txt','desktop-contract.json','file'),
        ('voice-flow-unit-path.txt','unit-summary.json','file'),
    ]:
        source=pointer(name)
        if kind=='folder':source=source/'results.json'
        data=read(source)
        if filename in ('native-dock.json','real-fixed-wire.json','mock-muted-wire.json','unit-summary.json'):assert data['passed']
        if filename=='native-reply-cloud-timeout.json':
            assert not data['passed'] and data['turn']['tts_actual_provider']=='windows'
        copy(source,'verification/'+filename)
        checks[filename]={'source':str(source),'passed':data.get('passed'),'scope':data.get('scope')}
    for name in ('voice-dock-dom.json','voice-dock-il.json','voice-dock-il-delta.json','voice-dock-deployment.json','tts-timing-20261119-194046.json'):
        copy(W/'native_runtime'/name,'verification/'+name)
    for folder,label in [('speech-naturalness-20261119-201202','strict-cloud'),('speech-naturalness-20261119-200838','early-provider-uncontrolled')]:
        for name in ('results.json','serial.wav','prefetch.wav','guarded-tail.wav'):
            source=W/folder/name
            if source.exists():copy(source,'fixed-synthetic-audio/'+label+'/'+name)
    copy(W/'native_runtime/windows-stt-synthetic.wav','fixed-synthetic-audio/fixed-hello.wav')
    deployment=read(W/'native_runtime/voice-dock-deployment.json')
    for name,digest in deployment['managed_sha256'].items():assert sha(W/'mod_workspace/Animates_Data/Managed'/name)==digest
    summary={'built_at':now.isoformat(timespec='seconds'),'source_sha256':{r:sha(W/r) for r in updates},
        'verification':checks,'human_pointer_controller_accuracy_naturalness_verified':False,
        'latest_cloud_tts_acceptance':False,'latest_native_pcm_sent_via':'windows fallback',
        'scope':'Windows incremental delta; requires matching existing client/resources/Python environment/WebView2; not an installer.'}
    (stage/'verification/summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (stage/'README.md').write_text('''# Windows 原麦克风、输入保护与语音续接增量

2026-11-19 UTC+8。本机副本已部署。本包不是独立安装器，须有匹配现有Windows改造副本、角色资源、Python环境、dnlib和WebView2。Android不适用。

原麦克风旁原生字幕按钮只展开/收起字幕，不关实时语音；展开按角色和屏幕动态定位。原右键第一层可收起至托盘、缩放、切换游戏输入保护。默认保护阻止外部程序前台时桌宠后台快捷键/轮询唤起，关闭可恢复原后台快捷键。

语音默认最多两段并行预备、80ms同语气短文本合并、最多120ms稳定尾音延展。原API/语音页可调，尾音设0关闭；回退按钮填1/0/0与原legacy缓冲。不补字，不保证掩盖云端长延迟，不是全双工。

17项原生探针、36项本地单元/协议及真实固定音频全链通过，不能代替真人指针/手柄/识别准确率/听感。最终原客户端百炼TTS超时，约30秒后按原配置转微软：DeepSeek首字3.015秒，首音34.160秒。失败证据随包，不能称全部正常。DeepSeek配置保持，私有Key/配置未改。详见docs/reverse/00-report/VOICE_DOCK_FLOW_INPUT_20261119.md。

升级其他匹配副本：先用原work/stop_mod.ps1停止，保存可恢复备份，再按update/work相对路径覆盖；两DLL须一起替换，JS/HTML须同步。个人配置、DB、原资源不在覆盖清单。启动work/start_mod.ps1。源构建使用Windows PowerShell5执行compile_runtime_depth.ps1，再patch_voice_dock.ps1；依赖已有基线与dnlib，不用于全新空目录。

回滚用本机work/voice-dock-backup-20261119-192746（见指针），成对恢复DLL及相应源/部署JS/HTML/编译脚本和文档，不覆盖私有配置。阶段二voice-flow-backup仅是阶段一，不当完整初始备份。

fixed-synthetic-audio均为固定合成文字，没有用户录音。strict-cloud核实百炼且禁回退；early-provider-uncontrolled未隔离供应商，不能当纯百炼A/B。试听不等于已通过听感验收。verification保留真实失败及计时，排除原始会话日志。

docs与根源文档/副本文档逐字核对。manifest排除自身，ZIP哈希另附；不含私有配置、Key、聊天DB、原始日志或用户录音。旧交付保留。
''',encoding='utf-8')
    cfg=read(W/'bridge_config.json')
    def secrets(value,key=''):
        if isinstance(value,dict):
            for k,v in value.items():yield from secrets(v,k)
        elif isinstance(value,list):
            for v in value:yield from secrets(v,key)
        elif isinstance(value,str) and len(value)>=16 and any(s in key.lower() for s in ('key','token','secret','password')):yield value.encode()
    keys=list(secrets(cfg))
    for p in stage.rglob('*'):
        if p.is_file() and any(k in p.read_bytes() for k in keys):raise RuntimeError('Configured secret found in package')
    manifest={p.relative_to(stage).as_posix():sha(p) for p in sorted(stage.rglob('*')) if p.is_file()}
    (stage/'manifest.sha256.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    archive=out/('Animates-voice-dock-flow-'+stamp+'.zip')
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(stage.rglob('*')):
            if p.is_file():z.write(p,p.relative_to(stage).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for rel in docs:assert z.read('docs/'+rel)==(ROOT/rel).read_bytes()==(W/'mod_workspace/docs'/rel).read_bytes()
        for rel,digest in manifest.items():assert hashlib.sha256(z.read(rel)).hexdigest()==digest
    receipt={'archive':str(archive),'sha256':sha(archive),'bytes':archive.stat().st_size,'docs_equal':True,
        'manifest_excludes_self':True,'zip_integrity_verified':True,'configured_secret_scan_passed':True,
        'incremental_not_installer':True,'latest_cloud_tts_acceptance':False}
    archive.with_suffix('.zip.sha256.txt').write_text(receipt['sha256']+'  '+archive.name+'\n',encoding='utf-8')
    (out/'delivery.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (W/'native_runtime/voice-dock-delivery-path.txt').write_text(str(out/'delivery.json')+'\n',encoding='utf-8')
    print(json.dumps(receipt,ensure_ascii=False))

if __name__=='__main__':main()
