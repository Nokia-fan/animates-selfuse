from pathlib import Path
import shutil
P=Path(__file__).resolve().parents[3]
entry='''## 手机真实模型与分块语音修复（2026-11-16 20:32）

own-api-20261116-202404：697445使用本机原网关及deepseek-v4.1-flash，原会话控制器实际提交固定虚构问题，真实流式回复及完整问答SQLite归档6项通过；私有配置导入Keystore、明文暂存删除，QA应用与instrumentation UID均已卸载。不是真人对话质量验收。主机llm-connectivity-20261116-201001 urllib请求403，之后llm-desktop-contract-20261116-201244按EXE实际completion_payload和aiohttp传输得到200及预期标记；前一次403不能认定当前网关不可用。没有切模型或修改正式配置。

697443分块验收streaming-native-20261116-200355发生Thread.stop异常：Playback继承Thread，音频焦点回调中未限定stop()错误调用Thread.stop。697445改为VoiceController.this.stop并核代次/当前播放器。201128安装卡顿，退出并重启雷电及SDK ADB重连后恢复，不能认定旧原生退出卡顿已修复；没有修改防火墙。201128失败记录保留。

697445的streaming-native-20261116-202113提前播放通过但完整结束失败。697447让同speechId/代次的重复first音频块复用播放队列，避免取消前段音频。streaming-native-20261116-202921实际11项通过：原JNI就绪、合成尚未结束时AudioTrack提前播放、完整播完、合成中取消后不重启、断线停止部分音频、实际音频焦点丢失安全停止。4个loopback固定PCM会话，无真实供应商调用；不替代真人听感。原生回调重复first的次数尚未单独统计，已验证修复后的行为。

最新完整候选697447：work/android_original_ui/outputs/20261116-202340/Animates-original-ui-native-probe.apk，622387712字节，SHA-256 d6e80e777185a85ff00b6d26f08a8c0e87d4d48977b4506ea5f325b35c1e1e16。源码备份before-streaming-20261116；修改在独立engine/src和原UI适配工程，未修改protected旧engine。NativeSpeech真实固定句回归正在进行，结果尚未确认。Ani的selector-native-20261116-195110/Ani.png已看，原角色/原会话控件正常；至此该轮八角色图均已看。

正式main仍v9，候选未正式发布。连续收音/VAD尚未实现；真人麦克风、听感、真机后台行为待验。原介绍视频按用户要求暂缓，Nixie缺失服装及原厂服务端提示词缺口仍在。新增验证入口verify_own_api.py、OwnApiInstrumentation、verify_streaming_native.py及StreamingNativeInstrumentation；配套交接ZIP待本轮结果收齐后生成。

'''
for rel in ['HANDOFF.md','CHANGELOG.md','apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md','work/android_original_ui/CONTINUE_20261116.md']:
    p=P/rel;s=p.read_text(encoding='utf-8');first,sep,rest=s.partition('\n');p.write_text(first+'\n\n'+entry+rest.lstrip('\n') if first.startswith('# ') else entry+s,encoding='utf-8')
for folder in ['work/android_mod/docs','work/mod_workspace/docs']:
    for name in ['HANDOFF.md','CHANGELOG.md']:shutil.copy2(P/name,P/folder/name)
    for rel in ['MOBILE_ORIGINAL_UI_RESTORE_20261116.md','apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md']:
        target=P/folder/rel
        if target.parent.exists():shutil.copy2(P/'apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md',target)
