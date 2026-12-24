from pathlib import Path
import shutil
P=Path(__file__).resolve().parents[3]
entry='''## 真实分块语音通过，连续语音候选开发（2026-11-16 20:40）

697447（202340目录，d6e80e77…）的native-speech-20261116-203103实际13项通过：真实百炼固定句进入原JNI推理/AudioTrack、完整播放回调、停止清理和取消后不重启；本次首段实际播放1150ms，不能作为普遍延迟保证。QA与instrumentation UID均已卸载。real_playing-0/4两帧已看，角色口部和动作变化可见；不以静态帧认定口型音素同步或真人听感通过。原results.json中的mouth_visual_review=false保留为自动测试当时记录，本段补充后续人工看图观察。

连续语音新增SpeechSegmenter与VoiceController.beginContinuousRecording/isBusy，OriginalConversation显式前台循环、OriginalMobile菜单入口。参考work/continuous_voice.py的本机能量VAD，不是原厂隐藏实现：16kHz单声道、20ms帧、200ms起声、800ms静音收尾、300ms预录、15秒活跃段上限；手机保守RMS底限200，需真人麦克风调参，区别于EXE配置。30秒纯静音不上传且可继续等待；一旦已起声允许完成有界句段。播放/合成/识别/聊天期间不再次收音，captureWorker覆盖录音结束到STT上传的交接窗口。手动开启需已有TTS/STT+自动朗读设置和麦克风许可，另有自动发送提示；切后台、离开会话、角色切换、停止或接口失败关闭，不持久化开启。不是全双工抢话/云端实时听写。

tests/SpeechSegmenterTest.java固定PCM10项通过（evidence/vad-20261116-2040/results.txt），静音、噪声、起止、前置音频、上限与帧契约；没有真人麦克风。ContinuousVoiceInstrumentation与verify_continuous_voice.py新增，计划验证虚构识别结果→原会话→loopback回复归档、忙时不重复录音、错误/后台/离开/停止清理，尚待实际运行。源码备份backups/before-continuous-20261116，未修改正式v9或protected工程。

中间outputs/20261116-203351（同697447，f4335a89…）构建期间源码改动，已标NOT_FOR_DELIVERY.md，未安装验收，不用其构建后哈希冒充编译输入。正在重新构建697449，后续build_offline_probe.py已加编译前后源码一致性断言，旧受验697447仍只指202340/d6e80e77。工程内implement_continuous.py/checkpoint工具是已执行的一次性编辑记录，不应重复运行。

正式main保持v9；本轮仍是候选开发，不宣称全部体验一致。剩余真人麦克风/听感/真机后台验收、用户暂缓的原介绍视频、缺失Nixie服装、原厂服务端提示词和视觉服务缺口继续保留。

'''
for rel in ['HANDOFF.md','CHANGELOG.md','apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md','work/android_original_ui/CONTINUE_20261116.md']:
    p=P/rel;s=p.read_text(encoding='utf-8');first,sep,rest=s.partition('\n');p.write_text(first+'\n\n'+entry+rest.lstrip('\n') if first.startswith('# ') else entry+s,encoding='utf-8')
for folder in ['work/android_mod/docs','work/mod_workspace/docs']:
    for name in ['HANDOFF.md','CHANGELOG.md']:shutil.copy2(P/name,P/folder/name)
    for rel in ['MOBILE_ORIGINAL_UI_RESTORE_20261116.md','apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md']:
        target=P/folder/rel
        if target.parent.exists():shutil.copy2(P/'apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md',target)
