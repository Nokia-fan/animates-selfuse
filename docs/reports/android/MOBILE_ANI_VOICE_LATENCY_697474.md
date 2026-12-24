# 阿妮体验版 697474 · 外放门控与分段延迟

2026-11-28。用户在 697473 上仍感到外放自扰和语音对话慢。OPPO 的两次真实语音从发起聊天到实际音轨启动分别约 13.35 秒及 18.81 秒。手动关麦后的最终识别只有 117 毫秒，220 毫秒已发出聊天请求，打字草稿仍在。此前没有独立模型首字与合成首包的时间，复核不能把 13–19 秒全部归为任何单一环节。

## 改动

- 外放或路由尚未知时，阿妮的音轨播放期间暂停麦克风帧进入识别，系统录音设备继续保持。音轨完成并经过短尾音保护后自动恢复收音。能明确识别出的有线、USB 或 BLE 耳机仍走回声判断与真人插话路径。普通蓝牙媒体设备也可能是音箱，按外放处理。
- 实时语音本地静音断句由约 800 毫秒缩至 500 毫秒。保留动态只读字幕、自动提交、无应用开关麦提示、手动关麦结算与独立打字草稿。
- 确认用户开口后即准备 CosyVoice 连接，与 ASR、DeepSeek 请求重叠。准备后 12 秒未被使用则回收。实时语音回复的起播储备上限 700 毫秒、最多等 450 毫秒，比 697473 的 1200／900 毫秒短。回复早期分段仍保持标点和文字顺序。
- 聊天 SSE 请求采用无压缩编码，允许系统回收成功请求的连接。追加本机阶段时间日志，记录模型提交、HTTP 响应头、首个可见文本、首块 PCM、起播缓冲放行和 AudioTrack 开始。日志只含阶段与 HTTP 状态，不含原文、录音和密钥。Windows 配置、DeepSeek 模型及 A 音色沿用。

## 证据和边界

Windows 主机用同一配置的聊天 API 做一次固定短问句，HTTP 响应头 5.16 秒，首个文本 6.62 秒。此次测试只衡量上游短请求，Windows 界面的完整实时体验以及手机网络均另有变量。

固定 PCM 与 209 项缓冲断言通过。回环试验用连续的固定发声帧模拟外放，识别端在播放门控期间没有接到录音，解除门控后以同一个 AudioRecord 模拟实例继续识别。手动关麦单次结算、静音关麦不提交均再次通过。

变更位于 `work/android_ani_trial` 的 `LiveMicrophone`、`LiveSpeechGate`、`VoiceController`、`ApiClient`、`MemoryConversation` 与 `OriginalConversation`。构建用 `tools/build_offline_probe.py --native`，再以 `friends/build_friend.py --personal --base-build <该次签名基线旁的 build.json>` 打包。旧源备份在 `work/android_ani_trial/backups/before-voice-latency-697474`。本机阶段回执位于 `work/android_ani_trial/evidence/voice-entry-697474`。

发行 APK 为 `outputs/Ani-Android-Trial-Embedded-697474/Ani-Android-Trial-Embedded.apk`，SHA-256 为 `2380af110552363f7812adc19127b4c6b9ce54c73cbea4241f12259f10e5fe33`。包内默认密钥可提取，按用户要求只用于本机自用。

OPPO Reno8 5G 已从 697473 覆盖安装，签名、UID、首次安装时间及设备上的 APK 哈希核验通过。系统接受了普通桌面入口启动并记录 Activity 初始化为 612 毫秒，当时手机仍在锁屏。697473 及之前的真机加载时间、识别和起播指标保留在各版回执。697474 的真人外放抑制、耳机插话和端到端提速仍需亮屏实际录音。U 盘 L: 上的 `阿妮体验版-内置API-697474.apk` 已重新核对 SHA-256 与签名。
