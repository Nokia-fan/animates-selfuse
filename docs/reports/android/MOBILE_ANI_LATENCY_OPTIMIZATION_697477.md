# 阿妮实时语音延迟优化 · 697476 起的隔离候选

日期为 2026-12-02。继续使用原 DeepSeek 路线、Windows A 音色和雷电内验收范围。用户正式包仍是 697475。新增的 APK 为独立 `.validation` 候选，未安装或发布。

最新 697479 未达到验收标准。Windows 三窗口 12 轮均完成，句末到 PCM 备好为 P50 5.409 秒、P90 6.353 秒、P95 6.896 秒，8 轮超过 5 秒。当前雷电隔离实例未完成系统启动，实际起播和连续播放未测。最低门槛与基线见 `MOBILE_ANI_LATENCY_ACCEPTANCE_20261202.md`。

## 本轮改动

- 697476 的 `BailianRealtime` 在全部帧已经交给连接、仍未收到服务端开口确认时，最多等 350 毫秒再发送 `session.finish`。已收到开口、字幕或最终识别时立即结束。百炼文档说明服务端未检测到口述时，`session.finish` 可以直接结束会话。具体握手、会话就绪、结束提交和收到最终结果均有时间标记。[百炼实时识别 WebSocket 流程](https://www.alibabacloud.com/help/en/model-studio/qwen-asr-realtime-interaction-process)
- `ApiClient` 为实时语音的直接 SSE 路径增加一次空流恢复。仅在 HTTP 200 且正常结束、整轮无可见文本时走同一模型重试。收到有效正文、鉴权失败、内容过滤、部分响应断开或记忆工具分支仍使用原处理。重试全过程是一笔本地对话，重试耗时仍计入该轮时延。
- `LiveSpeechGate` 将最后一个被门控视为讲话的帧计时交给 `LiveMicrophone`。Android 验收脚本用真实播放游标、最后讲话帧、字幕事件、恰好一组入库记录和播放缓冲欠载共同判定。原隔离包只有尾部估计值，该值只能发现可能超标，无法作为达标证据。
- 697477 在开麦和识别结算后准备一个下一句识别连接，一次只保有一个，闲置 12 秒释放。等到本地语音门控确认才发送音频。主动关麦和异常会取消闲置连接，已开始的一句沿用关麦收尾流程。预备连接未就绪或已失效可在发送前退回普通连接。隔离的固定 PCM 入口没有模拟真实麦克风和 AEC，主机 `--paired` 则明确控制有无 ASR 预备。
- 697478 的实时语音朗读，在开头至少有 8 字并遇到原文中文逗号、且没有待清理的链接或标记时，提前把第一个意群交给现有 A 音色。用户看到的回复和实际提交给合成的标点保持一致。后续分句仍采用原判断。
- 697479 在开麦后第一次检测到语音、模型请求尚未开始时，用一次短超时的 HEAD 准备原网关连接。HEAD 只走当前 API 地址，携带现有授权，无文字或音频请求体。普通聊天请求独立发出，准备失败或未完成时仍走现有流程。

## 验证进展

- 697476 用 697475 相同固定音频跑完 3 个窗口、12 轮。12 轮均拿到 PCM 并完成主机链路，中位数 5.680 秒，P90 9.320 秒，P95 11.820 秒。11 轮超过 5 秒，3 轮超过 8 秒。最慢句有 5.568 秒停在 ASR，模型路径本组 P90 为 7.189 秒。样本结果仍超标。
- 697479 的本地回环重复十次通过，覆盖 5 种 SSE 场景和 3 种 ASR 场景、首个意群和 HTTP 连接复用。包含空流只重试一次、过滤无重试、入队文字不丢不重、延迟开口确认、预备连接复用、无开口有界结束。用本机 HTTP 对照确认 HEAD 不发送请求体，404 后聊天 POST 沿用同一 TCP 连接。既有外放门控、插话判定、角色动作标记及文本流用例通过，声音相关用例使用固定 PCM。
- 697477 三窗口共 12 轮，按同一个固定句交替开关提前 1.2 秒连接，每组 6 轮均完成。两组 ASR 句末中位数均为 0.556 秒，直接组及提前组最大分别是 0.597 和 0.670 秒。这批没有出现 697476 的识别长尾，无法确认提前连接在低网速或首次开麦时能消除长尾。提前组和直接组的句末到 PCM 中位数分别为 5.255 和 4.691 秒，组间模型时间和首个朗读意群等待不同。`prepare-ab-697477.json` 保留每轮结果。
- 697478 用两个固定句，每句前后两段之间预设 1.8 秒，以相同台词和同一 A 音色做三个窗口、六对对照。12 轮均收到音频。有声 PCM 中位数从 2.509 秒降至 0.713 秒，范围分别为 2.503–2.551 秒和 0.676–0.757 秒。因为流式调度改变，固定句的两组 PCM 哈希与长度有差异。合成结果出现时间已确认。实际播放是否连贯、停顿及听感仍待验收。`tts-clause-ab-697478.json` 保留证据。
- 网关连接拆分试验做了三个窗口、12 轮。Windows 新建 DNS/TCP/TLS 中位数 1.271 秒，P90 3.079 秒，最大 4.107 秒。11 轮正文从连接完成起算的 P90 为 2.860 秒。另一次 8 轮短句 HEAD 对照的 4 次 HEAD 均返回 404，清空响应后都沿同一连接发出聊天 POST。它支持继续验证客户端提前建立连接。`gateway-connection-split.json` 和 `gateway-head-ab.json` 分别保留两组记录。
- 三种思考参数各四轮。在同一个模型和网关上分别使用 `thinking.type=disabled`、`reasoning_effort=none`、两者同时设置，12 个 HTTP 200 结果均出现 `reasoning_content`。记录只统计字符数。试验未找到能使当前网关停止发送推理内容的参数组合，正式参数没有修改。第一组 128 输出上限下还出现三次 `length`，其中一轮没有正文。`gateway-thinking-ab.json` 保留证据。DeepSeek 官方文档描述的是其官方入口，不能代替现用网关的实测。[DeepSeek 思考模式](https://api-docs.deepseek.com/guides/thinking_mode)
- 697479 三个窗口同句交替测试 HEAD，各六轮，均使用 1.2 秒 ASR 准备及首个意群优化。每次 HEAD 均在模型 POST 前结束，6 对里有 4 对句末到 PCM 更快。按最近秩法，HEAD 组及直接组分别为 P50 5.347 和 5.409 秒、P90 6.353 和 6.896 秒。模型请求到首字的组中位数由 4.090 降至 3.628 秒。对照组也可复用 JVM 内已完成的连接，6 对样本中的模型时间仍有波动，不能把这组差值外推为 Android 稳定提速。`model-head-chain-ab-697479.json` 保留结果。
- 雷电隔离实例从带进程级兼容标记的启动命令运行，仍未完成 Android 启动。运行时两个图形 DLL 的哈希与安装载荷一致。雷电启动会重写隔离虚拟机的计时模式。1 核和 2048 MiB 的隔离启动仍未出现可用 Android，直接通过雷电自带虚拟机工具运行隔离机返回 `E_FAIL`。已注销临时测试注册项、恢复隔离机参数并退出。未改原实例数据及系统虚拟化设置，未连接实体设备。

Android 考核脚本已经增加每窗口进程冷启、每窗口末轮前默认空闲 60 秒、唯一日志标记和按门槛自动评分。计时解析、否则拒绝通过的边界测试、Java 编译和 DEX 转换通过。脚本能在雷电恢复后测 30 轮，但仍需实际运行并核对加载画面和听感。

## 产物与复验入口

| 版本 | 包路径（从 `work/android_ani_trial/outputs` 起） | SHA-256 |
| --- | --- | --- |
| 697476 | `20261202-004842-496742/Ani-trial-validation.apk` | `d07bd5f6564f778209c683dc3200aa1cb92d1b830821a68ef47cfcd59c031086` |
| 697477 | `20261202-005451-886757/Ani-trial-validation.apk` | `abb0052aba8caec50f9e7dcc6afd7332e295599396bfa65108d15bebf2c40d6f` |
| 697478 | `20261202-010556-597497/Ani-trial-validation.apk` | `e9593e75d001594216befe2539317c1fac9d85a95c21c040000bae0e9a04f35a` |
| 697479 | `20261202-011255-443794/Ani-trial-validation.apk` | `9f345a8d634bd8466a88b42f1a21017818402cfa809d20954bdbc838aad228aa` |

- 从项目根使用 `work/bridge_env/Scripts/python.exe -B` 和 `work/android_ani_trial/tools/build_offline_probe.py --native --validation` 构建。构建清单 `build/validation-latest.json` 指向最新隔离构建，`build/latest.json` 仍是 697475。可恢复源码见 `work/android_ani_trial/backups/before-voice-latency-697476`、`before-asr-preconnect-697477`、`before-voice-first-clause-697478`、`before-model-transport-warm-697479`。
- 从 `work/android_ani_trial` 用 `tools/bench_voice_latency.py --record build/validation-latest.json --windows 3 --turns 4 --gap 35 --prepare-ms 1200 --model-head-ab --output <新证据路径>` 复跑最新主机全链配对。合成独立对照改用 `--tts-clauses`，网关试验入口是 `tools/bench_gateway_latency.py`。Android 路径 `tools/bench_android_voice_latency.py --serial emulator-5556 --windows 3 --turns 10 --gap 60 --output <新证据路径>` 只接明确指定的模拟器或回环序列号，且要求 Android 已完成启动。真实播放、字幕视觉、音色听感和黑底头像遮罩仍待雷电运行。当前门槛与历史采样见 `MOBILE_ANI_LATENCY_ACCEPTANCE_20261202.md`。
