# 手机语音连贯性：参考 EXE 的适配

## 手机语音连贯性候选697459已验证（2026-11-16 23:12）

本轮依据apk-reverse/MOBILE_SPEECH_FLOW_20261116.md。已核对EXE当前speech_buffer.py/speech_words.py/continuous_voice.py及非敏感配置；移植适用的1200ms音频储备、900ms等待上限原则，放在原JNI推理之前，避免只延迟声音。手机仍完整回复一次TTS，不重排原话、不切碎上下文、不裁剪静音、不照搬桌面jieba依赖。模型完整回复等待和网络长停顿未解决，非全双工或真人听感验收。

独立候选：work/android_original_ui/outputs/20261116-230143/Animates-original-ui-native-probe.apk；622400000字节；SHA-256 7b07cca6a3cb467a5ced8ec855e2efdab98328d72c4027508cc8f7109ed39489。正式v9及protected源码、EXE配置未动；真实凭据QA/探针已卸载确认。对应源码文档ZIP由package_candidate_support.py输出至新support-*目录，package.json记录精确位置/哈希。

修改：engine/src/local/animates/selfuse新增SpeechStartBuffer，VoiceController在角色推理前有界储备并清理取消定时器，VoiceConfig增加audioReserveMs/audioWaitMs，VoiceSettingsDialog提供1200/900和0/0预填及保存/范围校验。备份before-speech-reserve-20261116。新增验证工具verify_flow_settings.py；StreamingNativeInstrumentation增加储备前取消、断线、计时放行，verify_native_speech.py记录安全时延并严格核验凭据UID清理。无新下载/依赖，全部G盘。

验证：SpeechStartBufferTest 209项固定PCM断言通过（含200组随机分块，字节/顺序/单一first不变）；speech-flow-settings-20261116-230615实际UI 8项；streaming-native-20261116-230847原JNI/AudioTrack 17项、7个受控WebSocket会话；native-speech-20261116-231001真实百炼固定句及原链 13项通过。此固定句从调用TTS到实际播放1323ms，初始储备157ms即满足目标提前放行，不等900ms；这些是单条观测，不是LLM端到端、A/B优劣或普遍延迟保证。real_playing-2.png已看，角色可见，不以此判断音素同步和听感。上一轮697457的三轮核心业务验收为该版本记录，本轮只重跑与语音改动相称的检查。

STT：已有EXE式20ms帧、比例3、200ms起声、800ms收尾、300ms预录；手机底限200与桌面12不同，未经真实设备材料不强行降低。用户明确需其提供资料/调整的部分等消息：音色/语速偏好、手机实际录音/环境样本、自然停顿/抢话偏好。暂不索要资料、不自动录音或克隆声线。后续若要LLM边生成边说，单独明确与当前截断不朗读约定的取舍。

使用：语音设置选择连贯方案并保存；手机原即时播放可0/0恢复。试听使用已保存的缓冲参数。构建tools/build_offline_probe.py --native；证据/使用说明及本轮专题已纳入配套源码文档包。


## 来源与适用范围

用户要求先参考成熟EXE方案，资料和听感偏好等需用户介入部分等后续消息。已核对reverse/00-report/SPEECH_FLOW_EXPERIMENTS_20261116.md、work/speech_buffer.py、speech_words.py、continuous_voice.py及bridge_config的非敏感相关字段。EXE当前为hybrid分句、6字符尾窗、jieba词界、1200ms音频储备/最多900ms等待、450ms文字等待；VAD RMS底限12/噪声比3/起声200ms/收尾800ms。

手机当前OriginalConversation只在完整回复归档后调用TTS，把整段回复交给同一合成请求。它不在LLM增量中切字，不能为了套用jieba另行切碎完整上下文、增加逐句语调重启或改变截断不朗读的已验业务。本轮不重排语序、不改模型提示词、不新增LLM/分词依赖、不裁剪轻声或静音。EXE语音实验本身也未通过真人听感验收，不称其为已证明自然度最优。

## 已实现，设备回归进行中

在独立engine/src新增SpeechStartBuffer，把EXE动态音频储备原则放在原JNI推理之前：默认1200ms已收PCM可放行；不足则首PCM后最多等待900ms；合成完成提前放行。Android UI调度可能影响实际等待，不保证绝对延迟上限。储备前不向角色送音频，避免只延迟AudioTrack而拉开口型。已开始后沿用原连续队列，不增加段间静音。

仅实时分块TTS走该路径，兼容HTTP整段音频已完整返回，沿用原路径。保持单次TTS请求和单一native first标记；取消/断线/角色未就绪清理定时器和缓存，旧generation不继续送音频。VoiceConfig持久化audioReserveMs/audioWaitMs，设置页支持1200/900预填与手机原即时0/0回退，范围0–3000/0–2000。预填须保存，试听使用已保存缓冲参数。

收音SpeechSegmenter此前已移植EXE的本机能量VAD：20ms帧、噪声自适应比例3、200ms起声、800ms静音、300ms预录和有界长段。手机底限仍200；不根据桌面麦克风值12猜改手机阈值，不把VAD等同识别准确率提升。连续语音仍是轮流收音/回复，非自然双工抢话。

备份work/android_original_ui/backups/before-speech-reserve-20261116。protected android_mod/src、正式v9、EXE代码与配置未修改。

## 验证及待用户部分

SpeechStartBufferTest：209项通过（9项边界行为及200组随机PCM分块），证据evidence/speech-reserve-unit-20261116/results.json。验证足够即播、900ms到期无新网络包也放行、短回答完成提前播、取消丢弃旧帧、0/0回退、原样/顺序/首帧标记。不是听感验收。

候选697459构建中；原JNI/AudioTrack回归、实际设置保存/回退尚待设备验证。不得把本机测试当设备或真人结果。

等用户消息后再处理：偏好的音色/语速及原声参考；手机实际型号与环境下的真人录音/轻声/噪声样本；自然停顿与抢话偏好。未获得材料前不启动真人录音、不做音色克隆、不更换服务或聊天模型。当前没有需要立即打断用户的问题。

## 设备回归进展

697459已安装，speech-flow-settings-20261116-230615实际UI八项通过：默认1200/900、即时0/0、重新打开恢复、连贯预填、持久化、越界不保存。streaming-native-20261116-230847通过17项/7个固定loopback WebSocket会话，使用真实原JNI和AudioTrack：首PCM储备先于native inference、储备取消无迟到启动、储备中断线不播、900ms定时无后续包仍进入引擎、边合成边播放、完整完成、播放中取消/断线及焦点停止。没有真实STT或真人收音。

延迟边界：当前仍等完整聊天回复后才发TTS，模型首字/完整文本等待与网络长抖动未被此改动消除。EXE逐句抢先合成与手机“不朗读最终截断回复”的现有约定存在取舍；本轮不更改这个约定。若以后要边生成边说，需要单独明确允许已经读出的半段不可撤回，并按EXE分句器/词界保护路线验证，不能只装jieba就称语序自然。
