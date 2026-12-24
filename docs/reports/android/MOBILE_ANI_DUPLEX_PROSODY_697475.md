# 阿妮体验版 697475 · 外放插话、口语朗读与原字幕位置

2026-11-29。以 OPPO Reno8 5G 的 697474 实机和同一 Windows 网关、同一阿妮 A 音色复核。

## 速度实测

697474 手机记录中，多轮从断句提交到最终识别约 0.18–0.33 秒。两轮聊天请求至可见模型首字为 4.76 秒和 10.21 秒。另有多轮在尚未见首字时发生新的本机语音起点，旧实现会在响度起点即取消正在等结果的请求。日志没有原话，无法据此判断每一段起声是实际讲话还是误触发。主机向同一网关发一条固定短问句，HTTP 响应头 2.33 秒，首字 3.37 秒，完成 3.88 秒。不同句子和网络时段的延迟会变。新版推迟到有实际可辨别的识别文本才取消旧回复，仍保持流式文本、合成提前建连和实时播放。

## 朗读输入和声音

现用阿妮 A 是 CosyVoice v3 Plus 复刻音色。此类型不支持独立的 `instruction` 发声指令。SSML 的单次输入模式不适合当前双向流式。新版给聊天模型简短的口语表达要求，由模型写成能直接说出口的句子，并保留提问所需细节。可见回复原样保留，送 TTS 的副本清理常见 Markdown 符号、保持标点并按完整意群发送。该处理在本机完成，不增加转译模型调用。[百炼实时语音合成](https://help.aliyun.com/zh/model-studio/realtime-tts-user-guide)

以 A 音色、相同台词及固定种子分别用 8 个短片段和 3 个完整意群实际合成。两份 PCM 逐字节相同，合成首包分别为 1.20 和 1.09 秒。再保持台词词语不变，调整语义停顿标点，返回不同 PCM，首包 1.08 秒。自然度通过口语台词和语义标点来调整，最终仍以真人听感判断。

## 外放与字幕

恢复外放时连续收音。优先采用 Android 的语音通信用途录音源，能用时为该录音会话启用系统 AEC。另将阿妮实际播放 PCM 与麦克风做相关比对，扣除相关回声。播放中有疑似人声时仍允许识别，用渐进的识别文本确认插话并过滤自说内容，候选未确认时维持朗读。真实人声的确认依赖当前回声、麦克风音量和云端首段识别时间。只有最终文本用于发送。关麦结算和打字草稿独立保留。[Android AEC](https://developer.android.com/reference/android/media/audiofx/AcousticEchoCanceler)

真人字幕回到原会话下方的 transcript 槽，语音字幕与阿妮字幕共用显示区域，按先后显示。原先浮在输入区的 TextView 气泡移除，打字框继续承担手动输入。

## 构建和验证

修改入口位于 `work/android_ani_trial`，包括 `LiveMicrophone`、`PlaybackEchoReference`、`VoiceController`、`SpokenPhrases`、`OriginalConversation` 和 `OriginalUiActivity`。构建用 `tools/build_offline_probe.py --native`，接着用 `friends/build_friend.py --personal --base-build <基线旁的 build.json>` 生成同签名内置 API 版。改前备份为 `backups/before-duplex-prosody-697475`。

固定 PCM 已核对纯外放相关分量和混合的人声残余，短 token 形成完整意群、保留标点及 209 项起播缓冲回归通过。真实网关与语音样本及脱敏结果位于 `work/android_ani_trial/evidence/duplex-prosody-697475`。上述检查与真机的外放双讲、字幕视觉及听感分开记录。

发行包为 `outputs/Ani-Android-Trial-Embedded-697475/Ani-Android-Trial-Embedded.apk`，SHA-256 为 `ca71414b2390c27010f78a81ff60d2934c205299745e311ece3f5545f7c802fd`。已在 OPPO 从 697474 同签名覆盖，应用 UID、首次安装时间和 APK 哈希一致。锁屏下系统接受桌面入口，Activity 初始化为 431 毫秒，亮屏后的完整加载时间另计。U 盘 `L:\阿妮体验版-内置API-697475.apk` 已重算哈希并验证 APK 签名。包内有本机三项 API 默认凭据，可被提取，供用户自用。
