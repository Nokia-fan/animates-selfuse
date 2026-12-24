"""Synchronize validated mobile usability/speech milestone and companion sources/docs."""
from pathlib import Path
import datetime,hashlib,json,shutil,sys,zipfile
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def prepend(p,text):
    old=p.read_text(encoding='utf-8-sig')
    if text.strip() in old:return
    first,rest=old.split('\n',1);p.write_text(first+'\n\n'+text.strip()+'\n\n'+rest.lstrip('\n'),encoding='utf-8')
def main():
    b=read(ROOT/'build/latest.json');m=read(ROOT/'build/validation-latest.json');qa=Path(m['output']);out=Path(b['apk']).parent
    assert m['source_release']['sha256']==b['sha256'] and not b['debuggable'] and sha(Path(b['apk']))==b['sha256']
    final=read(qa/'final-release.json');voice=read(qa/'voice-acceptance.json');speech=read(qa/'speech-api-results.json');restart=read(qa/'private-restart.json');wardrobe=read(qa/'instrumentation-wardrobe.json');tests=read(qa/'results.json')['tests']
    assert final['release_updated'] and final['api_configuration_preserved'] and final['same_role_history_preserved'] and final['validation_package_removed']
    assert voice['passed'] and speech['passed'] and restart['passed'] and wardrobe['passed']
    assert all(x['source_release_sha256']==b['sha256'] for x in [voice,speech,restart])
    assert read(qa/'instrumentation-drafts.json')['passed'] and read(qa/'instrumentation-draftpersist.json')['passed'] and read(qa/'validation-upgrade.json')['passed']
    for n,h in b['source_sha256'].items():assert sha(ROOT/n)==h
    latest={r['name']:r for r in tests};assert all(latest[n]['passed'] for n in ['fresh_launch_without_vendor_login','unicode_sse','complete_turn_context_window','four_reasoning_profiles','nonstream_json','http_errors_no_purchase_route','broken_streams_no_archive','redirect_not_followed','byte_budget_before_network','cancel_late_reply_then_next_turn','switch_role_cancels_and_isolates','settings_and_encryption','request_survives_new_launcher_intent','truncated_pending_persists_until_explicit_save','truncated_reply_explicit_continuation','per_character_persona_ui_and_payload','instrumentation_archive','instrumentation_wardrobe','instrumentation_restore','instrumentation_recovery'])
    rel=Path(b['apk']).relative_to(PROJECT).as_posix();qarel=qa.relative_to(PROJECT).as_posix();name='MOBILE_USABILITY_VOICE_20261115.md';support='Animates-android-selfuse-v7-support.zip'
    text=f'''# 手机版自用流程、换装与语音API入口

2026-11-15，{b['version_name']} / {b['version_code']}。本报告优先于此前“换装未接UI、截断/重入问题未修”的调查时点；历史记录保留。APK：{rel}，{b['bytes']}字节，SHA-256 `{b['sha256']}`。同目录配套{support}。本轮沿用原8角色/场景/衣发资源与JNI推理，新增Android自用界面/业务，不冒充原厂完整界面或服务端方案。

## 实现

- 12件服装、8个独立发型对象对应16种有效组合，包含默认项；原JNI串行换装、真实成功回执后保存，切角/冷启恢复和恢复原场景默认。Nixie第二件仅有登记ID、无对应对象，明确禁用。没有修改厂商权益或支付服务。
- SSE/JSON的length等非正常结束明确保留为未完成，不自动归档成功；本机待处理区可跨进程恢复，用户点“继续生成”才追加请求，或明确保存未完成。普通启动Intent不再取消当前聊天。
- SQLite完整聊天档案，不再为显示/上下文窗口删除历史；默认显示60条可加载更多，模型上下文仍独立按轮数/UTF-8字节预算。旧SharedPreferences按角色事务导入一次且保留源文件；消息对pair_id幂等、草稿/未完成内容本机保存。旧资料原无时间戳，迁入时间不能当原聊天日期。
- 补修普通未发送草稿切角前未保存的问题，切角/私有配置重载/后台/重启先保存当前输入，两个角色隔离及新进程恢复另测。
- 每角色自用人设可编辑，实际随对应角色请求发送；空白使用通用模板。原厂服务端人设/记忆日记提示词没有恢复，不把自制提示词称原厂。
- 独立TTS/STT地址、模型、加密密钥配置；TTS音色/语速/WAV或裸PCM16/采样率，STT语言。默认关闭，两者不借用LLM或Windows语音Key。保存设置本身不发请求并停止旧播放。密钥Android Keystore AES-GCM，本机私有目录，APK/交接包不带Key。
- 兼容POST /audio/speech与POST /audio/transcriptions multipart。HTTPS（本机回环测试可HTTP），禁止重定向，有限大小/等待，错误不回显凭据。WAV限16位PCM、1–2声道、8–48kHz；归一到24kHz单声道PCM16，经原角色身体/表情推理与真实音频回调交给AudioTrack播放。当前为完整回复TTS，尚非EXE分句流式TTS。
- 自动朗读默认关闭，仅前台完整回复且开启后调用；手动朗读最近完整回复。按住录音最长30秒，STT结果填输入框，不自动聊天；后台/取消停止录音与朗读。提供原推理停止、音频焦点、迟到音频抑制和播放状态释放。
- 原场景失败/超时清理本地忙标志并阻止并发加载；显式卸载重试。新增私有:recovery进程重启角色：只杀同UID旧主进程、重新打开本应用，不清资料。

## 实际验证及范围

证据目录：{qarel}，独立.validation包四DEX及184运行成员与正式候选一致。测试均固定虚构数据/本机合成服务，原版四split及桌面保留；正式包同签名覆盖，现有角色显示历史哈希/API字段哈希/Key遮蔽非空保持，关闭调试/run-as拒绝，验收包及探针卸载。

本轮结果（同名最新项；完整历史失败保留在回执）：

| 检查 | 结果 |
|---|---|
'''
    for n,r in latest.items():text+=f"| {n} | {'通过' if r['passed'] else '未通过'}，{r['elapsed_s']}秒 |\n"
    text+='''
另外，speech-api-results.json记录7项真实Android客户端+本机假服务协议检查，非真实语音供应商。voice-acceptance.json记录独立TTS/STT密钥加密/新进程解密、UI模型编辑/密码遮蔽/保存、关闭/保存不调用、两次明确朗读、原推理回调、AudioTrack实际播放头前进/完成和停止释放。测试服务返回本机Windows预先合成的固定WAV，仅作为测试响应；生产不依赖Windows语音。没有真人听感、真实TTS供应商或真人麦克风识别验收。

instrumentation-wardrobe.json有16组合、实际原生ID/保存回执及切角恢复；restore检查新进程恢复及默认重置。外观图以v4已看多组合/v6 Ani实际看图为补充，本轮v7未逐张人工审所有角度、下腿与布料细节。archive有40轮80条不裁库、60条窗口、幂等与一次迁移。recovery是合成故障注入加实际卸载重载，不等于真实死锁均可暖恢复。private-restart.json另实测新PID、角色就绪与历史/配置/草稿保留。

v6首次语音探针未等待无障碍弹窗且未启用控件ID上报，密码控件断言失败，后来修测试同步后通过，旧回执保留。重启探针首次过渡期空UI树提前ParseError，实际新PID已有原生载入；等待函数改为在上限内容忍临时空树后完成资料保留核对。v7本轮26项均通过，语音与协议/重启专门回执另列，不隐藏这些中间失败。

v4/v5中间失败保留：UI树空响应ParseError；测试helper曾硬读Yuki历史/忽略独立角色偏好，后来修正；Nixie有20–25秒窗口超时，v5一次最终57秒原生载入，另一次暖重试超时后冷启恢复。此版不宣称彻底解决加载性能/所有暖恢复。已将测试等待范围与产品60秒超时对齐，保留旧失败，不以增加测试等待冒充性能修复。中途改源导致143022构建失效和Windows ZIP斜杠检查失败产物未交付。

## 运行、构建与后续

雷电里打开“Animates 自用预览”，外观编辑衣发及人设，API设置配聊天，语音设置分别填写自有服务。更新仅同签名覆盖，不卸载/清数据。真实语音服务地址/模型/Key尚空，需用户本机填写；不索要聊天明文密钥。录音需要系统麦克风授权，STT识别文字需自己确认发送。

构建：G盘工具链Use-AndroidToolchain.ps1，G盘Python运行tools/build.py --release；验证包build_validation.py --protected-release 指向当前正式包build.json。源码src/，衣发清单assets/selfuse/wardrobe.json，测试tests/UsabilityInstrumentation.java，协议/界面验收工具在tools/。baseline原四split、本机签名private、G盘SDK/JDK、character-resources.json记录的Android bundle及patched catalog为构建依赖，不在配套源码文档ZIP里；全部新增下载/缓存/临时文件在G盘。

仍缺：真实TTS/STT供应商与真人麦克风/听感、分句低延迟语音及自然全双工；PiP、授权屏幕/视觉/通知；长期记忆、日记、LLM工具调用与受控后台任务；原厂服务端提示词/业务与完整原界面；真机和长时性能。SQLite聊天存档不是长期记忆或日记。后续按手机规格和桌面迁移对照继续，系统权限与本机资料发送许可保留，不因门控移除而将这些缺口写成已完成。
'''
    report=PROJECT/'apk-reverse'/name;report.write_text(text,encoding='utf-8')
    summary=f'''## 当前手机版：自用流程、换装与语音API入口已更新（2026-11-15）

当前依据：[自用流程与语音验收](apk-reverse/{name})，优先于下方旧调查及“持续开发进行中”的候选状态。{b['version_name']}/{b['version_code']}已同签名更新，现有配置/聊天保留。换装16组合、完整SQLite档案/一次迁移、角色人设、截断继续/保存、普通Intent保持请求、私有进程重启保留资料已验证；独立TTS/STT API配置入口、密钥加密、兼容协议和原推理+AudioTrack播放/停止以合成服务验收。真实语音服务尚未配置，真人麦克风/听感未验，不称真实TTS/STT通过。

APK `{rel}`，SHA-256 `{b['sha256']}`，同目录配套`{support}`（根三文档/专题/源码/验收回执）。原版四split、桌面和旧包保留，新增产物/工具/临时全G盘。Nixie曾加载慢/暖恢复失败，旧失败保留，提供保留资料的冷重启兜底；PiP/屏幕/通知/长期记忆日记/工具任务/完整原UI仍待继续，详见专题和开发检查点。
'''
    summary+='\n主要修改入口：work/android_mod/src/local/animates/selfuse 的 ApiClient、ChatStore、WardrobeCatalog、SelfUseActivity、NativeRuntime、RecoveryActivity、VoiceConfig、VoiceSettingsDialog、SpeechApi、VoiceController；assets/selfuse/wardrobe.json、tools/build.py/build_validation.py及对应验收/交付工具。v7另补草稿保存；tests/UsabilityInstrumentation.java覆盖真实JNI和UI。专题列出实际验证、限制和下一步。另有next-system/PipController、LocalNotifications、ScreenCaptureService暂存源码初步编译，未接入v7 APK、未运行验收，不算已完成系统能力，详情next-system/README.md。\n'
    for n in ['HANDOFF.md','CHANGELOG.md']:prepend(PROJECT/n,summary)
    p=PROJECT/'AGENTS.md';s=p.read_text(encoding='utf-8');needle='## 目标与现状';s=s.replace(needle,needle+'\n\n- Android当前自用流程/换装/语音入口以 `'+name+'` 的697407/v7实际记录为准；语音按用户选择独立自有TTS/STT API，默认关闭，真实服务/真人听感未验。SQLite完整档案不等于长期记忆，后续记忆日记仍需总许可和单条许可；保留加载慢/暖恢复失败的证据及冷重启兜底。',1);p.write_text(s,encoding='utf-8')
    for n in ['STATUS.md','README.md','MOBILE_SELF_USE_SPEC_20261114.md','MOBILE_DESKTOP_PORTABILITY_20261115.md','MOBILE_CHARACTER_RESOURCES_20261115.md','MOBILE_WARDROBE_BUSINESS_REVIEW_20261115.md','MOBILE_ACCEPTANCE_20261115.md']:
        prepend(PROJECT/'apk-reverse'/n,f'> 2026-11-15后续自用更新：[{name}]({name})记录697407/v7换装/完整存档/业务修复及独立TTS/STT配置和合成链验收；优先于下方旧时点。真实语音服务/听感、PiP/视觉通知/长期记忆日记仍未完成。')
    mapping={}
    for n in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:
        p=PROJECT/n;mapping['docs/'+n]=p
        for d in [ROOT/'docs',PROJECT/'work/mod_workspace/docs']:d.mkdir(parents=True,exist_ok=True);shutil.copy2(p,d/n)
    for p in (PROJECT/'apk-reverse').glob('*.md'):
        mapping['docs/apk-reverse/'+p.name]=p
        for d in [ROOT/'docs/apk-reverse',PROJECT/'work/mod_workspace/docs/android']:d.mkdir(parents=True,exist_ok=True);shutil.copy2(p,d/p.name)
        if p.name not in ['STATUS.md','README.md']:shutil.copy2(p,PROJECT/'work/mod_workspace/docs'/p.name)
    mapping['docs/work/android_mod/CONTINUE_20261115.md']=ROOT/'CONTINUE_20261115.md'
    mapping['docs/work/android_mod/next-system/README.md']=ROOT/'next-system/README.md'
    for prefix in ['src','assets','tools','tests','fixtures']:
        for p in (ROOT/prefix).rglob('*'):
            if p.is_file() and p.suffix in ['.java','.json','.py','.ps1','.wav']:mapping[prefix+'/'+p.relative_to(ROOT/prefix).as_posix()]=p
    for p in qa.glob('*.json'):mapping['verification/'+p.name]=p
    for p in (qa/'attempts').glob('*.json'):mapping['verification/attempts/'+p.name]=p
    mapping['verification/screenshots/voice-settings.png']=qa/'voice-settings.png'
    for p in (qa/'wardrobe-screenshots').glob('*.png'):mapping['verification/screenshots/'+p.name]=p
    older=ROOT/'evidence/acceptance-20261115-143905'
    for n in ['instrumentation-archive.json','instrumentation-wardrobe.json','instrumentation-restore.json','instrumentation-recovery.json','instrumentation-audioformat.json','results.json']:mapping['verification/prior-v4/'+n]=older/n
    for n in ['validation-upgrade.json','speech-api-results.json','results.json']:mapping['verification/prior-v5/'+n]=ROOT/'evidence/acceptance-20261115-152831'/n
    for p in (ROOT/'evidence/acceptance-20261115-154452').glob('*.json'):mapping['verification/prior-v6/'+p.name]=p
    for p in (ROOT/'evidence/acceptance-20261115-154452/attempts').glob('*.json'):mapping['verification/prior-v6/attempts/'+p.name]=p
    mapping['verification/build.json']=out/'build.json';mapping['verification/character-resources.json']=Path(read(ROOT/'build/character-resources.json')['manifest'])
    for n in ['Use-AndroidToolchain.ps1','apktool.ps1','toolchain.json']:mapping['toolchain/'+n]=ROOT.parent/'android_toolchain'/n
    readme=out/'README.md';readme.write_text(f'''# Animates Android 自用版 v7

2026-11-15，{b['version_name']} / {b['version_code']}。同签名覆盖安装，保留原自用配置/聊天，勿先卸载或清数据。聊天/API设置、八角色与换装、完整本机档案/人设、截断处理、自有TTS/STT配置和原角色语音驱动。真实语音服务尚未配置；兼容/audio/speech的16位PCM WAV或裸PCM，/audio/transcriptions multipart。自动朗读默认关闭，录音识别先确认文字。

实际范围/加载慢等问题/未完成能力/构建依赖见docs/apk-reverse/{name}。Android11+/ARM64，仅雷电14/Android14+Houdini验证，真机/真人麦克风和听感未验。PiP/屏幕/通知/长期记忆日记及完整原UI仍待补齐。工具/缓存/临时全部G盘。原始split、桌面、旧产物保留。

配套包包含根三文档、专题、Java/清单/构建和验收工具、固定合成音频样本、测试回执/换装截图；不含私钥、真实API配置/Key、聊天数据库、用户UI树或原日志。原四split、SDK/JDK、本机签名和角色资源下载/patched catalog不随源码ZIP分发，需现有G盘工作区。哈希清单排除自身。
''',encoding='utf-8');mapping['README.md']=readme
    key=read(PROJECT/'work/bridge_config.json')['llm_api_key'].encode()
    for n,p in mapping.items():
        assert '/private/' not in n and not p.name.endswith(('.db','.p12'))
        assert not key or key not in p.read_bytes()
    hashes={n:sha(p) for n,p in mapping.items()};archive=out/support
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,p in mapping.items():z.write(p,n)
        z.writestr('SHA256SUMS.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in hashes.items())
        assert all(z.read('docs/'+n)==(PROJECT/n).read_bytes() for n in ['AGENTS.md','HANDOFF.md','CHANGELOG.md'])
    delivery={'date':datetime.datetime.now().isoformat(),'apk':Path(b['apk']).name,'apk_sha256':b['sha256'],'support':support,'support_sha256':sha(archive),'root_docs_match':True,'private_data_excluded':True,'evidence':str(qa),'release_updated':True,'real_voice_services_verified':False}
    (out/'delivery.json').write_text(json.dumps(delivery,ensure_ascii=False,indent=2),encoding='utf-8');(out/'SHA256SUMS.txt').write_text('\n'.join(f'{sha(p)}  {p.name}' for p in [Path(b['apk']),archive,out/'build.json',readme,out/'delivery.json'])+'\n',encoding='utf-8');print(json.dumps(delivery,ensure_ascii=False))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
