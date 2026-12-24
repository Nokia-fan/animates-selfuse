"""Version 9 system-feature evidence, documentation and reproducible-source companion."""
import datetime,json,shutil,sys,zipfile,hashlib
from pathlib import Path
from deliver_usability import ROOT,PROJECT,read,sha,prepend

def main():
    b=read(ROOT/'build/latest.json');m=read(ROOT/'build/validation-latest.json');qa=Path(m['output']);out=Path(b['apk']).parent
    assert b['version_code']==697409 and not b['debuggable'] and m['source_release']['sha256']==b['sha256'] and sha(Path(b['apk']))==b['sha256']
    for n,h in b['source_sha256'].items():assert sha(ROOT/n)==h
    f=read(qa/'final-release.json');assert f['release_updated'] and f['api_configuration_preserved'] and f['same_role_history_preserved'] and f['validation_package_removed'] and f['new_apk_sha256']==b['sha256']
    for n in ['instrumentation-pip.json','instrumentation-notifications.json','instrumentation-recreate.json','instrumentation-archive.json','instrumentation-wardrobe.json','instrumentation-restore.json','instrumentation-recovery.json','instrumentation-drafts.json','instrumentation-draftpersist.json']:assert read(qa/n)['passed']
    for n in ['voice-acceptance.json','speech-api-results.json','private-restart.json','screen-frames.json','pip-audio.json']:
        item=read(qa/n);assert item['passed'] and item['source_release_sha256']==b['sha256']
    actual=read(qa/'real-vision.json');assert actual['source_release_sha256']==b['sha256'] and actual['own_configured_model_understands_fixture'] and actual['private_history_sent']==False
    latest={r['name']:r for r in read(qa/'results.json')['tests']};assert all(r['passed'] for r in latest.values())
    rel=Path(b['apk']).relative_to(PROJECT).as_posix();qarel=qa.relative_to(PROJECT).as_posix();reportname='MOBILE_SYSTEM_FEATURES_20261115.md';support='Animates-android-selfuse-v9-support.zip'
    report=f'''# 手机版系统小窗、通知、屏幕与原生重建

2026-11-15。{b['version_name']} / {b['version_code']}。当前系统功能依据，优先于此前“这些能力未接入”的历史时点。程序{rel}，{b['bytes']}字节，SHA-256 `{b['sha256']}`；同目录配套{support}。正式包同签名覆盖，原API字段/遮蔽非空密钥/同角色显示历史哈希保持，原四split与桌面未改。测试UID及探针交付时卸载。根三文档与副本同步，下载/缓存/临时全部G盘。

## 已实现及使用

- “手机功能→人物小窗”：Android系统2:3画中画，只留原角色渲染；返回恢复各控件原可见性，保留未完成区等原先隐藏状态。停止动作取消当前回复/录音/朗读；相机动作取新屏幕帧。PiP可见时保持原Unity运行，真正onStop停止朗读和录音。入口/比例/RemoteAction参考原qu/a.java，自用生命周期另适配，不借厂商账户/付费服务。
- “手机功能→启用后台回复通知”：默认关闭，需要系统通知许可与通道允许。仅后台完整回复提示，标题为角色、正文为“点击返回对应角色会话”，不把聊天正文放到通知；锁屏公共版本更少信息。按角色稳定ID去重，点击回对应角色。消费通知Intent后移除角色/action/data，避免后续Activity重建再次跳回旧角色。它是应用进程仍在运行时的本机提醒，不是云推送或常驻会话保证。
- “手机功能→屏幕截图与预览”：先说明用途，再系统逐会话授权；私有mediaProjection前台服务持续显示状态与停止入口。可在小窗上取一帧其他应用画面，再回本应用预览。只有再点“发送给当前模型”才上传这一帧；不会持续自动上传或保存像素到聊天档案。已有未发送草稿/请求或未处理截断时不覆盖它，须先处理再取帧。
- ImageReader请求前排空旧帧，等待严格更新的源时间戳；长边1280、JPEG不超过2MB、10秒等新帧上限、后台线程逐行处理stride padding，尺寸变化用resize/setSurface，不复用一次授权创建第二个VirtualDisplay。每会话重新授权，不缓存系统许可Intent，不开机自动捕获。使用顺序是先在主界面获取屏幕授权，再进入小窗切到其他App点相机；若还没授权，小窗相机不能取帧，先回主界面打开屏幕入口。
- ApiClient以text+image_url(data:image/jpeg;base64)提交本轮，默认用当前聊天模型；模型需支持图片。图像是临时ClientConfig字段，不入配置/存档；聊天存“本轮附屏幕截图，图像未保存在历史”标记，不在后续上下文伪装仍有图片。文字预算仍是UTF-8字节，图片另有字节边界，不冒充图片Token计费。取消/失败/停止后要重新取帧才可重新附图。
- 服务绑定时仅stopSelf不会销毁，现由end立即标closed、清active、释放reader/display/projection/通知，再stopSelf和解绑；控制器观察会话结束，关闭未发预览并取消该图片请求，普通文字不受屏幕停止影响。已上传的网络字节无法撤回，取消针对进行中请求与后续发送。
- 修复真实Mika Activity重建超时：原SDK StateFlow跨Activity保留，Java wrapper新建时不能直接再次beginLoading。现在读取kz.r1.getValue，ev.e Idle直接加载；ev.f Loaded/ev.g Loading先原生卸载，ev.h Unloading等待现有回执；onCharacterUnloaded后才加载选择角色。依据NativeBridge.beginUnloadingCharacter原分支，不伪造onCharacterLoaded，不销毁原全局Unity播放器。衣发仍以实际回执后保存。

## 实际验证

证据{qarel}。独立.validation四DEX及184运行成员与候选一致，仅调试/包资源标识等验收差异。原场景/15个Android资源、NoOp tracer契约保持。以下均为雷电14/Android14+Houdini，真机/Android15以上未测。

| 检查 | 实际结果 |
|---|---|
| 系统PiP | 实际模式进入、隐藏/返回恢复、专用固定测试Activity上继续显示角色；已看pip-synthetic.png，Ani实际可见 |
| 小窗语音 | 本机假TTS返回预合成固定WAV，原推理+AudioTrack在PiP前进120708帧并完成；第二次真实PendingIntent停止动作释放音频/原推理。不是实际TTS供应商/真人听感 |
| 通知 | 关闭/权限拒绝不投递、允许后真实getActiveNotifications、去重/私密版本/无正文、PendingIntent回Nixie、再选Mika重建仍Mika、通道关闭拦截。权限状态仅测试UID用pm revoke/grant控制；未把它当通知授权按钮全真人体验 |
| 八角色重建 | 每个角色Activity重建均收到真实加载并就绪，草稿/外观保存与实际原生衣发ID一致；Ani另穿非默认衣发恢复 |
| 屏幕合成链 | 系统同意→真实服务取其他专用测试Activity的新帧→本机预览，RGB三色像素/尺寸1280×720核对；预览0请求，明确发送恰1本机合成模型请求，content数组/JPEG头/SHA/大小验证，QA_SCREEN_OK归档但无data:image像素；停止释放、丢弃未发预览、新会话新系统许可可拒绝 |
| 自有模型真实图片 | 仅固定SYNTHETIC_SCREEN_TEST图，无私人历史；通过当前自有聊天网关收到完整结果，红绿蓝顺序正确，9.854秒为该回执当次总过程，不保证其他图/模型/应用 |
| 兼容基础 | 下表列本候选同名最新检查；详细失败/重跑保留 |

'''
    for name,row in latest.items():report+=f"- {name}：{'通过' if row['passed'] else '未通过'}，{row['elapsed_s']}秒。\n"
    report+='''
独立语音API协议7项（WAV/PCM/STT multipart/大小与取消/错误等）与主界面语音配置/加密/新进程读取、原推理/AudioTrack、私有重启保留资料另有回执。真实TTS/STT服务尚未配置，真人麦克风/听感未验；沿用v7明确边界。换装12服装/8独立发型对象、16有效组合与存档见本轮回执及MOBILE_USABILITY_VOICE；Nixie第二件仍缺对象禁用，不是付费判断。

## 中间失败、限制与后续

v8通知重建Mika真实卡住60秒，v9按SDK状态卸载修复后通知整项与八角色重建通过；不是把测试等待放长冒充修复。PiP探针初版只检查子控件visibility，后来按父容器隐藏后的实际isShown并等待系统布局；另有Accessibility文字节点CLICK、未取消系统投影弹窗挡后续菜单、UTF-8结果误按GBK读取等测试问题，修测试后重跑，旧回执在attempts。screen首个RGB断言未过，复测核对PNG及三色值通过；没有因此改动像素转换代码，不伪称定位/修复了底层颜色问题。后续增加“固定测试Activity实际可见/空闲后再取帧”的测试准备，改为真正PiP相机PendingIntent取帧，并按本轮消息数增加2判断成功，避免重复测试旧QA_SCREEN_OK假阳性；两次相机入口完整复测均通过，旧失败/成功分别保留。

雷电投影图中，PiP原生角色区域可能呈白色块；系统PiP本身已看图角色正常，固定背景画面文字/三色可读。未全面核多种App/保护内容/旋转/锁屏/系统外部撤销/长时省电。只测试明确会话停止及新许可拒绝，不声称所有系统撤销情形都已真测。Android15+音频焦点要求top app或前台服务，当前PiP朗读只在Android14实测；尚未加完整后台媒体/麦克风会话服务。应用强制停止/被杀后不保证回复与准点通知，不自动上传或登录其他平台。

尚欠：独立视觉模型配置（默认聊天模型已用固定图实测）；持续屏幕/相机理解及自然双工/连续STT；长期记忆、日记、LLM工具与持久后台任务；完整原厂界面/隐藏服务端提示词；真实语音供应商及真人听感、真机。SQLite聊天档案不是记忆日记，不把这些缺口标复现完成。

修改入口：SelfUseActivity、PipController、LocalNotifications、ScreenCaptureService、ScreenController、ClientConfig、ApiClient、NativeRuntime、tools/build.py的Manifest与版本；tests/UsabilityInstrumentation/ScreenFixtureActivity及对应验收工具。构建仍G盘JDK21/API36/BuildTools36.1+Apktool3.0.3，tools/build.py --release；验收build_validation.py --protected-release 当前正式build.json。源src/，衣发assets/，baseline四split/本机private签名/下载的Android bundles和patched catalog/SDK为本机依赖，不随源码文档ZIP分发；可由现有G盘工作区复现。Android11+/ARM64为Manifest要求，不等于都运行验收。

平台依据：[原手机PiP qu/a.java](../03-java-source/classes-dex/sources/qu/a.java)、[Android PiP](https://developer.android.com/develop/ui/views/picture-in-picture)、[MediaProjection](https://developer.android.com/media/grow/media-projection)、[通知许可](https://developer.android.com/develop/ui/compose/notifications/notification-permission)、[音频焦点](https://developer.android.com/media/optimize/audio-focus)。新增自用实现，不是恢复厂商后端。历史产物与失败不改写。
'''
    (PROJECT/'apk-reverse'/reportname).write_text(report,encoding='utf-8')
    summary=f'''## 当前手机版：系统小窗、通知和授权看屏幕已更新（2026-11-15）

当前依据：[手机系统功能与重建验收](apk-reverse/{reportname})。697409/v9同签名更新，原API/显示历史哈希保持。系统PiP角色显示/返回、小窗原推理+实际音频/停止、私密本机通知及点击回角色、授权取新帧/预览/明确发送合成链通过；当前自有聊天模型实际识别固定图红绿蓝顺序，无私人历史。Mika原生重建超时已按原SDK状态流先卸载再加载，八角色重建/草稿/外观回执通过。

APK `{rel}`，SHA `{b['sha256']}`；同目录`{support}`含根三文档/专题/源码/回执，校验自排除。原版四split/桌面/旧包保留，新增工具/缓存/临时全G盘。真实语音服务/真人听感、真机/Android15+、持续屏幕与相机/自然双工、长期记忆日记/工具任务仍未完成；投影中小窗原生层可能白块，详见专题，不能扩大为所有App和系统撤销都已验收。测试UID与探针已清理。

主要改动入口为上述专题所列Java、Manifest构建和测试工具。基础语音API/存档/换装规则延续MOBILE_USABILITY_VOICE，Nixie第二服装仍缺资源禁用。后续继续本机连续性和独立模型配置，不依赖厂商账户/充值服务。
'''
    for name in ['HANDOFF.md','CHANGELOG.md']:prepend(PROJECT/name,summary)
    p=PROJECT/'AGENTS.md';s=p.read_text(encoding='utf-8');note='- 手机版系统功能当前以 `MOBILE_SYSTEM_FEATURES_20261115.md` 的697409/v9为准；PiP/本机通知/授权单帧预览再明确发送有实际记录，原SDK重建必须读StateFlow并等待卸载回执。原厂后端未恢复，真实TTS/STT及真机未验，记忆日记/后台工具仍未做；不要把本轮固定图与模拟服务当全部能力通过。'
    if note not in s:s=s.replace('## 目标与现状','## 目标与现状\n\n'+note,1);p.write_text(s,encoding='utf-8')
    for name in ['STATUS.md','README.md','MOBILE_SELF_USE_SPEC_20261114.md','MOBILE_DESKTOP_PORTABILITY_20261115.md','MOBILE_USABILITY_VOICE_20261115.md','MOBILE_ACCEPTANCE_20261115.md']:
        prepend(PROJECT/'apk-reverse'/name,f'> 2026-11-15系统功能后续：[{reportname}]({reportname})记录v9实际PiP/本机通知/授权单帧明确发送、自有模型固定图识别和八角色重建；优先于下方旧未实现时点。真实语音/真机/完整后台及记忆日记等仍欠。')
    mapping={}
    for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:
        mapping['docs/'+name]=PROJECT/name
        for d in [ROOT/'docs',PROJECT/'work/mod_workspace/docs']:shutil.copy2(PROJECT/name,d/name)
    for p in (PROJECT/'apk-reverse').glob('*.md'):
        mapping['docs/apk-reverse/'+p.name]=p
        for d in [ROOT/'docs/apk-reverse',PROJECT/'work/mod_workspace/docs/android']:d.mkdir(parents=True,exist_ok=True);shutil.copy2(p,d/p.name)
        if p.name not in ['STATUS.md','README.md']:shutil.copy2(p,PROJECT/'work/mod_workspace/docs'/p.name)
    for prefix in ['src','assets','tools','tests','fixtures']:
        for p in (ROOT/prefix).rglob('*'):
            if p.is_file() and p.suffix in ['.java','.json','.py','.ps1','.wav']:mapping[prefix+'/'+p.relative_to(ROOT/prefix).as_posix()]=p
    for p in qa.glob('*.json'):mapping['verification/'+p.name]=p
    for p in (qa/'attempts').glob('*.json'):mapping['verification/attempts/'+p.name]=p
    for p in (qa/'wardrobe-screenshots').glob('*.png'):mapping['verification/screenshots/'+p.name]=p
    for name in ['pip-synthetic.png','screen-captured.png','screen-local-preview.png','voice-settings.png']:
        if (qa/name).exists():mapping['verification/screenshots/'+name]=qa/name
    for p in (ROOT/'evidence/acceptance-20261115-163644').glob('*.json'):mapping['verification/prior-v8/'+p.name]=p
    for p in (ROOT/'evidence/acceptance-20261115-163644/attempts').glob('*.json'):mapping['verification/prior-v8/attempts/'+p.name]=p
    mapping['verification/build.json']=out/'build.json';mapping['verification/character-resources.json']=Path(read(ROOT/'build/character-resources.json')['manifest']);mapping['docs/work/android_mod/CONTINUE_20261115.md']=ROOT/'CONTINUE_20261115.md'
    for name in ['Use-AndroidToolchain.ps1','apktool.ps1','toolchain.json']:mapping['toolchain/'+name]=ROOT.parent/'android_toolchain'/name
    readme=out/'README.md';readme.write_text(f'''# Animates Android 自用版 v9

2026-11-15，697409。Android11+/ARM64。覆盖同签名旧自用版，勿先卸载或清数据。配置/聊天保留；八角色与换装、SQLite档案、人设、独立语音API入口和本轮手机功能。点击手机功能使用2:3小窗、默认关闭的本机回复通知、逐会话系统授权的单帧本机预览；只有明确点发送才交给当前聊天模型，图像不入聊天历史，取消/失败后重发需重新取帧。先在主界面屏幕入口授权，再小窗相机取其他App画面；尚未授权先回主界面开启。真实自有模型固定测试图通过，非全部App/相机/连续看屏幕验收。

真实TTS/STT服务仍需本机填写，自动朗读默认关；已验原推理/实际播放含PiP，但测试响应是固定合成WAV，真人麦克风/听感未验。只在雷电14/Android14+Houdini实测，真机/Android15+及长时省电未验。投影中小窗原生角色层可能白块，后台进程被杀不保证回复/通知。长期记忆日记、独立视觉设置/后台工具等尚欠。详情docs/apk-reverse/{reportname}。

本ZIP含根三文档、专题、Java/assets清单、构建/验收工具、合成WAV/固定测试Activity、无密钥回执及合成画面截图；不含真实Key/配置/用户聊天数据库/私钥/原始日志。构建需现有G盘baseline、签名private、SDK/JDK、Android bundle缓存/patched catalog，不随源码ZIP分发。全部新增工具/缓存/临时在G盘；原split/桌面/历史包保留。SHA清单排除自身。
''',encoding='utf-8');mapping['README.md']=readme
    key=read(PROJECT/'work/bridge_config.json')['llm_api_key'].encode()
    for name,p in mapping.items():assert '/private/' not in name and p.suffix not in ['.db','.p12'];assert not key or key not in p.read_bytes()
    hashes={name:sha(p) for name,p in mapping.items()};archive=out/support
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,p in mapping.items():z.write(p,name)
        z.writestr('SHA256SUMS.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and all(hashlib.sha256(z.read(name)).hexdigest()==h for name,h in hashes.items());assert all(z.read('docs/'+n)==(PROJECT/n).read_bytes() for n in ['AGENTS.md','HANDOFF.md','CHANGELOG.md'])
    delivery={'date':datetime.datetime.now().isoformat(),'apk':Path(b['apk']).name,'apk_sha256':b['sha256'],'support':support,'support_sha256':sha(archive),'root_docs_match_at_packaging':True,'private_data_excluded':True,'release_updated':True,'evidence':str(qa),'real_vision_fixed_fixture_passed':True,'real_tts_stt_provider_verified':False};(out/'delivery.json').write_text(json.dumps(delivery,ensure_ascii=False,indent=2),encoding='utf-8');(out/'SHA256SUMS.txt').write_text('\n'.join(f'{sha(p)}  {p.name}' for p in [Path(b['apk']),archive,out/'build.json',readme,out/'delivery.json'])+'\n',encoding='utf-8');print(json.dumps(delivery,ensure_ascii=False))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
