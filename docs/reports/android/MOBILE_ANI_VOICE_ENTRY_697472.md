# 阿妮体验版 697472 · 实时语音字幕与进场

2026-11-28。用户指出实时语音应在会话中显示听到的内容，说完直接发给阿妮，手动输入框仍作打字用。本版在 697471 音色、录音与进场修正上完成该流程。

## 使用

进场先显示黑底阿妮圆头像和细白转圈。角色就绪后进入会话，慢网问候继续在后台请求。点麦克风并允许录音后，可以直接说话。听到的内容显示在独立字幕中，停顿后送入对话，打字草稿独立保留。再次点麦克风可关闭。打开麦克风时以当时的语音配置开始新的采集会话。新版支持 Android 11 起的 arm64-v8a 设备，签名可覆盖同包名的此前阿妮体验版。

## 行为与证据

- 音色。Windows 启动配置的 Ani 九档使用相同的 CosyVoice v3 Plus A 版，音高和语速均为 1.0，默认供应商音量。697470 的 Android 默认音色和试听 WAV 已相同。本轮构建直接复制 Windows 当前路由和其已确认的 WAV（SHA-256 `6bdf2481bc6e188de3a1dda4505f41c33455d9255e627298989ee6380a9e3dc5`）。对话朗读增加连接预建、文本合并和首段 PCM 缓冲，1200 ms 目标储备并设 900 ms 等待上限。自然度和连续听感还需用户判断。
- 麦克风。697470 在 OPPO 上确实启动过采集，约 30 秒未检测到一句话后自行结束并重开。新版改为显式开麦期间使用同一个 AudioRecord，采集优先使用语音识别源，依据轻声门限、静音与回声判断分句。识别服务失败只影响本句，录音设备实际无法工作才关闭麦克风并提示。
- 实时字幕。持续送百炼 20 ms 音频帧时同时接收服务端 VAD 的滚动字幕，显示 `text` 和 `stash`。识别结束后合并最终文本，再直接提交一次聊天请求。中间字幕始终作为只读显示，草稿存储和手动发送入口独立，识别前中途停止会回收录音和连接。[百炼服务端事件](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-server-events)
- 进场。697470 OPPO 冷启的角色加载耗时约 5.51 秒，角色完成后才请求问候，问候另耗 3.38 秒。697471 将角色与问候并行，真机看到了黑底头像加载页，角色在加载页出现后 7.05 秒就绪，慢网问候未完成时加载页在 9.00 秒开放。697472 将白线改细，并改为角色就绪即开放。网络问候失败仍会在会话中显示失败状态。
- 本地检查。真实 Java WebSocket 实现在回环服务上验证了音频尚未上传结束就已收到并显示可用的增量内容、两段最终转录合并一次、普通手动识别仍需 commit。固定 PCM 的轻声、回声、预录、尾静音用例和已有 209 项首段缓冲断言经核对通过。回环与固定 PCM 均与真人麦克风证据分开。

## 构建与版本

工程为 `work/android_ani_trial`。在项目根目录使用 `work/bridge_env/Scripts/python.exe` 执行 `work/android_ani_trial/tools/build_offline_probe.py --native`，然后用同一 Python 运行 `work/android_ani_trial/friends/build_friend.py --personal --base-build <该次签名基线旁的 build.json>`。源码备份在 `work/android_ani_trial/backups/before-voice-entry-697471` 和 `work/android_ani_trial/backups/before-live-captions-697472`。

发行 APK 在 `outputs/Ani-Android-Trial-Embedded-697472`，SHA-256 为 `0c82337b6d49449e958f0beccf634f1cc509f358dbd831960f84ac2b0eb70edd`。内置 API 密钥可以从 APK 提取，适用于用户本机私用。中间验证见同目录专题 `MOBILE_ANI_VOICE_ENTRY_697471.md`，设备验证记录位于 `work/android_ani_trial/evidence/voice-entry-697471` 和 `work/android_ani_trial/evidence/voice-entry-697472`。

## OPPO 实测与本版遗留

同签名覆盖升级成功，应用 UID、首次安装时间、APK 哈希一致。真机从加载页出现到角色就绪开放约 7.03 秒。该轮真人开口 694 毫秒后收到首个滚动字幕，先于断句约 1.52 秒。最终识别收到后约 50 毫秒发起聊天请求，约 3.62 秒后回复的 AudioTrack 启动。没有记录用户实际话音及文本。

Windows 主机对现有合成示例走同一 Java 百炼实时客户端，录音尚未发完时得到 16 次字幕更新中的第一条，最终识别命中测试关键词。用户随后发现外放会被麦克风误当作插话，开麦的提示会盖住字幕，关麦会丢掉正在识别的句子。这三项由 697473 后续修订。本版已复制至 U 盘，可用新版本覆盖。
