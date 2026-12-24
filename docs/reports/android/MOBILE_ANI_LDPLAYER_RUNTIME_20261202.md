# 阿妮 697479 雷电运行验收 · 2026-12-02

## 2026-12-03 · 百炼同款 DeepSeek 两批共 60 轮通过，安卓直连验证 10 轮

雷电 697515 通过电脑转发至百炼，两批 60/60 正确出声，中位 2.453 秒、P90 2.849 秒、P95 3.127 秒、最长 3.932 秒。697516 安卓直连单窗 10/10 正确出声，中位 2.238 秒，仍待直连整批复测。79 次模型预算预留 0.679996 元。正式体验版 697475。16 份历史验证 APK 已差分备份并逐包还原比对，净减少独立 APK 存储约 4.99 GB。普通验证版本与计量验证版本均用原证书签名。结果、源码、哈希、构建及恢复方法见 `apk-reverse/MOBILE_ANI_BAILIAN_COMPARISON_20261203.md`。

百炼正文返回是主要提速阶段。三次空闲冷启动 5.729–7.256 秒，重负载窗口一次 26.788 秒。70 轮均逐字、单次归档、字幕、播放完整、零欠载。普通验证包和带本机预算检查的隔离包分别由 `build_697516_plain_validation.py` 和 `build_697516_validation.py` 生成，正式配置未切换。

## 2026-12-03 · 697515 插话与音量恢复通过，网关响应仍未达标

雷电 697515 两批六窗 60 轮逐字、字幕均通过，57 轮出声、完整播放且原始欠载零次，另 3 次模型响应头超时。首声中位 3.628、P90 5.173、P95 5.894、最长 6.859 秒，按出声轮计算，两批均未通过。三次混音在用户有效起声约 120 毫秒后降音量，纯回声未触发，关麦发送与恢复音量通过。维持正式版 697475。后续同型号百炼模型对照待新增用量授权，未切换服务。

`ldplayer-dialogue-697515.json`、`ldplayer-dialogue-repeat-697515.json`、`ldplayer-audit-2-batches-697515.json`。保持温度 0.8、上限 1024 和 Windows A。复现使用本版 build.json 和 697514 三窗命令。首批 27/30 出声，中位/P90/P95/最长 3.628/5.206/5.894/6.256 秒。第三窗第 3–5 轮标记归档未完成，未收到响应头。次批 30/30 出声，3.6285/4.434/5.192/6.859 秒。57 轮均记录推理，模型请求到正文中位 1.925 秒。13 轮角色供帧一度落后，最多 565 毫秒，播完时全部到齐。进场 5.737–7.110 秒。实看 `ldplayer-entry-697515-*` 和 `ldplayer-caption-697515-*`。

`ldplayer-duplex-mixed-receipt-697515-{1,2,3}.json` 用户声音起点按原始混入录音 20 毫秒 RMS 达 165 的第 97 帧判定，降音量第 103 帧，旧回复分别停于第 166/166/165 帧。此前计时从门控确认的第 102 帧起算。实际 AudioTrack 接口成功，不代表物理声压测定。`volume-697515/check.py` 输出 `ldplayer-duplex-restore-receipt-697515.json` 及 `ldplayer-restore-events-697515.txt`，无确认时 1801 毫秒后恢复，识别为回声时立即恢复。三轮模型停顿完整播完，两轮跨话题续说原话匹配。`tts-reuse-697515.json` 主机八对预热 2.5 秒后比较连接复用，音频逐对一致，首包配对中位慢 7 毫秒，800 毫秒音频快 28 毫秒，不更换实现。

临时 `all_dialogue_audit.py` 重算 697512–697515 的同一十句语料各批，`ldplayer-ten-fixture-review-through-697515.json` 共 14 批 420 轮，413 轮有声，7 次响应头超时，12 轮严格失败，只有 2 批过线。全部批次单列。已复查本版构建输入、哈希、v3、隔离包及转发清理。未做真机麦克风、真实外放、主观音色与口型验收，没有更新手机和 U 盘。

## 2026-12-03 · 697515 用户插话时先降低当前回复音量

雷电 13 轮分块重放发现，后续 PCM 迟到可导致角色回调落后，即使音轨仍连续。697515 候选在麦克风通过回声与起声检测后先将当前回复音量降至 30%，确认用户后停播，回声、识别失败或 1.8 秒未确认则恢复。系统音量不变。主机回归通过，正在复核混音与延迟。

`ldplayer-role-schedule-697514.json` 是无云凭据的 13 组原声供帧节奏控制，使用 4 秒合成纯音，记录输入与原生回调时间，每轮全部帧到齐、音轨零欠载。首块 752 毫秒时第二块在 250 毫秒到达，两次均无回调落后。在 700 毫秒到达时分别落后 516 和 447 毫秒。不能从角色回调直接推断屏幕上的嘴形延迟。临时复现目录 `work/download_tmp/android_toolchain/watchdog-probe/role-schedule-697514`。697515 改 `VoiceController.java`、`OriginalConversation.java` 和 `tools/build_offline_probe.py`。回退 `backups/before-overlap-697515`。临时脚本 `build_697515_validation.py`。`work/android_ani_trial/outputs/20261203-092704-383731/Ani-trial-validation.apk` SHA-256 `ba7e3116aa2218d455c3b329d725a1440d68b98d3e67ee4d98c75c5257da7df0`，v3 同证书和 435 个其他成员校验通过。`pcm-duplex-697515` 增加降音量帧号和增益变化后的延迟回声，调用实际 Segment.feed。旧混音探针直接调用底层语音门控，未覆盖提前定稿。

## 2026-12-03 · 697514 双批 60 轮零欠载，首声中位仍超 144 毫秒

当前最佳雷电验证候选 697514。现网 DeepSeek V4.1 Flash、温度 0.8、1024 token 和 Windows A。十种合成录音在六次独立冷启动中测试 60 轮，全部逐字归档、动态字幕、唯一提交、完整播音，原始欠载零次。两批中位 3.618、3.7055 秒，合并中位 3.644、P90 4.326、P95 4.821、最长 6.900 秒。未过中位门槛，正式版仍为 697475。下一项同型号百炼模型对照须用户明确授权新增用量。

回执目录 `work/android_ani_trial/evidence/latency-optimization-697476`。`ldplayer-dialogue-697514.json`、`ldplayer-dialogue-repeat-697514.json`、`ldplayer-audit-2-batches-697514.json`、`ldplayer-track-review-697514.json`。批一 P90/P95/最慢 4.326/4.821/5.178 秒，批二 4.235/5.257/6.900 秒。原网关收到关闭思考参数，60/60 仍有推理事件，模型发出请求到正文中位 1.9475 秒。其余阶段逐轮扣除后中位 1.7445 秒。假定每轮模型等待最多 1.5 秒并固定各轮其余耗时，中位 3.225 秒，仅为反事实计算。启动 5.754–7.418 秒，核对 `ldplayer-entry-697514-{0,1,2,3}.png` 白弧和 `ldplayer-caption-697514-{0,1}.png` 底部字幕。13 轮中途角色回调晚于播放进度，最大 798 毫秒，1 轮收尾等待 305 毫秒，全部帧数到齐。12 次识别续说重传。每轮额外写入 1440 静音帧，游标均在正文帧和总帧数之间。

`ldplayer-duplex-mixed-receipt-697514-{1,2,3}.json` 三次用户插话分别约 1.28、1.28、1.30 秒停旧声，`ldplayer-duplex-callback-receipt-697514.json` 包含关麦自动提交。`ldplayer-slow-gap-697514.json` 开保护三轮零欠载，关保护三轮均在 42288 帧断流。`ldplayer-mid-clause-stall-697514.json` 三轮播完。`ldplayer-question-continued-697514.json` 两轮通过。启动两个 `tools/bench_android_voice_latency.py --serial 127.0.0.1:5557 --record <697514 build.json> --windows 3 --turns 10 --gap 60 --idle-seconds 60 --model-max-tokens 1024 --onset-probe --conversation-probe --output <新文件>` 进程依次复现。重核验证 APK 哈希、v3 和所有 Java 构建输入，隔离包和反向端口已清。未触碰手机、正式配置及 U 盘，真人听感与真实声场未验。[DeepSeek 思考控制](https://api-docs.deepseek.com/guides/thinking_mode)

## 2026-12-03 · 697513 慢包重放与 697514 音轨收尾

697513 受控延迟开关各三次，开启后均跨过供音缺口。日常录音新两批 60 轮逐字匹配，57 轮出声，3 次网关超时，1 次欠载位置不明。697514 在实时音轨末尾补 60 毫秒静音，正文与补帧分开核算。新增离线费用预留测试工具，未调用新服务。继续雷电复验。

`ldplayer-slow-gap-697513.json` 与 `ldplayer-slow-gap-writer-697513.txt` 第一块持续 1762 毫秒、第二块在 2221 毫秒到达。未保护三次都在第 42288 帧断流，开启后三次均越过缺口。一次末尾采样不一致，写线程相隔 2057 微秒在末帧出现计数。`ldplayer-audit-2-batches-697513.json` 两批中位 3.700、3.6125 秒，57 轮中位 3.623、P90 4.107、P95 4.872、最长 5.016 秒。三次插话、原字幕进场实拍通过。原网关目录查询返回 403。`tools/qa_model_budget.py` 是离线预留工具，不读密钥、不发请求。估算华北 2 峰时价格，限 80 次、累计预留不超 0.9 元，输入按 UTF-8 和角色开销估计，输出最多 256 token。临时工具 `check_budget.py` 100 次并发仅放行 80 次，异常配置、超预算和重置拒绝。预估不能替代账单，新增付费仍需授权。[百炼定价](https://help.aliyun.com/zh/model-studio/model-pricing) · [同型号接口](https://help.aliyun.com/zh/model-studio/deepseek-api)

697514 改 `VoiceController.java`、`tools/bench_android_voice_latency.py`、`tools/build_offline_probe.py`。音轨正文写完额外写 1440 个零帧并在正文播完时释放，游标不可超过总写入。角色、供音和正文长度仍须相等。回退 `backups/before-track-tail-697514`。临时 `build_697514_validation.py`，`work/android_ani_trial/outputs/20261203-084740-252389/Ani-trial-validation.apk` SHA-256 `868f927211f3fd968d627d88d230df25150a85f1f257c587ad98dcd130a49831`，同签名、435 其他成员一致。

## 2026-12-03 · 697513 仅在合成首包异常慢时加缓冲

697512 温度 0.35 两批中位 3.507 和 3.6955 秒，60 轮 4 次失败，包括网关响应头超时和三轮播放欠载。温度实验不支持切换默认。697513 仅在实时合成首包距首次送字达到 1.2 秒时，等待 2.4 秒音频或最多 900 毫秒，整段到齐立即放行。常速和禁用缓冲时维持旧策略。本地回归通过。

`ldplayer-low-temperature-697512.json`、`ldplayer-low-temperature-repeat-697512.json` 及 `ldplayer-low-temperature-audit-2-batches-697512.json`。60 轮逐字匹配，59 轮出声。缺音的请求响应头等 6 秒仍未到。三轮断流的正文到首包 1.649/1.702/1.632 秒，合成输入落后 459/468/308 毫秒。`VoiceController.java` 记首次合成文本入队时刻，`SpeechStartBuffer.java` 提供慢首包保护，`SlowSpeechStartTest.java` 覆盖慢包、延迟到齐、短句、已备、禁用、普通网络。`tools/bench_android_voice_latency.py` 记录命中，`tools/build_offline_probe.py` 升版本。回退 `backups/before-adaptive-697513`。临时脚本 `build_697513_validation.py`，候选 `work/android_ani_trial/outputs/20261203-080917-344633/Ani-trial-validation.apk` SHA-256 `84c636da1dc04b7d0cafa85ad77fbc6b57b14adf4fdb164b1f1d947864784461`，v3 同证书、435 其他成员核对、六类保护及上版回归通过。后续复测真实音轨和日常对话。

## 2026-12-03 · 697512 Windows 温度 0.7 两批对照

雷电温度 0.7 的两批均零识别或播放失败，但中位分别 3.503、3.5395 秒，第二批最慢 9.066 秒。合计 60 轮中位 3.537 秒，仍未验收。模型请求至正文最长 7.35 秒。继续对照 0.35，仅限隔离配置。

`ldplayer-windows-temperature-697512.json`、`ldplayer-windows-temperature-repeat-697512.json` 和 `ldplayer-windows-temperature-audit-2-batches-697512.json`。各窗回读 0.7、1024。P90/P95 分别 3.909/3.946、3.868/5.058 秒。回调有一轮在排空后 549 毫秒到齐，途中原生供帧最多落后 1.156 秒，音轨未欠载。60 轮中 59 轮有推理事件。核对先前 120 轮，原生回调至有声帧扣除 PCM 内的起声位置后中位 6.5 毫秒，范围 −17 至 26 毫秒，维持同步方式。`gateway-action-compact-697512.json` 八对比较精简动作说明，配对正文中位慢 163.5 毫秒，未采用。用临时 `audit_profiles.py 697512 windows-temperature 0.7` 复核。

## 2026-12-03 · 697512 默认温度四批结论与音轨采样修正

默认温度 0.8 的第三、四批首声中位分别 3.5555 和 3.491 秒。四批共 120 轮，首声中位 3.498、P90 4.184、P95 5.068、最长 5.793 秒。逐字匹配 120/120。第二批 P90 超限，第三批中位超限且一轮采样冲突仍判失败。两批通过不连续。候选保持种子 57，下一组单独对齐 Windows 温度 0.7 复验。

`ldplayer-dialogue-confirm{3,4}-697512.json` 和 `ldplayer-audit-4-batches-697512.json`。第三批第 3 窗第 2 轮，写线程两次观测相隔 2125 微秒，从 156160/0 到 156288/1，全部 156288 帧已播放，外部计数 1 而游标为零。`VoiceController` 释放前先清空 volatile track。`tests/VoiceLatencyAndroid.java` 新增引用复查，仅在音轨已更换且游标从正值归零时单记 resetTrackCounter，保留原始计数，缺乏末帧证据仍按未定位失败。旧数据不改。`tools/bench_android_voice_latency.py` 增 `--model-temperature`，限制真实路由隔离测试 0 到 1，并在每窗回读设备实际温度和 token 上限。回退 `backups/before-phrase-697512`。APK 未变。`tts-adaptive-seed-697512.json` 与 `tts-confirm-seed-697512.json` 先筛再用十二句复查，种子 23 的开头等待优点未重复，保留 57。

## 2026-12-03 · 697512 日常对白首批通过，第二批 P90 超限

雷电十种录音两批各三窗 30 轮，均逐字匹配、完整出声和排空。首批中位 3.476、P90 3.816、P95 4.031、最长 4.638 秒。第二批相应为 3.4765、5.236、5.532、5.724 秒，P90 超限。继续测两批并保留所有结果，要求连续通过与总体通过。插话、关麦、续说和模型停顿控制通过。

`ldplayer-dialogue-697512.json` 和 `ldplayer-dialogue-repeat-697512.json`。`work/download_tmp/android_toolchain/watchdog-probe/audit_dialogue.py` 复核原始评分及输入 SHA，`ldplayer-audit-2-batches-697512.json` 全 60 轮中位 3.4765、P90 4.638、P95 5.236、最慢 5.724 秒。全部有字幕和推理事件，第二批 5 轮超 5 秒，网关响应头前等 2.44–3.42 秒。角色途中供帧有 6 轮晚于播放时间，最长落后 666 毫秒，音轨无正文或无法定位的欠载。进场 5.821–8.729 秒，核对本版 `ldplayer-entry-697512-*` 和 `ldplayer-caption-697512-*` 屏幕。`ldplayer-duplex-mixed-receipt-697512-{1,2,3}.json` 真识别与合成、固定模型回复，用户起声 1.26、1.28、1.30 秒停旧音。`ldplayer-duplex-callback-receipt-697512.json` 模拟回调六项含关麦后发送。`ldplayer-question-continued-697512.json` 220、340 毫秒续说完整，6.134、3.571 秒出声。`ldplayer-mid-clause-stall-697512.json` 三次均播完，正文和未定位欠载为零。真机声场未验。

## 2026-12-03 · 697511 十句轮换有长尾，697512 提前发送稳定的中文开头

697511 十句轮换三窗 30 轮逐字归档、完整出声，首声中位 3.5035、P90 4.858、P95 6.101、最长 7.337 秒，中位与 P95 未通过。三轮混音插话通过。697512 对 Windows A 在同一流式任务内提前发送开头汉字，使用种子 57。162 种分包及续句缓冲检查、上版回归通过。正在测三窗日常对白。

`ldplayer-dialogue-697511.json` 进场 7.467、5.984、5.968 秒，实看 `ldplayer-entry-697511-*` 和 `ldplayer-caption-697511-*`。最慢两轮模型请求到正文 5.719 和 4.236 秒。`ldplayer-duplex-mixed-receipt-697511-{1,2,3}.json` 真识别、固定回复、回声与用户录音混音，停旧声分别 1.30、1.30、1.94 秒。`tts-delta-697511.json` 八对主机同句按每字 9 毫秒回放，提前传两字首包六快两慢，中位快 56.5 毫秒，五对波形相同。`tts-short-lead-697511.json` 和 `tts-holdout-57-697511.json` 的种子 57 三句初筛余下静音中位 62 毫秒，另八句 162 毫秒。实际增量策略只在首个意群前预传最多 12 个汉字或中文标点，保留完整文本以去重、分句和控制播放缓冲。复杂格式及其他音色维持原路径。改动 `BailianRealtime.java`、`SpokenPhrases.java`、`VoiceController.java`、`OpeningStreamTest.java` 和 `tools/build_offline_probe.py`。回退 `backups/before-phrase-697512`，临时增量脚本 `build_697512_validation.py`。`work/android_ani_trial/outputs/20261203-062911-642290/Ani-trial-validation.apk` SHA-256 `1e5bfe8273460bb2e2d950d2c9b7bdbca53c14501fd610a7f5a17beecb3bb3d9`，v3 同签名、435 其他成员一致。

## 2026-12-03 · 697510 未稳定提速，697511 保留原合成并扩大口语测试

697510 固定两句三窗 30 轮零失败，中位 3.539 秒，超标。日常对话十轮中位 3.3445 秒，一轮转写差字。697511 恢复原 Windows A 合成参数，仅在明确的方式请求里修正语音识别的同音助词，手打和带引号的内容保留。接下来每窗覆盖十种内容并交错两段长短问句。逐字、排空、首声及零失败标准保持。

`ldplayer-formal-697510.json` P90/P95/最长 4.086/4.298/4.788 秒，三次进场 7.282/5.864/5.810 秒。`ldplayer-conversation-697510.json` 10/10 出声，最长 3.854 秒，样本 4 的归档等长但文字不一致。`asr-200ms-697506.json` 同一固定句观察到“的/得”区别。697511 在 `LiveMicrophone.java` 为能、请等请求中含读说、程度副词和方式补语的结构修正语音助词，跳过引号和书名号。规则可能漏改或误改，未将其作为识别模型能力。`QuestionEndpointTest.java` 增 10 个正反例，`VoiceLatencyAndroid.java` 记录首处字差索引。`BailianRealtime.java` 恢复 697509，`tools/build_offline_probe.py` 升版本。回退 `backups/before-dialogue-697511`，临时增量构建脚本 `build_697511_validation.py`。`work/android_ani_trial/outputs/20261203-061323-242540/Ani-trial-validation.apk` SHA-256 `dd475822b991e1cbeff315a61db64751393e24ec7574b341ff371ae3bc108267`。同签名、435 成员、10 个新增用例和上版回归均通过。端到端命令在 697509 三窗参数上增加 `--conversation-probe`，每窗原两问分别放在十句之首、中间和最后。

## 2026-12-03 · 697509 复验角色帧数不齐，697510 测语音种子与晚到回调

697509 第二批三窗 30 轮逐字归档并完整播音，首声中位 3.3345、P90 4.129、P95 4.258、最慢 4.263 秒。第一窗第 8 轮角色回调少 1488 帧，该批严格失败。697510 在原有轮间一秒内继续统计回调，保留收尾前缺口。Windows A 的流式合成采用种子 456。新导入的 DeepSeek V4.1 Flash 缺少上限时设为 1024 token，已存值不变。尚未发布。

`ldplayer-formal-repeat-697509.json` 第一窗第 8 轮供帧、写入、播放均为 318288 帧，收尾时角色回调 316800 帧，最大供帧落后 565 毫秒。历史结果不重判。`tts-extra-seed-697509.json` 四句筛选，`tts-holdout-seed-697509.json` 八句复核，原参数/13/456 各八次。按 697509 裁零计算，剩余至 10 毫秒 RMS 500 首声窗口的中位分别约 197、147、162 毫秒，四句筛选中 456 波动较小。`tts-tone-697509-{0,13,456}.wav` 是同句试听，真人语气偏好未验。改动 `BailianRealtime.java`、`ClientConfig.java`、`VoiceLatencyAndroid.java`、`ImportedChatLimitTest.java`、`tools/build_offline_probe.py`。回退 `backups/before-seed-697510` 和 `backups/before-burst-697509/VoiceLatencyAndroid.java`。`work/download_tmp/android_toolchain/watchdog-probe/build_697510_validation.py` 生成 `work/android_ani_trial/outputs/20261203-055022-131577/Ani-trial-validation.apk`，SHA-256 `f406bbbda04d265cd68921b5be22b2391c64153238ddd871b10f3370c54448e8`。同签名、435 其他成员、20 个端点、311 个 PCM、3 个配置上限、回声、11 个 SSE、7 个 ASR、分句与 6 个传输检查通过。较高的 token 上限可能增加用量。

## 2026-12-03 · 697509 首次三窗通过，继续复验

雷电同一 697509，以现有 DeepSeek 和 Windows A，1024 token 上限。固定问句三次冷启动、30 轮全部逐字归档并完整播完。说完至首声中位 3.4515、P90 3.799、P95 3.932、最长 4.605 秒，首次单批全项通过。两段跨话题续说完整提交并出声。第二批与多话题另验，暂未发布。

本批 `ldplayer-formal-697509.json`，启动 6.742、5.843、6.016 秒。`ldplayer-question-continued-697509.json` 首声分别 4.976、3.476 秒。`ldplayer-entry-697509-{0,1,2,3}.png`、`ldplayer-caption-697509-{0,1}.png` 抽帧核对黑底头像及转动白弧、底部逐步更新的文字。合成首包至音轨启动的短句中位由 484 降至 259 毫秒，保留了部分数字静音，最终效果按有声帧计算。正式复验命令 `tools/bench_android_voice_latency.py --serial 127.0.0.1:5557 --record <697509 build.json> --windows 3 --turns 10 --gap 60 --idle-seconds 60 --model-max-tokens 1024 --onset-probe --output <新 JSON>`。

## 2026-12-03 · 697508 首声中位 3.547 秒，697509 按角色首次供帧量保留静音

697508 三窗 30 轮全部逐字匹配、完整播放，短长句识别中位 374 和 367 毫秒。首声中位 3.547、P90 4.090、P95 4.157、最长 4.658 秒，中位未达标。雷电 17 次原生分块实测，约 750 毫秒的首批输入能触发首次回调。697509 只在 Windows A 的实时角色播放中调整数字静音裁剪。311 项逐字节、20 项断句和回声检查通过。测试上限增至 1024 token，用户配置未改。

`ldplayer-formal-697508.json` 三次进入 7.003、6.122、5.976 秒。`work/download_tmp/android_toolchain/watchdog-probe/burst-697508/bench.py --native-warm-probe` 固定音频前后两块间隔 260 毫秒。`ldplayer-burst-697508.json` 中 740 毫秒的两次均等第二块，750 毫秒两次有一次在下一块前回调，760、820 毫秒均两次提前回调。`tts-spoken-seed-697508.json` 八句日常对白共 24 次，种子 42、123 未见稳定缩短声音前的等待，维持默认。697509 改 `PcmLeadingSilence.java`、`VoiceController.java`、`PcmLeadingSilenceTest.java`、`tools/build_offline_probe.py`。可裁的精确零值介于 88 和 288 毫秒时只裁 88 毫秒，争取第一次 840 毫秒供帧留下 752 毫秒。额外保留最多 200 毫秒，其他音色及无角色时不启用。这是对服务分块与本机角色负载的估计。回退 `backups/before-burst-697509`。临时脚本 `build_697509_validation.py`。`work/android_ani_trial/outputs/20261203-052158-819380/Ani-trial-validation.apk` SHA-256 `1f7739c4a22fadd0e0e1c2472cc69b4ecd9c23e395547726150a09aeadca3673`。已核同证书 v3 签名、435 个其他成员和构建输入。

## 2026-12-03 · 697507 三窗未通过，697508 延长问句保护

697507 以 512 token 测三窗 30 轮，逐字匹配和播完均为 30/30，首声中位 3.6395、P90 3.997、P95 4.150、最长 5.029 秒，中位未通过。697508 在连续语段后更早请求定稿，同时让任何问句至少停顿 360 毫秒。20 项边界检查与回声门控通过。超出输出上限仍有无声风险。

`ldplayer-formal-697507.json` 进场 7.935、6.175、5.712 秒。短问句说完至识别完成中位 432 毫秒，长问句 574 毫秒。512 token 的续说对照 `ldplayer-question-continued-512-697507.json` 2/2 成功。697508 同配置同录音 `ldplayer-question-continued-697508.json` 两段逐字完整、唯一提交，第一轮网关长思考后仍超限，第二轮 5.188 秒。697508 改动 `LiveMicrophone.java`、`QuestionEndpointTest.java`、`tools/build_offline_probe.py`。当连续语段满 1.6 秒且字幕为疑问或带句末标点，可在停顿 120 毫秒时请求定稿。提交仍须最终问句与至少 360 毫秒停顿，陈述句 500 毫秒。回退 `backups/before-clause-end-697508`，脚本 `work/download_tmp/android_toolchain/watchdog-probe/build_697508_validation.py`，产物 `work/android_ani_trial/outputs/20261203-045619-552320/Ani-trial-validation.apk` SHA-256 `897e5d38607aa74d014d6db615e28908c1a453f75bb29ded4f20f7ae17483750`，同证书 v3、435 成员一致。本节两版均为隔离测试。

## 2026-12-03 · 697507 问句提前定稿与续说保护

新增雷电验证候选 697507。只将识别服务定稿的问句提前发送，保留收音和续说重识别。固定双句增加逐字校验。4 轮试跑中位 3.4385 秒，最长 3.954 秒，类型判断 15 项及回声门控回归通过。220、340 毫秒停顿后续说全部识别，第一轮模型两次达到 256 token 上限且无声。以 512 上限复测，尚未验收。

`LiveMicrophone.java` 在预览末句带疑问线索且静音满 9 帧后提前请求识别定稿。末分句至少四字、问号收尾、没有明显未完连接词及满 14 帧静音才提前提交。其他仍等 25 帧。定稿期间有续说就重传该次完整录音，可能增加识别用量。问号不能保证用户已说完，提前提交后续说按新一轮处理。`QuestionEndpointTest.java`、`VoiceLatencyAndroid.java`、`tools/bench_android_voice_latency.py` 增加判定回归、双句归档文字校验和尾部等待记录。旧版没有对固定双句逐字校验。`tools/build_offline_probe.py` 更新版本。回退 `backups/before-question-end-697507`。`work/download_tmp/android_toolchain/watchdog-probe/build_697507_validation.py` 从 697506 增量构建。`work/android_ani_trial/outputs/20261203-044029-281007/Ani-trial-validation.apk` SHA-256 `f709b461c434382d44d26a941a8f5308d51d3a40a35cc68a408da43fa86e323f`，签名 v3 与上版同证书，435 个其他成员逐项核对。`ldplayer-question-smoke-697507.json` 短句实际尾部 453、418 毫秒，长句 504、505 毫秒。`ldplayer-question-continued-697507.json` 由同一临时工具目录 `continuation-697507/bench.py` 拼接音频。主机实验 `asr-200ms-697506.json` 十段中五段出现内部切分，保持服务端 500 毫秒。`asr-flush-697506.json` 额外补零未稳定提速。`tts-seed-697506.json` 对四句各试六个种子选项，42 相比默认两句提前两句延后。`gateway-spoken-tone-697506.json` 限定判断语气配对中位慢 175 毫秒。均未采用。[识别服务断句参数](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-asr-realtime)

## 2026-12-03 · 697506 口型与首声对照

雷电三轮真实云端固定录音完整排空，逐帧核对头像动作后保留同步起播。现网八对简短指令试验中，模型正文配对中位仅快 2 毫秒。Windows A 八对指定中文试验波形一致，拿到 1.2 秒音频配对中位慢 7 毫秒。未更换服务或更新正式包。继续比较合成开头停顿。

证据在 `work/android_ani_trial/evidence/latency-optimization-697476`。`ldplayer-mouth-697506.json` 和 `ldplayer-mouth-697506-{1,2,3}.png` 用 `work/download_tmp/android_toolchain/watchdog-probe/mouth-697506/bench.py` 及同目录 Java 运行 697506 单窗三轮 `--onset-probe`。首声中位 4.072 秒、最长 4.733 秒。角色首包至回调分别 505、226、461 毫秒。每轮 PixelCopy 采 150 帧，定性观察首声附近已有嘴部动作，第二轮脸部移位。无法据此计算精确口型误差。主机 `gateway_spoken_direct.py` 比较原设定和增加跳过分析的指令，`gateway-spoken-direct-697506.json` 共 16 轮均有推理。`tts_hints.py` 使用固定种子 123，两个顺序相反的窗口各四对，`tts-zh-hints-697506.json` 第一包配对中位快 29.5 毫秒。纯中文短句逐对 PCM 哈希一致。测试只用原有模型与语音服务、虚构内容。[语音参数说明](https://help.aliyun.com/zh/model-studio/cosyvoice-client-events)

## 2026-12-03 · 697506 默认双批六窗 60 轮，剩余中位延迟超标

雷电隔离版同配置 2 批各 3 窗 30 轮，60 轮均有字幕、唯一完整归档及音轨完整排空，零正文或未定位欠载。两批中位分别 3.753 和 3.7265 秒，合并中位 3.744、P90 4.078、P95 4.308、最长 5.613 秒。49 轮超过 3.5 秒。冷启动 5.765–7.204 秒，实看本版白弧旋转及动态字幕。中位超过门槛 244 毫秒，尚未验收。正式自用版仍为 697475。下一项对照同型号可关闭思考的服务，涉及百炼新增模型费用，须获得用户授权。

`ldplayer-formal-697506.json`、`ldplayer-formal-repeat-697506.json`、`ldplayer-default-double-score-697506.json` 和两批 entry-pressure 回执均在 `work/android_ani_trial/evidence/latency-optimization-697476`。第二批 P90/P95/最长 3.984/4.206/4.744 秒。两批均按固定录音，当前 DeepSeek 网关设置关闭思考，实际 60/60 出现推理事件。模型发送至正文中位 1.906 秒，其他环节按轮扣除后的中位 1.8355 秒。把每轮模型耗时上限模拟为 1.500 秒得中位 3.325 秒，仅为计算。额外自然对话转写仍见“的/得”差异。磁盘拥塞时的启动速度和真人听感仍需复验。复算后已核对签名包 SHA、全部参与构建的 Java 源码、两个隔离包和端口转发清理。截图 `ldplayer-entry-697506-{0,1,2,3}.png` 和 `ldplayer-caption-697506-{0,1}.png`。本轮只用雷电，正式包与 U 盘未更新。[百炼 DeepSeek 接口](https://help.aliyun.com/zh/model-studio/deepseek-api) · [公开价格](https://help.aliyun.com/zh/model-studio/model-pricing)

## 2026-12-03 · 中位数和最近秩 P50 双重检查

此前各表 P50 使用最近秩，偶数样本落在中间较低的一项。`bench_android_voice_latency.py` 新增 `medianMs`，对偶数取中间两项平均，并要求两种算法都达标。697506 首批 30 轮的中位数为 3.753 秒，最近秩 P50 为 3.752 秒。此前通过与失败结论一致。

保留全部历史回执。实时短对白试验的朗读时长中位从 10.121 降至 6.869 秒，首声中位从 3.844 降至 3.652 秒。精简人物设定试验首声中位由 3.595 升至 4.296 秒。首批真实数据复算、两组 3500 毫秒边界、同步超时和供帧不一致拦截及 8 项末帧判别回归通过。正在运行的第二批默认配置采用启动时的计分脚本，结束后另存双重计分。

## 2026-12-03 · 697506 重复混音插话和精简提示词对照

三轮混音插话均准确提交，起声后 1.28、1.36、1.38 秒停下旧音轨。三轮模型停顿控制全数播完。两窗交错比较原始自用角色设定和缩短设定，首声中位 3.541 和 4.210 秒。同输入逐对比较精简设定中位慢 700 毫秒，维持原设定和实时短对白要求。默认配置再次跑三窗 30 轮。

`ldplayer-duplex-mixed-receipt-697506-{1,2,3}.json`、`ldplayer-continuation-branches-697506.json` 和 `ldplayer-compact-live-697506.json`。控制测试首声 4.739/3.686/2.245 秒，零正文、未定位欠载。提示词对照使用 `work/download_tmp/android_toolchain/watchdog-probe/compact-live-697506`，交替顺序，20 轮完整出声。各组一次相同问句的转写字差，均计入失败。每窗对话历史不同，不能单独归因于提示长度。全部隔离 UID 已清理。

## 2026-12-03 · 697506 默认三窗 30 轮零失败，中位超出 252 毫秒

3 次独立冷启，每窗 10 轮且最后一轮前空闲 60 秒。30 轮全部有字幕、自动提交、完整归档并播完，零正文或未定位欠载。首声 P50/P90/P95/最长为 3.752/4.267/4.476/5.613 秒，21 轮超过 3.5 秒。冷启 7.204/5.854/5.765 秒。中位数门槛仍未达到，继续做插话复测和简化默认提示词的隔离对照。发布仍为 697475。

`ldplayer-formal-697506.json`、`ldplayer-entry-pressure-697506.json`。原配置默认 256 token，固定两段录音轮换，每窗起始无历史。所有轮次均出现推理事件。模型发送至正文 P50/P90 1.835/2.300 秒，按轮扣除后其他阶段 P50/P90 1.837/2.008 秒，合成首 PCM 至起播中位 437 毫秒。9 轮末帧采样由写线程补齐。角色原生最大供帧缺口 333 毫秒，合成输入无缺口，帧数完整。三次启动模拟器整体 I/O 完全停顿为 0.31/0.06/0.06 秒。隔离 UID 已清理。

## 2026-12-03 · 697506 说话途中连接断开时补传

录音改为有长度上限的逐帧列表，每次上传有独立读取位置。实时识别途中断线或对端提前结束，补传句首并继续收音。说完后停流采用手动提交。雷电三项注入均完整恢复并只发一条消息，首声分别为 3.393、3.790、6.234 秒。主机 7 项识别、11 项 SSE、分句和 6 项传输检查通过。资源预读六次冷启未稳定提速。默认配置的完整验收继续。

改动 `LiveMicrophone.java`、`BailianRealtime.java`、`VoiceLatencyAndroid.java`、`tools/bench_android_voice_latency.py`、`tools/build_offline_probe.py`。实时录音最多 800 个 20 毫秒帧，手动最长 1500 帧且被取走时释放。取消时清空记录并唤醒等待者。每段最多补传一次音频，服务可能消耗额外识别额度。回执 `ldplayer-asr-{close,end,stall}-receipt-697506.json`。前两项先传 48 帧、补传 179 帧，后一项两次 179 帧，重传整段 SHA-256 与原录音一致。`ldplayer-prefetch-697505.json` 按无、有、有、无、有、无顺序启动，预读 324995578 字节时 6.861/7.037/6.531 秒，常规 12.022/5.867/5.384 秒，未采用。回退 `backups/before-live-asr-resume-697506`。构建 `work/download_tmp/android_toolchain/watchdog-probe/build_697506_validation.py`，允许移除本次废弃的 Segment 编译器回调。产物 `work/android_ani_trial/outputs/20261203-033642-964846/Ani-trial-validation.apk`，SHA-256 `5d73cb69d49448e17dba6f8a0e6cdf15cb98f04eb8d4e3f5a3172921cc05b503`。原证书 v3、对齐、435 个未改成员校验、变更成员凭据扫描与雷电安装通过。

## 2026-12-03 · 697505 默认三窗和启动时系统压力

30 轮中 29 轮字幕、出声且完整排空。P50/P90/P95/最长 3.946/4.669/5.679/6.176 秒。一次识别在录音期间失败，另一次界外采样与写线程末尾采样冲突仍记正文欠载。中位及零失败未达标。三次进场 22.379/69.162/13.193 秒，模拟器整体 I/O 完全停顿累计 8.31/36.98/6.13 秒。继续对照顺序预读及识别中途重连。

见 `ldplayer-formal-697505.json` 和 `ldplayer-entry-pressure-697505.json`，隔离 UID 已清理。第一窗第十轮已握手，上传期间识别失败，无最终提交。第二窗第七轮外部采样在 353792 帧记录一次欠载。写线程在同一帧记录零，2.087 毫秒后到末帧 354056 记录一次。旧样本维持失败结论。下一版验收先读计数再紧邻读取游标，避免用反射或日志前的旧游标。最慢启动出现 3001 次主缺页，交换页数零。压力数据来自整个模拟器，仅支持 I/O 等待参与慢启动的判断。[Linux PSI 定义](https://docs.kernel.org/accounting/psi.html)

## 2026-12-03 · 697505 实时闲聊按短对白生成

两个窗口交替对照十段合成输入各两次，原提示与短对白提示的朗读时长中位分别为 10.106、6.462 秒。十段均缩短，八段首声提早。首声中位分别 3.799、3.648 秒，两组各有一次同音转写字差。697505 仅在语音自动提交时加入闲聊一两句、具体请求充分展开的指引，继续用原模型和 A 音色跑默认配置三窗。

`ldplayer-brief-live-697504.json`，对照脚本 `work/download_tmp/android_toolchain/watchdog-probe/brief-live-697503` 配合 697504 构建记录。两组模型写出至正文中位 1.904、1.937 秒。各 10 轮全部出声、完整排空，未测主观听感。第二窗角色就绪 59.244 秒，加载页显示到 scene_ready。697505 使用自制默认口语指引，无新增模型调用。修改 `OriginalConversation.java` 和 `tools/build_offline_probe.py`，回退 `backups/before-live-phrasing-697505`，脚本 `work/download_tmp/android_toolchain/watchdog-probe/build_697505_validation.py`。产物 `work/android_ani_trial/outputs/20261203-031127-282411/Ani-trial-validation.apk` SHA-256 `42155ad08f12a7711b4044367a587c9a5d7552f3b6706710b951d7f559039054`。同证书 v3、对齐、435 个原成员一致、变更成员凭据扫描通过。新一批额外在冷启前后读取模拟器 I/O、内存、CPU 压力和换页计数。

## 2026-12-03 · 697504 进场选择、握手恢复和真实云端识别插话

隔离雷电触发加载页超时回调，两窗分别等待角色就绪与点击提前进入成功。握手中断时首连接零录音帧，重连完整发送 179 帧，仅提交一次。混合播放回声和合成用户语音，三轮全部在用户说完前停下旧回复，完整识别并关麦提交。独立识别到起声后 1.32、1.30、1.26 秒停止旧音轨。继续测闲聊回复长度和首声。

`ldplayer-entry-choice-697504.json` 主动调用倒计时回调以覆盖两条路径，角色就绪用时 21.618 和 6.348 秒，实拍 `ldplayer-entry-697504-{0,1}.png` 核对按钮与白弧。`ldplayer-asr-open-receipt-697504.json` 控制首次握手中断，真实模型及 A 音色首声 3.879 秒。`ldplayer-duplex-mixed-receipt-697504-{1,2,3}.json` 使用固定模型台词、真实百炼识别和 Windows A 合成播放。测试驱动每 20 毫秒向应用录音分段器喂一帧，先输入 1.8 秒回声，再混入 Huihui 说的“等一下，我想换个话题”。回声幅度 20% 延迟 100 毫秒，反射 4.17% 延迟 115 毫秒。三轮第 102 帧检测到发言，第 168、167、165 帧旧音轨已停，第 244 帧模拟关麦提交，每轮只有预期两组。覆盖固定混音与实际服务，真人麦克风及房间声学仍待验证。相关脚本在 `work/download_tmp/android_toolchain/watchdog-probe/early-entry-697504`、`asr_open504.py` 和 `pcm-duplex-697504`。

## 2026-12-03 · 697504 加载页面和实时语音候选

加载满 15 秒显示“先进入聊天”，用户可以提前进入，正常由场景就绪自动关闭。场景就绪的实时语音默认将送给角色前的储备限制在 240 毫秒。连续插话识别从三个字开始记录候选，等下一次有新增且与角色声音有区别才打断。首次识别握手失败时可重新建连一次。已构建隔离包，继续测试。

697503 三次混入真实播放音频与人工反射的测试，前两次分别在用户起声后 2.34 和 1.60 秒停止旧音频，完整识别并各提交两组。第三次首次识别握手前失败，未进入插话，记录保留。`ldplayer-duplex-mixed-receipt-697503-{1,2,3}.json`。697504 修改 `OriginalConversation.java`、`OriginalUiActivity.java`、`BailianRealtime.java`、`LiveMicrophone.java`、`VoiceController.java` 及构建和测量脚本。实时识别建连上限 3.2 秒，初始化总预算 4 秒。无预热连接且未消费录音帧时允许一次建连补试。主机 7 项识别、11 项 SSE、分句及 6 项传输测试通过。回退 `backups/before-entry-choice-697504`。`work/download_tmp/android_toolchain/watchdog-probe/build_697504_validation.py` 显式核对新增的两项页面点击回调编译产物。前两次审计中断的目录没有构建回执。有效隔离包 `work/android_ani_trial/outputs/20261203-025451-375450/Ani-trial-validation.apk` SHA-256 `63a3f6f74d06de632f643fd151eafbded65acf85e66f833a82245b6ee6a4cc8c`，原证书 v3、对齐、435 个未改成员、变更成员凭据扫描通过。

## 2026-12-03 · 697503 低储备三窗完整性通过，延迟超标

雷电隔离 240 毫秒储备 3×10 全部有字幕、自动提交和完整排空，角色与音轨帧数对应，零正文及未定位欠载。首声 P50/P90/P95/最长为 3.976/5.280/8.490/10.567 秒。冷启 6.596/63.224/58.739 秒，后两次 15 秒到期时提前揭开加载页。两次长启动及全部慢轮计入原结果。继续修正加载页退出条件，并用混合 PCM 检查插话。

`ldplayer-reserve240-formal-697503.json`。最慢轮收句后 3.042 秒才完成识别，模型请求到正文 3.444 秒，首 PCM 到起播 1.663 秒。次慢轮识别只需 58 毫秒，模型请求到正文 5.892 秒。整个测试模型请求到正文中位 1.986 秒，首 PCM 到起播中位 492 毫秒。两次慢启动都延迟在角色引擎与角色加载，G 盘同时出现排队。现有采样尚不能确定根因。隔离 UID 已卸载。

## 2026-12-03 · 697503 小储备与同网关传输对照

隔离 UID 设置 240 毫秒储备，两窗 8 轮全通过完整性与连续播放检查，首声 P50 3.739 秒、最长 6.458 秒。首 PCM 至起播中位 394 毫秒。其他时段的 700 毫秒储备为 585 毫秒。独立网络探针 4 轮完整，首声中位 3.807 秒，最后一次 HEAD 协商为 h2。继续按原网络栈、240 毫秒储备跑三窗 30 轮。

`ldplayer-short-reserve-697503.json`、`ldplayer-http3-697503.json`。对照使用隔离进程 `work/download_tmp/android_toolchain/watchdog-probe/http3-697503`。当前网关响应 HEAD 时公布 h3，隔离测试启用 HttpEngine 的 QUIC 提示和 HTTP/2，完成四轮后单独 HEAD 确认 h2。没有聊天 POST 协商结果。未采用该适配器。全部测试 UID 已清理。本轮只在隔离设置调整储备，正式客户端未发布。[Android HttpEngine.Builder](https://developer.android.com/reference/android/net/http/HttpEngine.Builder)

## 2026-12-03 · 697503 音轨末帧采样

最后一次写入后按剩余时长检查播放位置，及时释放音频焦点。记录末段连续采样的游标、欠载数量和间隔。雷电三轮停顿控制均完整排空，最末采样各在末帧观察到一次计数，正文及未定位欠载均为零。同话题插话与关麦发送的六项回调复测通过。继续测 240 毫秒储备及 HTTP/3 提示。

`VoiceController.java`、`tools/bench_android_voice_latency.py` 和 `tools/build_offline_probe.py`。外部采样缺失时，仅在全部写入后，两次写线程观察间隔不超过 4 毫秒，前次游标距末帧至多 40 毫秒、欠载数为零，后次已到末帧、全轮恰一次欠载的条件下记录末帧事件。保留原始计数、两次采样和来源。这是有限时间分辨率的观察。8 项判别检查通过，历史样本缺证仍记失败。回执 `ldplayer-continuation-branches-697503.json` 三轮末段间隔 2.081/2.045/2.141 毫秒，后两轮使用写线程观测。`ldplayer-duplex-callback-receipt-697503.json` 验证模拟识别与实际播放。回退 `backups/before-drain-sampling-697503`，构建脚本 `work/download_tmp/android_toolchain/watchdog-probe/build_697503_validation.py`，验证包 `work/android_ani_trial/outputs/20261203-020150-255425/Ani-trial-validation.apk`，SHA-256 `1494d3972ce749f1baa6d9533f2718839612b05e115d0ef813af3de805ff543d`。同证书 v3、对齐、435 个未改成员、变更成员凭据扫描和实际安装通过。[Android 音轨欠载定义](https://developer.android.com/reference/android/media/AudioTrack#getUnderrunCount())

## 2026-12-03 · 697502 三窗实际回调卡顿时音轨连续

30 轮都有字幕，29 轮出声，全部完整排空，零正文及未定位欠载，角色输入、输出和音轨帧数一致。两次原生供帧缺口 150 和 334 毫秒均未传到音轨。第一窗第六轮收到模型响应头前超时，已保留发言。可测首声 P50/P90/P95/最长 4.231/4.732/4.831/4.885 秒。中位和零失败未达标。独立停顿控制出现一次未定位欠载。697503 增加音轨尾部实测，复测低储备和同网关其他传输。

`ldplayer-scene-sync-697502.json` 三窗可交互 6.561、6.163、5.601 秒。模型请求发出到正文 P50 1.964 秒。合成首 PCM 到起播中位 585 毫秒，原生首回调到起播中位 1 毫秒。将前者逐轮扣除，理想中位仍为 3.568 秒，此数为估算。`ldplayer-continuation-branches-697502.json` 第三轮采样最后位置 159744 帧，最终播放 159818 帧，一次未定位欠载仍计失败。两次测试均清理隔离 UID。

## 2026-12-03 · 697502 音轨与角色并行供帧

697501 两窗 8 轮，合成输入无供帧缺口，角色原生回调出现 306 毫秒缺口并伴随一次正文欠载。8 轮整段输入输出帧数相同，逐毫秒取样对齐余弦均高于 0.99999995。697502 实时语音把同一份 A 音色 PCM 交给音轨和角色，使用角色首个音频回调同步开始，后续音轨直接读合成 PCM。两版同话题插话与关麦发送的六项回调检查均通过。继续复测供帧连续性及完整时延。

`ldplayer-waveform-697501.json` 的 P50 4.164 秒、最长 7.298 秒。波形相似度是同位置采样的归一化内积，无法证明完整波形一致或真人听感。回执 `ldplayer-duplex-callback-receipt-697501.json` 和 `ldplayer-duplex-callback-receipt-697502.json`。修改 `VoiceController.java`、`tools/bench_android_voice_latency.py` 和 `tools/build_offline_probe.py`。角色等待 1.2 秒超时后仍播放原音。评分新增同步超时拒绝，并核对完整供入、原生、音轨帧数。回退 `backups/before-scene-sync-697502`，构建 `work/download_tmp/android_toolchain/watchdog-probe/build_697502_validation.py`。隔离包 `work/android_ani_trial/outputs/20261203-015452-945953/Ani-trial-validation.apk` SHA-256 `78ef43fddadc11c681b72680a79b04470ab5dd47ff3feb3656ad5a9ef9faf80b`。签名、对齐、435 个原成员对照、变更成员凭据扫描和实际安装通过。

## 2026-12-03 · 697500 默认配置连续 30 轮结果

默认配置三窗 30 轮全部有字幕、出声、唯一归档和完整排空。首声 P50/P90/P95/最长 4.136/5.654/7.077/7.240 秒，正文欠载一次、位置未确定欠载一次，未达标。模型请求发出至正文中位 2.026 秒，29 轮观察到推理。697501 继续用雷电调查供帧时间及同话题插话。

`ldplayer-formal-697500.json` 使用 697500 构建记录、`--windows 3 --turns 10 --gap 60 --idle-seconds 60 --onset-probe`。三窗分别在 6.736、6.207、5.634 秒可交互。第一窗第一轮播放至 28,800 帧之前的最大原生供帧缺口 156 毫秒。第三窗第九轮未定位欠载保留在失败数内。测试 UID 已卸载。

## 2026-12-03 · 697501 同话题插话与回声计算

主机复现用户否定阿妮的提议时被吞句。文字回声检测改为连续片段的有序近似匹配，保留否定字差异。同话题插话、单字误识别和漏字测试通过。雷电两组 500 帧回声对照输出校验一致，每帧计算中位由 1.005–1.061 降到 0.706–0.708 毫秒。697500 四帧确认进场黑底头像白弧转动，另两帧确认字幕在输入栏上方增长。下一步测试实际音轨上的同话题插话和原生音频到达间隔。

修改 `PlaybackSpeechText.java`、`PlaybackEchoReference.java`、`LiveSpeechGateTest.java`、`VoiceLatencyAndroid.java` 和 `tools/build_offline_probe.py`。保留逐字相同的回声过滤。用户重复原话仍可能被拦截。新增起播探针按每毫秒一个点比较输入和原生输出，全程累计帧数与到达缺口。环形参考将前 320 个采样镜像到末端，预取麦克风样本。`EchoCost.java` 用固定种子在雷电 ART 按旧新新旧运行，各 188 次命中，计时剔除开头 100 帧，详见 `ldplayer-echo-cost-697501.txt`。这是回声计算开销，无法据此推算完整对话加速。回退 `backups/before-barge-in-697501`。脚本 `work/download_tmp/android_toolchain/watchdog-probe/build_697501_validation.py`，产物 `work/android_ani_trial/outputs/20261203-013911-559068/Ani-trial-validation.apk`，SHA-256 `6258ad35dccfa6d1d5cb13c7639d8ed788ccdd7a180f1413a8fa31301c9beb55`。同证书 v3、对齐、435 个其他成员校验及变更成员凭据扫描通过。截图 `ldplayer-entry-697500-{0,1,2,3}.png` 和 `ldplayer-caption-697500-{0,1}.png`。

## 2026-12-03 · 697500 收句后识别停流恢复

实时识别在音频发送完成后停流约 2 秒、连接正常提前关闭，或多段识别仍有未确认字幕时，用已收齐的原始录音重试一次。主机 7 项识别、11 项 SSE、分句及 6 项传输检查通过。雷电模拟停流，两次 179 帧校验相同，手动提交一次，生成一组对话，8.037 秒出声。继续验证实际延迟及同话题插话。

修改 `BailianRealtime.java`、`VoiceRecoveryTest.java`、`tools/bench_android_voice_latency.py` 和 `tools/build_offline_probe.py`。恢复仍依赖识别服务第二次成功，可能消耗一次额外语音识别额度。回退 `backups/before-asr-finish-697500`，脚本 `work/download_tmp/android_toolchain/watchdog-probe/build_697500_validation.py`、`asr_stall500.py`。`work/android_ani_trial/outputs/20261203-012947-272740/Ani-trial-validation.apk` SHA-256 `31b0db36b643a6cf6703b3799a20c99ef7cf90fb34c5311acd93135f407d77c3`。原证书 v3、对齐、435 个其他成员一致和改动成员凭据扫描通过。识别停流回执 `ldplayer-asr-stall-receipt-697500.json`。同一网关的两次合成前缀试验均返回推理，未采用。回执 `gateway-prefix-697500.json`。该试验只验证已配置的兼容地址。[DeepSeek 官方前缀协议](https://api-docs.deepseek.com/guides/chat_prefix_completion/)

## 2026-12-03 · 697499 三窗混合测试与插话复核

三次冷启 6.535/5.862/6.021 秒可交互。30 轮均有动态字幕，29 轮出声并播完，首声 P50/P90/P95/最长 4.827/8.152/8.157/8.979 秒。5 轮严格失败，包含 3 次同一句转写字差、一次响应头超时、一次播放欠载。用户插话、回声和关麦提交的六项回调测试通过。额外停顿测试首次遇到识别无最终结果，重复三轮无欠载。继续修复收句后停流，正式包仍为 697475。

收据在 `work/android_ani_trial/evidence/latency-optimization-697476`，包括 `ldplayer-mixed-512-697499.json`、`ldplayer-arrival-budget-mixed-697499.json`、`ldplayer-continuation-branches-697499.json`、`ldplayer-continuation-branches-repeat-697499.json` 和 `ldplayer-duplex-callback-receipt-697499.json`。模型请求发出到正文中位 2.711 秒。逐轮扣除此段，剩余中位 1.961 秒。模拟插话仅验证回调与实际播放。`ldplayer-caption-697499-{0,1}.png` 可见文字在输入栏上方逐步增长。进场第一张为暗底，第二张有头像和白弧，本组无法确认弧线转动。

## 2026-12-03 · 697499 模型停顿时保留开头音频

697498 三窗 30 轮有字幕、29 轮出声，首声 P50/P90/P95/最长 4.616/7.224/7.705/7.758 秒，3 轮严格失败。原生回调到音轨启动的等待中位由 135 降至 21 毫秒。控制测试复现模型停顿 3.65 秒造成两次正文欠载。697499 由 `SpokenPhrases.java` 和 `VoiceController.java` 在仅有开头意群时提前合成，等下一意群、回复完成或已备 3.2 秒音频再放行。相同控制三轮均完整无欠载。新增 8 句合成中文对话和识别比对，混合两段原有录音，使用测试上限 512 验证。当前仍为隔离包，未通过正式验收。

697498 原始回执 `ldplayer-headroom-formal-697498.json`、`ldplayer-arrival-budget-697498.json`。进场 7.084、6.109、5.725 秒。第一窗首轮输出到上限，6 轮游标 321,536/321,937 时观察到一次欠载，第二窗 5 轮正文读取超时。完整排空 28 轮，29 个起播中 19 个取 9,600 帧门槛。模型到首正文中位 2.411 秒、其余阶段合计中位 2.056 秒，网络时段亦有变化。

控制测试用 `work/download_tmp/android_toolchain/watchdog-probe/android_mid_clause_stall.py <build.json>`。句号和逗号两次主动停止提供后文 3.65 秒，第三次正常短回复。697498 首声 2.000、1.948 秒，两次正文欠载。697499 首声 4.660、4.853 秒，分别在提交后 810、683 毫秒已开始接收 PCM，直到后文到来才放行。第三轮 2.065 秒。3 轮均无正文与未定位欠载。收据 `ldplayer-mid-clause-stall-697498.json`、`ldplayer-mid-clause-stall-697499.json`。开头放行更晚是该方案的代价。

回退 `backups/before-opening-reserve-697499`，`build_offline_probe.py` 升版。构建脚本 `work/download_tmp/android_toolchain/watchdog-probe/build_697499_validation.py`，验证包 `work/android_ani_trial/outputs/20261203-010751-829760/Ani-trial-validation.apk`，SHA-256 `fd19e9278a1b1b3fac21240827dde12caff4ef69ad8c4c2d4f436767fbd5b1e1`。原证书 v3、对齐、435 个原成员核对、变更成员凭据扫描、雷电安装及主机 11 项 SSE、4 项 ASR 与 6 项传输回归通过。

额外对话验收使用 `bench_android_voice_latency.py --onset-probe --conversation-probe --model-max-tokens 512` 并指定回环序列、697499 的构建记录与新输出路径。八个合成问句采用 Microsoft Huihui Desktop 生成，逐个复生成哈希相同。输入清单在回执目录 `conversation-input/manifest.json`，SHA-256 `f69e019e6d858455386f10d5015f6959d61f3f1a9034c8aa2f8c59b03b275bd9`。应用回复使用 Windows A 音色。`VoiceLatencyAndroid.java` 按窗将原录音插在八句之前、中间、之后，额外检查八句识别文本中的字母、数字和汉字完全匹配。较长句中停顿 420–460 毫秒，保留原 500 毫秒收句。

## 2026-12-03 · 697498 有后续音频时提前起播

697497 三窗 30 轮有字幕，29 轮出声且排空。首声 P50/P90/P95/最长 5.571/7.208/7.620/8.140 秒，严格失败三轮。二窗第 3 轮模型截断，三窗第 9 轮一次未定位欠载，第 10 轮在播放 2.4 秒时发生正文欠载，下一次原生回调相对匀速播放落后 1.156 秒。进场为 6.811、6.278、6.067 秒。

697498 是雷电验证候选。实时语音只有在角色引擎已接收至少 28,800 帧且首个回调已有 9,600 帧时，才将 AudioTrack 起播门槛从 12,000 帧降至 9,600 帧。保留完整原生波形和原有音轨容量。改动入口为 `VoiceController.java`、`VoiceLatencyAndroid.java`、`bench_android_voice_latency.py`、`build_offline_probe.py`。回退目录 `work/android_ani_trial/backups/before-native-headroom-697498`。雷电四组有意延迟的音轨测试均完整且零正文欠载。无后续储备时下一块延迟 610 毫秒，游标 640 毫秒启动。有模拟储备 28,800 帧且后块延迟 310 毫秒时 18 毫秒启动。继续三窗 30 轮和 3.65 秒模型停顿复现。

收据 `ldplayer-stop-formal-697497.json`、`ldplayer-arrival-budget-697497.json`。在雷电隔离数据库核对二窗第 3 轮的结束原因为 length，已保存 13 字符的残缺回答。三窗第 10 轮模型首正文到明确结束耗时 3.651 秒，尚需控制实验判别断音来自后续文字、合成还是原生供帧。29 轮模型开始到正文的中位数 3.350 秒。按轮扣除该段，余下阶段中位 2.106 秒。原生回调到启动的等待中位为 135 毫秒。四组主机思考参数探针均收到推理内容，详见 `gateway-thinking-shapes-697497.json`。

脚本 `work/download_tmp/android_toolchain/watchdog-probe/build_697498_validation.py` 从 697497 生成 `work/android_ani_trial/outputs/20261203-003532-989775/Ani-trial-validation.apk`，SHA-256 `23a1753bd5c219e62ae273eb39673ee5e406ce4fc391b4040a2bcde8a3f39471`。同签名 v3、16 KiB 对齐、435 个原成员比对及变更成员凭据扫描通过。已送入引擎的帧数不保证回调按时抵达。测试工具记录首块时送入引擎的总帧数、目标及实际启动阈值，并把未完成的归档原因转换成固定分类。 音轨试验见 `ldplayer-headroom-gap-697498.json`。

## 2026-12-03 · 697497 流式语音按明确的结束原因完成

697496 同一签名包 256 和 512 两种上限各 3 窗 12 轮，均有字幕且音轨完整排空。256 两次首轮只返回推理直到上限而补发，整体首声 P50 5.294 秒、最慢 14.465 秒。512 未补发，P50 6.750 秒、最慢 9.084 秒，一次正文欠载。新预热通过 2.65 秒慢 HEAD 的 TCP 复用检查。697497 修复明确收到结束原因后继续等待 SSE 收尾导致丢失已完成回复的问题。主机新增回归在旧版失败、新版通过。雷电让末尾连接挂起 8 秒，在同一事件给出正文和 stop，97 毫秒后完成处理，首声 1.834 秒，28,334 帧完整排空。响应头停流和正文停流的未完成归档通过。证据 `ldplayer-model-transport-recovery-receipt-697497.json`。进行真实服务三窗 30 轮复验。

三窗进场 7.153、5.979、5.795 秒。256 首轮写请求 4、5、1535 毫秒，三次首声 11.125、13.738、14.465 秒。512 首轮为 6.708、6.750、5.489 秒。两组播放时长中位分别 11.677、11.577 秒，最长 24.587、16.755 秒。两批先后运行，不能据此确定因果。保持默认 256。回执 `ldplayer-mic-warm-697496.json`、`ldplayer-mic-warm-512-697496.json`、`ldplayer-idle-model-transport-receipt-697496-delay2650.json`。在 256 的 12 轮按轮扣除模型开始到首正文的实际耗时后，剩余阶段合计中位仍为 2.135 秒。

仅在测试进程启用 Android HttpEngine 的 HTTP/2 并关闭 QUIC，实际适配器为 Cronet，未观测 Android 连接协商结果。三轮均完整，首声 7.123、8.270、5.269 秒。主机两个纯模拟台词格式请求用 required 或指定函数名，当前网关 HTTP 200、都有推理且均未返回预期函数参数。无外部工具执行。保持原网络栈和回复格式。见 `ldplayer-httpengine-697496.json`、`gateway-structured-697496.json`。[DeepSeek 函数选择与思考参数](https://api-docs.deepseek.com/api/create-chat-completion/)

697497 改动为 `ApiClient.java` 中语音流首个明确结束原因即结束读取，保留原有完成、截断、过滤及空回复处理。测试入口为 `VoiceRecoveryTest.stalledResponse` 和 `VoiceLatencyAndroid.PcmOnset`。主机 11 项 SSE、4 项 ASR、分句和 6 项传输回归通过。雷电波形测量增加整段音频的最大供帧延迟，计算每次回调距离首回调的毫秒数减去前面已交付帧数对应时长，取其最大值。它只衡量供帧时间，实际音轨欠载和首声仍按原判据。回退 `backups/before-voice-stop-697497`。使用 `work/download_tmp/android_toolchain/watchdog-probe/build_697497_validation.py`，产物 `work/android_ani_trial/outputs/20261203-001950-637497/Ani-trial-validation.apk`，SHA-256 `b4c1afcffb2a020c1d4235cffc30a732f60a889064e24b54b1e541300476ce4c`。v3 同证书、对齐、435 个原成员及改动成员凭据扫描通过。

## 2026-12-03 · 697496 开麦提前预热

697495 在雷电被动等待响应头、收到部分正文后停流，分别于提交后 6.094、6.130 秒归档未完成，两轮后续正常回复均完整排空，四轮共四次用户 POST。真实服务 2 窗 8/8 轮有字幕、完整归档和播完，首声 P50 6.439 秒、最慢 8.753 秒，未达标。697496 在用户开麦时提前发出预热，首个 HEAD 读超时改为 3.5 秒，近期欢迎语成功也可复用连接。主机回归通过。当前为隔离验证，正式版仍为 697475。

Windows 重启后先前测试未留下完整收据。雷电的本地调试选项已开，但 `ld.exe -s 1 getprop init.svc.adbd` 显示 stopped。仅在 leidian1 将 5557 转发绑定 127.0.0.1 和动态客户机地址，用雷电内部命令恢复该实例的 `adb_enabled` 后确认 running、启动完成及无残留测试 UID。重跑收据 `ldplayer-model-transport-recovery-receipt-697495.json`。注入停流后回环服务报 WinError 10053，测试完成且清理成功。真实服务收据 `ldplayer-live-recovery-697495.json`，进场 7.737、6.070 秒，首轮写出 3.223、2.841 秒，均有 HEAD 失败。

主机两个独立窗口对同一 DeepSeek 配对交替测试。简短思考提示 7/8 完成，基线 8/8，配对首正文中位提早 373 毫秒。HTTPS 实际协商 HTTP/2，7/8 完成，HTTP/1.1 为 8/8。七对中位提早 931 毫秒，含两对变慢，另一次 HTTP/2 超时。分别见 `gateway-brief-reasoning-697495.json` 与 `gateway-transport-pair-697495.json`。原生回调合成样本八次等长，七次波形与输入的最大样本差 5190，一次差 1。保留原生播放，见 `ldplayer-native-pcm-difference-697495.json`。

改动入口为 `OriginalConversation.beginContinuous`、`ApiClient.prepareVoiceTransport`、`VoiceLatencyAndroid.java` 和 `build_offline_probe.py`。测试夹具与应用同样在开麦时启动预热，输入前无额外等待。回退目录 `backups/before-mic-transport-697496`。构建脚本 `work/download_tmp/android_toolchain/watchdog-probe/build_697496_validation.py`，结果 `work/android_ani_trial/outputs/20261203-000318-332022/Ani-trial-validation.apk`，SHA-256 `2ff2c11ea32606d31f515a1a92066e7ca2dbc4872fba054da92302693e2db180`。v3 同证书、对齐、435 个原成员、改动成员凭据扫描及雷电安装校验通过。下一项为三窗口实测及测试进程内的 Android HttpEngine 对照。[Android HttpEngine](https://developer.android.com/reference/android/net/http/HttpEngine)

## 2026-12-02 · 697495 语音连接故障恢复

697494 三个独立窗口共 30 轮，29 轮有声、28 轮完整、27 轮达到完整性要求。有声样本首声 P50/P90/P95/最长为 4.299/6.848/7.558/8.781 秒，严格验收未通过。第二窗从雷电核对恢复，第三窗晚间独立补跑。697495 为隔离验证包，流式语音的连接和读取空闲超时分别为 3.2、6 秒。写请求正文前失败可用一次现有重试机会，传输中断按未完成归档输入及已有回复。测试端逐轮原子保存，主机逐窗核对编号后原子保存。主机 11 项 SSE、4 项 ASR、分句与 5 项传输回归通过。继续雷电故障注入及真实服务首声复验。正式版 697475。

回执目录为 `work/android_ani_trial/evidence/latency-optimization-697476`。以 `ldplayer-repeat-formal-697494-combined.json` 为三窗结论，保留主机原件、两窗恢复件、第三窗独立件。三窗进入可操作状态需 6.664、5.919、14.075 秒。晚间第一轮 35 秒仍无播放且未见写出标记，第五轮正文欠载一次，第八轮出声后游标停在 57,600 帧且没有完成归档。第九轮模型请求写出 2.260 秒，另等 4.249 秒才出现正文。阶段回执 `ldplayer-repeat-formal-697494-stage-budget.json` 显示有声样本首个供应商音频包 P50 3.488 秒，P90 6.061 秒。主机缓存诊断 `gateway-context-cache-697494.json` 五次合成问答，两次完成且均命中 256 token，首正文 6.696 与 23.439 秒。两次超时，一次 TLS 提前断开。缺少稳定缓存收益证据。

改动位于阿妮工程 `ApiClient.java`、`tools/build_offline_probe.py`、`tests/VoiceRecoveryTest.java`、`tests/VoiceLatencyAndroid.java` 和 `tools/bench_android_voice_latency.py`。新增重试限于请求正文写入之前，沿用已有的首次正文前 SSE 故障补试总次数。读取空闲超时可能终止较慢的回复，超时轮仍算失败。回退目录 `backups/before-voice-transport-recovery-697495`。使用 `work/download_tmp/android_toolchain/watchdog-probe/build_697495_validation.py` 从 697494 组装 `work/android_ani_trial/outputs/20261202-223404-089350/Ani-trial-validation.apk`。SHA-256 `d957b2a35e10944236e4e89629b593e20b1f28f55f9da250a8388bd11543af73`。同证书 v3、16 KiB 对齐、435 个其他成员及变更成员本机凭据扫描通过。实测命令在下文主机验收命令上加 `--onset-probe --record work/android_ani_trial/outputs/20261202-223404-089350/build.json`。

使用 `G:\LDPlayer14` 的空白隔离实例 `Ani Latency QA`，索引 1。主页出现 G 盘空间不足提示后，关闭这条提示，随后观察到 Android 桌面，明确的回环设备 `127.0.0.1:5557` 返回 `sys.boot_completed=1`，系统为 Android 14。看到了磁盘告警，单凭这一次恢复无法归因以前所有 94% 停滞。雷电也把安装盘空间列为新实例卡在 94% 时的排查项。[雷电官方排查说明](https://www.ldplayer.net/support/the-solution-to-fix-loading-failure.html)

Windows 单调钟和客体 `/proc/uptime` 做四点对照。三个间隔约 12 秒，客体与主机间隔差依次为 +6、−28、−3 毫秒。暂未观察到客体系统计时按虚拟机同步时钟差值整体变慢的现象。证据在 `work/android_ani_trial/evidence/latency-optimization-697476/ldplayer-clock-check.json`。

## 网关协议复核

在同一已配置网关和 `deepseek-v4.1-flash` 上，Responses 格式可用，Anthropic 兼容请求返回 HTTP 403，Chat Completions 的低思考请求仍有推理内容。两个窗口的一对一流式对照中，四个 Responses 回合均有推理条目，终态统计含 103、134、133、133 个推理 token。四个 Chat Completions 回合也都包含推理内容。Responses 的首字中位数为 3.227 秒，Chat Completions 为 3.686 秒。两组最大值分别是 6.541 秒和 4.503 秒。这批没有确认可稳定提速的协议，没有切换应用或模型。记录仅保存计时、字符计数和状态。复验工具 `work/android_ani_trial/tools/bench_gateway_latency.py --responses-ab`，证据 `gateway-route-formats.json` 和 `gateway-responses-ab.json`。官方 Responses 格式的 `reasoning.effort=none` 只说明官方接口契约，本轮按已配置网关的实际返回判定。[DeepSeek Responses 接口](https://api-docs.deepseek.com/api/create-response/)

另按 `--native-thinking-ab` 复测顶层 `enable_thinking=false`、模板层 `chat_template_kwargs` 和原 `thinking.type=disabled`，各四轮，12 轮均出现推理内容。`gateway-native-thinking-ab.json` 记录全部样本。[百炼 OpenAI 兼容协议](https://docs.modelstudio.console.alibabacloud.com/en/model-studio/qwen-api-via-openai-chat-completions) · [vLLM 的 DeepSeek V4.1 Flash 配置](https://github.com/vllm-project/recipes/blob/main/models/deepseek-ai/DeepSeek-V4.1-Flash.yaml)

## 安装与边界

697479 隔离 APK 已通过签名验证。首次通过本机调试口推送安装时，Android 包管理器完成完整性检查，随后对暂存 APK 执行 SELinux 标签恢复失败并返回 `INSTALL_FAILED_MEDIA_UNAVAILABLE`。8,536 字节的已签名空白包用同一安装方式复现。改用 ADB 流式安装后，697479 对应的独立测试应用和仪器包安装成功，已安装 APK SHA-256 与构建清单一致。两种方式和脱敏错误回执在 `bench_android_voice_latency.py`，默认流式安装。[Android ADB 安装说明](https://developer.android.com/tools/adb#move)

首次流式运行的 3 轮没有进入识别。后续 291,072 字节的非敏感二进制传输对照表明，Windows ADB shell stdin 会截断 PCM。改用推送纯合成样本、复制到测试应用私有目录并校验设备端 SHA-256。两段样本实际字节数为 119,040 和 293,120。私有 API 配置仍只走应用私有目录，写入后核对字节，试验结束的两组 UID 均已核对卸载。

## 697479 实际起播结果

| 运行 | 说完到播放游标前进 | 动态字幕事件 | 会话写入 | 系统音轨欠载 |
| --- | --- | --- | --- | --- |
| 首次完整输入 | 6.360、6.560、4.956 秒 | 3 轮均有 | 3 轮各一组 | 每轮 1 次 |
| 独立观察音轨 | 5.913、3.874、3.800 秒 | 3 轮均有 | 3 轮各一组 | 每轮 1 次 |

六轮实际播放的中位数为 4.956 秒，P90 为 6.560 秒。第一行三轮的模型请求到首字分别为 4.159、4.446、3.161 秒，PCM 释放至播放为 0.567、0.515、0.487 秒。第二组测到 AudioTrack 的容量和初始门槛均是 12,000 帧，24 kHz 下约 500 毫秒。当次三次欠载在播放游标已分别前进 318,240、276,240、213,120 帧时出现，时间点接近各轮结束。697479 缺少同轮最后写入帧数，仍按原严格门槛计失败。原始回执 `ldplayer-verified-fixture-smoke-697479.json` 与 `ldplayer-track-probe-697479.json`。

三次角色可交互时长为 12.872、9.106、9.737 秒。日志记录两次罩层在 9 秒截止先撤下，一次在角色实际就绪时撤下。已有截屏确认就绪画面含阿妮与麦克风，首张黑底截图在系统首帧采样过早，未拍到头像和白环，这项视觉验收留待重拍。

## 697480 验证候选

只对实时语音回复使用 Android 31 起支持的 AudioTrack 起播门槛，目标为 2,880 帧即 120 毫秒，底层缓冲容量及合成缓冲仍沿当前配置。若整个短音频低于门槛，在完成提交后按真实帧数起播。增加最后写入、实际播放及原始欠载帧计数。只有已确认完整播放且欠载发生在最后一帧之后，测试才将其记作末尾耗尽。新增模型请求发送和首次推理事件计时，日志不含内容。构建可用 `--native --validation --compact-decoded`，该选项只对本次新验证构建的解包暂存目录使用 NTFS 压缩。[Android AudioTrack 起播门槛](https://developer.android.com/reference/android/media/AudioTrack#setStartThresholdInFrames(int))

验证 APK `work/android_ani_trial/outputs/20261202-014112-757633/Ani-trial-validation.apk`，SHA-256 `f0d3476a894e892e562342f72a57ec5575c7a85b91f0865f1563918477e6e3f8`。V3 签名验证通过，雷电内实际安装的 APK 哈希也相同。

两次冷启共六轮的第一声分别是 6.413、6.071、5.500、5.570、3.885、4.560 秒，P50 5.500 秒，P90 6.413 秒，四轮超过 5 秒。六轮均观察到 2,880 帧门槛，调用起播到播放游标前进的中位数是 15 毫秒。697479 另一次三轮对照是 146 毫秒。五轮写入和播放帧数完全相同，逐轮的唯一欠载都在最后一个 PCM 帧之后，没有观察到正文中断。剩余一轮已起播，由旧计时工具在一轮总长 35 秒时主动中断，此前音轨已经交付 641,248 帧。已把首音、游标进展超时和播放完毕观察时间分开。`ldplayer-track-697480.json` 保留包括被中止轮次在内的完整证据。

修正观察窗口后，独立冷启复验三轮分别为 4.138、4.056 和 3.298 秒。三轮均完成，逐轮只写入一组对话且正文无欠载。第三轮在同一会话空闲 60 秒后送入合成输入，音轨完整播出 312,960 帧。证据 `ldplayer-idle-recheck-697480.json`。该批中位数 4.056 秒，仍超过 3.5 秒门槛。

初始六轮模型请求体写出只占 3–6 毫秒，收到首个推理事件到可见首字符仍占 1.071–3.020 秒，中位数 2.542 秒。这个阶段是决定端到端时延的主要变量，提前建连与设备起播只能减少本地阶段的耗时。

已实拍黑底中央圆头像和白色环。较晚的三帧在头像外同一环带有 524、1,276 个差异像素，核对到白环转动。识别未结束时实拍已显示在角色下方的字幕，输入框保持原样，画面未叠上额外浮动提示。证据为 `ldplayer-entry-spin-0-697480.png` 至 `ldplayer-entry-spin-2-697480.png` 和 `ldplayer-live-caption-697480.png`。两次冷启动可交互时间分别为 10.435、9.132 秒。第一次遮罩在实际可互动前 1.102 秒按时限撤下，后一次由角色就绪触发。黑底视觉和延迟是两个独立结论。

G 盘最低降到约 0.38 GiB。对本轮六个验证构建的解包暂存目录做了内容去重。只对路径对应且逐文件 SHA-256 相同的 105 个文件创建 NTFS 硬链接，原文件路径和内容保持可用，回收约 1,923 MiB。工具未写入正式 APK，清单见 `decoded-staging-linked.json`。

30 轮实际起播、黑底头像加载、字幕、播放连续性的验收标准见 `MOBILE_ANI_LATENCY_ACCEPTANCE_20261202.md`。

## 三窗口正式复验

在独立雷电中启动 697480 三次，每个窗口跑 10 轮，其中末轮前空闲 60 秒。原始记录 `ldplayer-formal-697480.json` 已通过最终评分器复算。30 轮中 27 轮完整起播及播完，记录均为一轮一组，全部有动态字幕及完整播放帧数，正文欠载为零。失败的三轮均在第一窗口，分别是识别提供了预览但没有最终文本、模型返回 HTTP 200 后未收到增量，以及推理已开始但观察期没有收到可朗读正文。所有失败都留在验收分母中。当前脚本对足量正式样本失败会返回非零退出码。

| 指标 | 门槛 | 27 个已测起播值 |
| --- | ---: | ---: |
| P50 | 3.500 秒 | 3.933 秒 |
| P90 | 5.000 秒 | 4.329 秒 |
| P95 | 6.000 秒 | 5.818 秒 |
| 最大 | 8.000 秒 | 6.198 秒 |
| 失败次数 | 0 | 3 次 |

结论为未通过。三个角色可交互时间分别为 9.231、8.312、8.242 秒。AudioTrack 调用起播至播放游标前进的中位数是 20 毫秒，P90 是 31 毫秒。模型请求发完至首次推理的中位数为 1.301 秒，推理开始至首个可见字为 0.850 秒，单轮最高 3.001 秒。配置只导入雷电隔离测试 UID，试验后两组 UID 均确认卸载。尚无真人双讲或音色听感结论。

## 697481 恢复候选

- ASR 有实时字幕但云端正常结束后没有最终文本时，仅把该句固定上限的本机 PCM 用同一个识别服务手动提交一次，等确认后再发给聊天。不会把预览直接当成最终用户文本。关闭、切换或取消会终止这次重试。
- 聊天流只有推理就触及长度上限，或未产生可见文字就提前结束时，同一请求预算内重试一次。已有正文、过滤回执和文本输入采用原恢复方式。日志记录明确的恢复阶段，不记推理正文。SSE 八项、ASR 四项与原音频本机回归通过。
- 加载罩层只在实际显示时启动计时，优先随角色就绪撤下。以本轮实测最长冷启为依据，将异常退出上限从 9 秒调至 15 秒。加载动作不增加新的素材和请求，属于显示一致性调整。

已构建 `work/android_ani_trial/outputs/20261202-021047-314988/Ani-trial-validation.apk`，SHA-256 `88e001088175080bd6a108e58d52e961e6b151fe89df6a29ce6836e86530c8cf`，APK v3 签名通过。正式版 697475 的基线 APK 哈希复核通过。新构建暂存同样采用验过内容的 NTFS 链接，记录 `decoded-staging-linked-697481.json`。

回退源文件路径为 `work/android_ani_trial/backups/before-track-optimization-697480` 和 `work/android_ani_trial/backups/before-voice-recovery-697481`。正常验收从项目根调用 `work/bridge_env/Scripts/python.exe -B work/android_ani_trial/tools/bench_android_voice_latency.py --serial 127.0.0.1:5557 --windows 3 --turns 10 --gap 60 --idle-seconds 60 --output <新记录路径>`。

已在雷电实际安装 697481，针对缺失最终识别做一次注入故障复验。`work/download_tmp/ani_asr_preview_replay_697481.py` 用临时回环接口，在第一条流只返回临时字幕。应用接收确认缺失后重新提交完整的 179 帧，服务收到了一个手动提交，聊天只有一个完成轮次。使用现有聊天和 A 音色，首音 3.900 秒，播放完整 94,560 帧，正文无欠载。可交互时长约 9.938 秒，罩层随角色就绪撤下，距测试探针确认互动相差 22 毫秒。回执 `ldplayer-asr-replay-697481.json` 和 `ldplayer-asr-replay-receipt-697481.json`。这是可控的 ASR 失败路径验证。697481 的真实云端 30 轮、模型不下发首包的恢复、真人音色和外放双讲仍待验证。试验后已核对卸载两个隔离 UID，并移除本次 ADB 回环转发。

## 697482 首个回复增量超时

从 697480 的 27 个完整轮次重新按日志拆分。请求发出到模型首字 P50 2.246 秒、P90 2.609 秒，最长 4.398 秒。模型首字到 TTS 首段 PCM 中位 691 毫秒，首段 PCM 到满足缓冲中位 57 毫秒，缓冲放行到原生角色音轨开始中位 304 毫秒。逐轮扣除缓冲放行到播放游标开始的全部耗时，句末到出声的估算中位数仍是 3.584 秒。这个下限来自旧实测轨迹，保留了每轮实际网关、识别和合成耗时。当前中位数还需要从上游或句末检测进一步缩短。

`engine/src/local/animates/selfuse/ApiClient.java` 给实时语音直连的 HTTP 200 事件流加阶段限时。从响应头起到第一个推理或正文增量最多 3 秒。若开始推理，从响应头起到第一个非空白正文增量最多 5 秒。心跳注释和空白增量不续时。超时时关闭该连接，同一请求准许补发一次。正文开始流入后解除限时，本轮不可重新提交。已分配的旧连接与重试连接各自管理，应用继续使用原模型配置、Windows A 音色和原 ASR 尾部门槛。

`tools/bench_android_voice_latency.py` 增加单窗口回环模型故障测试，记录重试开始和阶段超时。以真 ASR、真 TTS 和固定输入驱动 Android。诊断限定隔离实例、本机临时监听及固定凭据。主机 OpenJDK 探针测得连接开始后修改读超时没有唤醒读阻塞，跨线程断开也等到读结束才返回。Android 实现有专门取消网络流的路径，因此需要在雷电实测中验证该行为。源码及构建入口的回退文件在 `work/android_ani_trial/backups/before-gateway-watchdog-697482`。[Android HTTP 连接实现](https://android.googlesource.com/platform/prebuilts/fullsdk/sources/+/refs/heads/androidx-constraintlayout-release/android-35/com/android/okhttp/internal/huc/HttpURLConnectionImpl.java)

签名隔离包 `work/android_ani_trial/outputs/20261202-022318-096284/Ani-trial-validation.apk` 的 SHA-256 为 `752b74fe51e29cfdb3bcb2cef32c7daf795be51c3a993390b82d3199c04ae523`。因 G 盘不足以走完整暂存，`work/download_tmp/android_toolchain/watchdog-probe/build_697482_validation.py` 用现有工具链从当前源码重编 DEX4，并以 697481 已验的隔离包组装。435 个其他成员逐一核对 SHA-256，Android 构建工具确认版本号 697482、隔离包名和调试标记，APK v3 证书与旧包一致，16 KiB 对齐通过，两项修改成员均无本机凭据。雷电已流式安装并核对安装文件哈希。保留的历史暂存有 44 个 `original-classes.dex` 以逐个验证过 SHA-256 的 NTFS 链接去重，回执 `linked-identical-original-dex-697482.json` 记录节省 486,109,184 字节。

整应用三轮模拟网关故障中，第二轮发生 5 秒仅推理等待。关闭旧连接后 3 毫秒内补发，句末到出声 6.683 秒，一个完整聊天轮次，音轨写入和播放均为 65,760 帧。第三轮发首字后故意停 5.4 秒，客户端继续等待并完整播放 61,920 帧，没有重发。三轮均在字幕后完整起播，正文无欠载。第一轮仅心跳用例被冷启动问候请求占用，第一轮用户语音实际收到的是未注入故障的常规回答。该用例另用雷电小型隔离探针覆盖，复用同一个候选 DEX4。仅心跳情况下补发一次并返回一次完整正文，总耗时 3.040 秒。两次均仅心跳时总耗时 6.019 秒，仅报一次错，没有可见增量。取消用例耗时 752 毫秒，没有重发或回调。对应 `ldplayer-model-deadlines-697482.json` 和 `ldplayer-model-socket-697482.json`，两项测试均清理隔离 UID 和回环转发。独立探针只覆盖模型网络流，整应用模拟也只覆盖指定故障。

主机回归另通过 8 项 SSE、4 项 ASR 和分句、连接复用检查。第一轮正式冷启的日志拆分为引擎启动 3.817 秒、Ani 加载 4.516 秒、启动至可交互 9.333 秒。实拍 `ldplayer-user-caption-697482.png` 可见合成用户语句处于底部输入框上方，输入框保持空白。`ldplayer-live-caption-697482.png` 实拍同一字幕槽的上一条阿妮回复。冷启第三窗口遮罩安装后约 0.3 秒和 0.51 秒的抓拍仍为黑屏，真正转圈以可见的渲染截图为准。

`ldplayer-formal-697482.json` 保存三个冷启及三个约 60 秒空闲轮次。30/30 有试验字幕、各一次完整对话提交、完整播放，正文零欠载。按播放游标计，句末 P50 3.646 秒、P90 4.328 秒、P95 5.684 秒、最大 6.480 秒，仅中位数超目标。真实云端本批没有触发 ASR 或模型补发。隔离应用和测试 UID 均已卸载。生产版继续 697475。

`ldplayer-formal-stage-profile-697482.json` 按同一批设备日志拆分。请求发出到收到响应头 P50 1.137 秒、P90 1.428 秒，响应头到出现推理的 28 轮 P50 7 毫秒。请求到正文 P50 1.947 秒，正文到首段 PCM P50 694 毫秒，PCM 到放行 P50 49 毫秒，放行到音轨启动 P50 326 毫秒。三个冷启可交互为 9.333、12.246、8.106 秒。角色引擎耗时分别 3.817、5.809、2.748 秒，后续 Ani 资源加载 4.516、4.818、4.353 秒。三个罩层均随角色就绪撤下，网关首字没有阻塞正常退场。

## 697483 整句首段数字静音与出声测量

Windows A 已登记的四段固定合成 WAV 经比对 SHA-256，其开头逐样本全零区间分别为 106.5、78.83、287.5、91.0 毫秒。保留 20 毫秒、最多去 250 毫秒，四段分别可去 86.5、58.83、250.0、71.0 毫秒，中位 78.75 毫秒。较轻的呼吸和辅音与正文样本照原字节保留。仅测得离线可切长度，Android 流式分包和端到端收益另测。离线证据 `tts-leading-zero-697482.json`。

`VoiceController` 仅在实时语音且起播缓冲首次放行时，从原生口型推理前的第一个 PCM 块中剪去部分全零前缀。首次仍保留至少 20 毫秒和原有合成缓冲门槛，后续 PCM 块和句内的停顿不调整。64 项固定 PCM 前缀波形检查通过。Android 验收同时记播放游标和实际走过的第一个 10 毫秒有声窗，后者的 PCM RMS 至少 500，严格门槛以该有声窗为依据。评分回归验证可拦截首个有声帧缺失或超过门槛。新增原生音频回调和 AudioTrack 就绪两段计时。697482 及更早保留其原播放游标口径。回退路径 `work/android_ani_trial/backups/before-pcm-onset-697483`。

同一网关的固定口语提示对照使用两窗口、8 对固定问题。候选提示要求第一句先用简短且可独立听懂的话回应，原角色动作协议保持。与当前提示相比，成对计算的首正文中位缩短 560.5 毫秒、首个可朗读意群中位缩短 627.5 毫秒。8 对中 3 对变慢，单对最差慢 2.892 秒，候选最慢意群为 6.161 秒。该对照在 Windows 直接调用现有模型，只有固定合成问题和空历史。未将提示装入验证包。探针 `work/download_tmp/android_toolchain/watchdog-probe/prompt_head_697483.py`，收据 `gateway-spoken-first-unit-ab.json`。现有新会话的默认角色提示可能因先补朗读指令使后续回退分支跳过，本轮静态核对确认了调用顺序，尚未修改它的默认角色内容。

697483 通过同证书 v3 签名和 16 KiB 对齐。APK `work/android_ani_trial/outputs/20261202-025054-716047/Ani-trial-validation.apk`，SHA-256 `2b3c7b78d4723cd70ff8e903982d4649d98719b067c0b93de5b26102e169b4a9`。沿已验 697482 APK 重新编译 DEX4，435 个其他成员逐项验 SHA，两个变化成员均无当前凭据。仅去重 11 个早期验证构建的相同 `libil2cpp.so` 暂存，SHA 验证和链接回执 `linked-identical-il2cpp-697483.json` 记录释放 938,123,264 字节。当前雷电出声探针正在运行。

`ldplayer-audible-smoke-697483.json` 的四轮已真实安装并复核设备 APK SHA。四轮均在字幕后形成一次完整对话和完整音轨，正文均无欠载。首包确实剪掉 2,819、3,498、1,548、3,520 个全零样本，即 117.5、145.8、64.5、146.7 毫秒。首个有声窗口径为 5.704、4.504、5.946、5.386 秒，P50 5.386 秒。与播放游标起步的差为 106、31、288、136 毫秒。模型正文耗时 2.537–3.970 秒，高于 697482 旧窗口，非同批 A/B。PCM 放行到原生首回调为 275–473 毫秒。AudioTrack 建立则只花 11–28 毫秒，从就绪到启动 1–4 毫秒。优先关注当前网关生成正文和原生回调等待。四轮隔离 UID 已卸载。`ldplayer-animating-cover-697483-a.png` 和 `ldplayer-animating-cover-697483-b.png` 是另一次冷启的实拍帧，可看到独立黑底、头像和不同角度的白色弧线。

`ldplayer-audible-recheck-697483.json` 的另一冷启窗口三轮有声帧为 5.566、3.983、5.801 秒，P50 5.566 秒，含最后一轮的 60 秒空闲恢复。三轮均完整，正文零欠载，并在退场后核对两个隔离 UID 均已卸载。完整角色可交互耗时 8.995 秒，遮罩随角色就绪撤下。同期桌面配置复核得到同一个 DeepSeek 模型、`thinking.type=disabled` 配置及 256 输出预算。

给真实网关加入纯合成的两轮历史另做 8 对提示对照。当前提示有 1 轮无正文，候选 8 轮均有正文。在 7 对均有正文的样本中，候选首个可朗读意群成对中位慢 1.048 秒，最慢 6.752 秒。无历史时看到的提速不能推广到持续对话。保留当前线上提示。复现 `work/download_tmp/android_toolchain/watchdog-probe/prompt_history_697484.py`，回执 `gateway-spoken-first-unit-history-ab.json`。最新编译类的本地回声、语音门和插话匹配回归通过，未涉及真人外放回录。

两次 `bench_android_voice_latency.py --native-warm-probe --windows 1 --turns 1` 仅用雷电和固定 PCM，未导入三项云端凭据。先静音预热 360 毫秒，4 对中 3 对首个有声回调变慢，成对中位慢 111 毫秒。另复验 720 和 1,050 毫秒，4 对成对中位慢 266 毫秒。1,050 毫秒预热能在送入有声 PCM 之前提前回调 19,200 字节，仍未改善有声回调等待。16 次回调总字节数都完整，返回 PCM 与输入逐字节不同。保留原生播放路径，预热只留在诊断工具。两个隔离 UID 在两次探针运行后均卸载。回执 `ldplayer-native-callback-warm-probe-697483.json` 和 `ldplayer-native-callback-warm-long-697483.json`；准备时只将 10 个 SHA 相同的旧 `libil2cpp.so` 生成暂存去重，释放 853,274,624 字节。

现有网关目录 HTTP 200，同列 `deepseek-v4.1-flash` 和 `deepseek-flash`。后者是 DeepSeek 官方标注的 V4.1 Flash 名称。对当前第三方网关做 8 对固定短问句，原名首字 P50 3.517 秒、P90 4.380 秒，官方名入口 P50 3.460 秒、P90 5.315 秒。两边 16 次均出现推理流，返回模型名称各自沿请求名，网关实际映射版本尚无更强证据，未采用此入口。回执 `gateway-v41-official-alias-ab.json`。[DeepSeek 模型目录](https://api-docs.deepseek.com/api/list-models/) · [DeepSeek V4.1 Flash 发布记录](https://api-docs.deepseek.com/updates/)

保持 `deepseek-v4.1-flash` 原模型名称另做 8 对原 `thinking.type=disabled` 和 `reasoning_effort=low` 对照。16 次均有正文和推理流。原配置首字 P50 3.099、P90 3.696 秒，低推理参数首字 P50 3.212、P90 3.342 秒。推理字符串中位 183.5 和 181 字符，未见稳定常态收益。设置未装入候选。回执 `gateway-v41-reasoning-low-ab.json`。[DeepSeek 思考模式和参数](https://api-docs.deepseek.com/guides/thinking_mode/)

## 697484 完整短首句提前合成

用同一 A 音色、相同固定文本、首句和后文固定相隔 450 毫秒，做 8 对主机真实百炼对照。完整短首句提前送合成时，首个含声音频块 8 对均提早 347–479 毫秒，配对中位提早 444 毫秒。3 对返回 PCM 逐字节一致，其余各对长度和波形有变化。文字不改，对照未包含 Android 音轨，也没有真人听音判断。回执 `tts-short-sentence-ab-697483.json`，复现 `bench_voice_latency.py --tts-short-sentences --windows 2 --turns 8`。

`SpokenPhrases.java` 只对实时语音第一个可读段放开完整短句的分段门槛。要求至少 3 个字母、数字或汉字，且有句号、问号或感叹号。未闭合标记、简短语气词、后续分段与编辑框回复沿原条件。主机 8 项 SSE、4 项 ASR、短开头和连接检查通过。新隔离包 `work/android_ani_trial/outputs/20261202-031335-406097/Ani-trial-validation.apk` 的 SHA-256 `5d132e8e6dff348b15088cb149d388f8846a82263bb55d9ae2bbc04082e7285f`，匹配同证书 v3、16 KiB 对齐及 435 个未改成员。备份 `work/android_ani_trial/backups/before-short-opening-697484`。暂存减重回执 `linked-identical-il2cpp-697484.json`。

雷电用回环模型固定首句和后文相隔 2.2 秒，使用真实 ASR 和 Windows A TTS。完整短首句在首字后 1 毫秒送合成，首个有声帧早于模型完成 952 毫秒，句末到有声帧 1.853 秒。但首句播到 19,200 帧时 PCM 暂空，实际出现一次正文欠载。对照把句号放到后续增量，间隔 2.197 秒才触发短句分段，出声在模型完成后 1.253 秒，整段无欠载。两轮写入和播放完整且各只有一次模型请求。旧诊断汇总误把对照中迟到的短句标记当成失败，准确触发时间保留在 `ldplayer-short-opening-697484.json`。据此停留在候选阶段，下一版针对实测间隙加保护。隔离 UID 和转发已清理。

## 697485 短首句预合成与起播保护

模型先发完整短句时，合成可尽早开始。`SpokenPhrases` 在只送出短首句期间告知 `VoiceController` 暂存 PCM。`SpeechStartBuffer` 即使满足常规阈值或超时仍保持短首句，直到下一段可朗读文本已入队，或者模型明确完成。最终只有一句的回复也会播放，其他分段保持原有缓冲。增加两次出声之间的缓存回归和单句完结播放检查。回退 `work/android_ani_trial/backups/before-short-opening-continuity-697485`。雷电等同的停顿故障复验进行中。

697485 隔离包路径 `work/android_ani_trial/outputs/20261202-031850-992153/Ani-trial-validation.apk`，SHA-256 `182d2cf02bf51bab3c96b1f782bca6827ab053010db4d2e05b884b4b7ebf9dd3`。同证书 v3、16 KiB 对齐、435 个其他成员的 SHA-256 和安装文件哈希均通过。重编 DEX4 只增加这两个类的相关 Java lambda 编译类，与其他 DEX 无重复，两个改动 APK 成员不含当前凭据。主机恢复、分句及首句缓冲判定、实时回声与插话回归通过。

雷电用同样 2.2 秒停顿重跑。完整短首句的合成 PCM 早于模型完成 1.438 秒，后文进入合成队列后开始播放，句末到有声帧为 3.254 秒。把句号推迟到第二段的同文本对照为 4.019 秒，受控差 0.765 秒。只有一句且正常完成的第三轮为 1.791 秒。三轮均各一次模型请求、完整归档、完整音轨，正文无欠载。诊断限定注入模型、真实 ASR 与 A 音色。对照证据 `ldplayer-short-opening-697485.json` 和 `ldplayer-short-opening-receipt-697485.json`。隔离 UID 和 ADB 转发已清理。三个实际云服务窗口共 30 轮独立验收已启动。

`ldplayer-formal-697485.json` 的三个冷启窗口及各窗口一次 60 秒空闲恢复全部执行。30/30 实际起播，全部归档且播放帧到达最终写入总量。严格有声口径 P50 4.109、P90 4.855、P95 4.943 秒，最长 5.610 秒。短首句实际触发 3 次。第 3 窗口第 1 轮未走短首句，在播放 9,600 帧时队列清空并记 1 次正文欠载，模型在音频前已完成。其他 29 轮正文无欠载。模型首字 P50 1.928 秒，逐轮扣除模型阶段后剩余链路中位 2.090 秒，按当前链路反算每轮分配到 3.5 秒线的模型等待中位约 1.384 秒。三个可交互时间为 9.273、7.967、8.471 秒。分段 `ldplayer-formal-stage-profile-697485.json`。自动验收未通过，隔离 UID 已清理。

雷电使用真实 A 音色及实际音轨，按固定顺序注入 ASR 的回声、用户渐进字幕及完整结果。旧音频在回声、用户第一条未确认增量时持续。下一条不同用户增量确认后旧音停止，完整结果到达才出现新模型请求。模拟关麦后最终回调仍能归档和播放。同一个探针共 3 次准确的模型请求，假回声未传给模型。六项交互链回归均通过。ASR 回调及关麦状态为测试构造，实体麦克风 AEC 和外放听感待人声复验。回执 `ldplayer-duplex-callback-697485.json` 和 `ldplayer-duplex-callback-receipt-697485.json`。隔离 UID 及转发已清理。

## 697486 首个音频块的缓冲

同一雷电使用固定 PCM 和真实 Android AudioTrack，重现 697485 的初始 400 毫秒音频在后续数据至 610 毫秒才到达时发生一次正文欠载。首批后 30 毫秒接上下一批、以及完整 320 毫秒短音频均正常。诊断未配置云端凭据，回执 `ldplayer-initial-pcm-gap-697485.json`。

`VoiceController` 在 Android 31 及以上的实时语音将实际音轨起播门槛设为最多 12,000 帧，即 500 毫秒。首批已足够时可以直接起播。起播前 `WRITE_BLOCKING` 请求最多写入门槛剩余空间，防止一次写入越过可用容量卡住。短于门槛的完整音频沿原有结束分支以实际帧数起播。新版重放同一三组 PCM 及真实云端计时待复验。回退 `work/android_ani_trial/backups/before-native-initial-gap-697486`。

697486 验证 APK `work/android_ani_trial/outputs/20261202-034609-368876/Ani-trial-validation.apk`，SHA-256 `f8ee3045f1eb5ec18c9c3ce0e3205f235f153acdf28df9769db3d417379cc15a`。v3 同证书、16 KiB 对齐、435 个 APK 非变化成员校验及雷电实际安装通过。13 个相同的旧生成暂存去重释放 553,926,656 字节，回执 `linked-identical-il2cpp-697486.json`。

三组设备音轨探针对照 `ldplayer-initial-pcm-gap-697485.json` 与 `ldplayer-initial-pcm-gap-697486.json`。续 PCM 在 610 毫秒到达时，旧版播后欠载一次，新版等待续包后 633 毫秒起播并无正文欠载。续 PCM 在 30 毫秒到达时，两版均完整无欠载，首帧分别为 16 和 57 毫秒。只有 320 毫秒的完整短音频是 17 和 122 毫秒，均完整无欠载。三组都实际观察到音轨预期的最终播放帧数。当前两个真实云端冷启动窗口复验进行中。

`ldplayer-audible-recheck-697486.json` 两冷启窗口 8/8 起播、提交及播到最后应有帧，正文零欠载，实际有声帧 P50 5.244、P90 7.185、P95 7.185、最慢 7.185 秒。窗口耗时 9.502 和 8.654 秒。最慢一轮模型开始至请求写入耗时 1.312 秒，随后模型正文耗时另计 3.572 秒。该轮没有记录 HEAD 预热成功，连接前置这项耗时仍有长尾。此批不构成对 697485 的同窗口延迟比较，验收未过。两个隔离 UID 已卸载。

## 697487 完整短音频提前唤醒播放线程

697486 对 320 毫秒完整 PCM 的设备探针暴露了空播放队列最多等待 100 毫秒的问题。`VoiceController` 在原生侧确认本轮 PCM 结束后用独立零长度队列事件唤醒音轨线程。实际 PCM 逐段写入，仍需预填满 500 毫秒或有已确认的完整短音频，仍按实际写入帧排空。回退 `work/android_ani_trial/backups/before-completion-wakeup-697487`。真实云端 697486 复验结束后构建并重跑音轨探针。

697487 验证 APK `work/android_ani_trial/outputs/20261202-035521-843440/Ani-trial-validation.apk`，SHA-256 `74cc92369cb75120700e210c6330e3df308a0f0b01443bd11c7f736dc6397b2f`。同一证书 v3、对齐、435 个未改成员和雷电实际安装通过。三组 PCM 探针重跑，610 毫秒迟到续包仍无正文欠载，首帧 639 毫秒；30 毫秒正常续包首帧 50 毫秒；320 毫秒完整短音频由 122 降到 16 毫秒。全部帧数正确，三组均无欠载，隔离 UID 已卸载。回执 `ldplayer-initial-pcm-gap-697487.json`。31 个内容一致的旧 `libunity.so` 生成暂存去重，释放 697,634,816 字节，回执 `linked-identical-libunity-697487.json`。

## 697488 恢复已定义的默认角色设定

`OriginalConversation` 原来的调用顺序先把空人设变成有字的朗读说明，`AniEffectStream` 和 `ApiClient` 的默认人设回退随后被跳过。`Ani` 角色未保存自定义设定时明确采用现有 `AniDefaults.PERSONA`，再按原顺序附加朗读、动作约定。已有的自定义设定继续优先。

固定合成两轮历史的双窗口主机 A/B，恢复默认的 8 轮均有可读正文，旧提示 1 轮没有正文。7 个完整配对的首正文配对中位快 244 毫秒，首个可朗读意群配对中位快 255 毫秒。2 对变慢，最差慢 867 毫秒。证据 `gateway-default-persona-ab.json`，复现临时脚本 `gateway_default_persona_ab.py`。安卓请求收据和真实服务复验已安排，发布保持在 697475。回退 `work/android_ani_trial/backups/before-default-persona-697488`。

697488 验证 APK `work/android_ani_trial/outputs/20261202-035816-479425/Ani-trial-validation.apk`，SHA-256 `b8497130691565e2468780e855c7e11a8211f156955363e891fb4b7ae60c5d1b`。v3 证书、16 KiB 对齐、其他 435 个成员逐个校验及雷电安装通过。回环实测第一轮请求含默认设定，第二轮只用隔离验收的自定义设定，两个请求都保留朗读与动作约定，实际播放都到最后应有帧。第一轮报告 1 次未采到发生位置的系统欠载，无法判定是正文中还是终点，不能当作零欠载。回执 `ldplayer-persona-probe-697488.json` 及 `ldplayer-persona-probe-assessment-697488.json`。两个真实云端窗口另行执行。

验收探针现将采到的正文欠载、最后一帧后的耗尽及没有采到位置的系统计数分别留证。正文欠载和未定位计数都使严格验收不通过。测试线程第一次有音轨游标后改为 8 毫秒循环取样。固定日志回归检验三种分类。当前已启动的旧采样口径仍可按其原始事件重新核算，不能把任何未定位计数转成终点耗尽。

697488 的两冷启、8 轮真实云端 `ldplayer-audible-recheck-697488.json` 已全量完成。8/8 实际出声和完整写入最终帧，按严格有声帧 P50 4.223、P90 5.000、P95 5.000、最大 5.000 秒。第一个窗口第 4 轮有 1 次未定位系统计数，上一行最后观察游标 239,616 帧，最终为 239,692 帧。无法从该采样点推断欠载发生在何时，仍算严格未通过。模型请求已发至首正文 P50 1.953 秒，按同批实测反算 3.5 秒门槛分配到模型的时间中位约 1.229 秒。两个冷启到可交互 11.236 和 8.170 秒。旧采样轮的隔离 UID 已卸载，8 毫秒取样的独立复验已启动。

`ldplayer-underrun-sampling-697488.json` 独立冷启 4 轮使用 8 毫秒采样。实际出声依次为 4.953、4.775、4.617、3.982 秒，含一次 60 秒空闲恢复。各轮完整出声、归档及排空。四个系统计数都实测发生在最后应有帧，正文和未定位计数均为零。可交互耗时 8.617 秒。该复验说明采样问题在新窗口未重现，原窗口的未定位计数保留。最新版验收仍未过。697488 源文件、变更成员的本机配置扫描和装包签名均核对，隔离测试 UID 已处理。正式 697475 发布 APK 的 SHA-256 与归档一致。

当前优先验证现用同一 DeepSeek V4.1 Flash 是否有获授权且能更快输出正文的入口。已配置网关上的协议、别名、关思考、低推理、口语提示均做过对照，暂未得到能覆盖不同窗口的稳定低延迟。使用同模型的替代入口需要实际可用的本机配置，尚未获得。下一轮若有可用入口，先在现有雷电标准下独立测模型正文，再完成三冷启至少 30 轮重复确认。继续保留 3.5/5/6/8 秒门槛、原 Windows A 音色和零正文欠载要求。

故障验证后 G 盘约剩 0.71 GiB，下一次大 APK 推送需要先检查空间。本轮活动限定雷电本机隔离实例，未发布新版。

## 后续轮次 · 音轨开头波形与模型连接预热

`--onset-probe` 在雷电统计原生 PCM 开头 1 秒的首个非零帧、10 毫秒窗口 RMS 到达点和原生块到达间隔，只输出数字。`ldplayer-waveform-onset-697488.json` 的两个冷启窗口 8/8 完整播放，零正文或未定位欠载，严格有声帧 P50 3.781 秒、P90 和 P95 7.086 秒，未通过。最长轮中模型请求已发至可见正文为 4.979 秒。

8 轮中 7 轮原生输出的第一段全零样本至少 119.04 毫秒，最长 443.38 毫秒。另一轮约 26 毫秒处即有非零样本，直到 380 毫秒 RMS 才超过 500。这段低电平序列需要保留。两种样本解释了首个音轨游标和首个可辨有声窗口之间的差异，验收口径保持。21 个内容逐一核对的旧场景生成暂存做了链接去重，释放 699,133,952 字节，回执 `linked-identical-ani-scene-onset.json`。

697489 将预热记录与实际请求完成时间关联。麦克风已开启且出现新语音时，可以在首次使用或 30 秒无成功连接后异步发送原 HEAD。短时间内的连续语音复用连接池，失败的 HEAD 会清除本轮在途对象。验证包 `work/android_ani_trial/outputs/20261202-042246-271492/Ani-trial-validation.apk`，SHA-256 `86f35f4e830c2faf500f39e2b082dd621f8695c9d107c507acb9347d62533e9a`。同签名 v3、对齐及 435 个未改成员的哈希均通过。回退 `work/android_ani_trial/backups/before-idle-model-connection-697489`。

回环模型、真实 ASR 和 A 音色的雷电收据 `ldplayer-idle-model-transport-receipt-697489.json` 记录 `HEAD → POST → POST → HEAD → POST`，包含 60 秒空闲，两次预热都与随后 POST 复用了同一条 TCP 连接。三个回复均播放到最后应有帧。主机恢复检查通过，包含 HEAD 404 后复用，HEAD 503 失败后仍可正常 POST，八项 SSE 和四项 ASR 检查。隔离 UID 已清理。

## 697490 跨包的回复开头数字静音

只在实时语音下，`PcmLeadingSilence` 跨包计数 24 kHz PCM16 开头的精确零值，最多剪 600 毫秒，保留 20 毫秒，剪切不足 40 毫秒时保留全部。保留所有非零样本及后续 PCM，短全静音流结束时原样释放。裁切后的同一份 PCM 仍走实时起播预填、原生口型和实际 AudioTrack。127 组分包、全零及 PCM 边界逐字节核对通过。回退 `work/android_ani_trial/backups/before-stream-pcm-opening-697490`。

雷电使用相同六组音频和发送间隔，原生输出及音轨对照 `ldplayer-pcm-prefix-697489.json`、`ldplayer-pcm-prefix-697490.json`。两段 440 毫秒前缀的出声分别提早 354、240 毫秒，160 毫秒的提早 42、34 毫秒，12 毫秒的晚 4、11 毫秒且完整保留帧数。各组全部播到原生回调的最终帧，两版本各组均见一次未定位的系统原始计数，此固定音频探针没有记录计数发生位置。两个 UID 已核对卸载。未使用真实 ASR、模型或 TTS。

验证包 `work/android_ani_trial/outputs/20261202-043012-440360/Ani-trial-validation.apk`，SHA-256 `5304eddadedfc021c4c5e883c4760d8b8279d2f8d510b8b7b41611cc4789f26f`。同一 v3 签名、16 KiB 对齐、435 个未变成员、雷电实际安装、两个修改成员的凭据扫描均通过。44 个内容一致的旧降噪模型生成暂存去重，回执 `linked-identical-ani-denoiser-onset.json`。

`ldplayer-waveform-onset-697490.json` 的两冷启窗口 7/8 完整出声及排空，七个完整轮次零正文或未定位欠载，严格有声 P50 4.294、P90/P95 6.108 秒。两次冷启可交互耗时 10.753 和 9.126 秒，都在角色就绪后撤罩。原生输出首个非零的中位 21.625 毫秒，P90 24.917 毫秒。另有三个低电平开头在 300–390 毫秒后才达当前有声阈值，源码保留这些非零样本。未完成的第一轮已成功预热、识别及收到模型 HTTP 200 和推理，35 秒后仍无表面正文及音轨，也无旧超时日志。原日志未区分控制标签与原始正文，以及正文前的传输错误，首次现场故障根因尚未由该记录确定。隔离 UID 已清理。阶段概要 `ldplayer-waveform-onset-stage-profile-697490.json`。

## 697491 可见正文前的限时和重试

实时语音 SSE 使用同一个动作标签解析器核对首个非空可见正文。动作标签与正文的首段一起交付，单独标签无法解除计时。HTTP 200 事件流在正文前发生 IOException 时，用同请求补发一次。正文已经交付后沿旧路径收尾。仅记录首次原始正文存在和前段传输错误标记。主机增加只输出标签后结束、标签后正文和标签后内容过滤三项，11 项 SSE、4 项 ASR、分句和连接回归通过。备份 `work/android_ani_trial/backups/before-visible-model-deadline-697491`。

验证包 `work/android_ani_trial/outputs/20261202-043816-021365/Ani-trial-validation.apk`，SHA-256 `e937ee957db659f2f3f903fd7cd2e32886ab9d414c0f54add391fbdd6464ed76`。同 v3 签名、16 KiB 对齐、435 个非变动成员和变更成员的凭据扫描通过。29 个一致的旧 `body_enc.model` 生成暂存去重，回执 `linked-identical-ani-body-encoder-697491.json`。

雷电四条回环模型场景均通过，使用实际 ASR、Windows A 音色和原生音轨。只有推理和分包动作标签时 5.006 秒后补发，标签后断连时 5 毫秒后补发，仅标签直接结束时 7 毫秒后补发。可见文字到达后遇 5.5 秒连接停顿仍读原流。四轮均单次归档并完整播放，正文及未定位欠载零。回执 `ldplayer-model-visible-text-receipt-697491.json`。安装与隔离 UID 清理均实际执行。主机同样的只标签场景在 697490 上触发断言。

真实云端长测在首窗口第八轮后停止，现场记录 `ldplayer-formal-aborted-pending-697491.json`。第 1 轮出声 4.080 秒。第 2 轮模型已明确输出正文，隔离 SQLite 只读查询确认 47 字符待处理答案及 `length` 结束原因。测试配置上限 256 token。第 3–8 轮均已识别但没有新模型请求，原因是旧待处理回复阻断实时提交。这连续六轮与第二轮为同一故障的后果。保留原始八轮、停止该批、卸载两隔离 UID。发现旧跑法只停止进程、在窗口之间沿用同一测试数据库。

## 697492 实时语音未完成回复归档及窗口独立性

使用现有数据库事务将未完语音回复标为未完成，保留中断原因及旧编辑草稿。下一轮实时语音从发送历史中排除未完成轮次，编辑框原暂存流程继续使用。测速探针在仅限固定包名的隔离 UID 清除合成 Ani 测试档案，每次从零消息冷启动，严格将未完成归档计作失败。新增可选 `--model-max-tokens` 仅用于隔离实测，当前基准记录 256，试验另比较 512。未应用新的生产模型配置。

验证包 `work/android_ani_trial/outputs/20261202-044814-840614/Ani-trial-validation.apk`，SHA-256 `5e2b5352443d637beb9271b674e5810722a42098bfca9a49595639a35ac5c0ba`。同 v3 签名、16 KiB 对齐、雷电实际安装、435 个非变动成员和修改成员凭据扫描逐一验证。44 个一致的旧 `body_dec.model` 生成暂存、23 个一致的旧 Ani 资源包生成暂存去重。回执 `linked-identical-ani-body-decoder-697492.json`、`linked-identical-ani-assets-697492.json`。回退 `work/android_ani_trial/backups/before-voice-incomplete-archive-697492`。

`ldplayer-model-incomplete-archive-receipt-697492.json` 用回环模型给第一轮返回 `length`，实际 ASR 和 A 音色。首轮被保存为一组未完消息，余两轮分别在 2.120、2.025 秒出声，完整排空，零正文及未定位欠载。模型请求保留完整历史，三轮携带的历史消息数 0、0、2，均未携带第一轮的固定残缺正文。验收 UID 已清理。验收器固定样本验证 30 个合格记录可通过，未完归档及继承旧会话两种样本拒绝。

两档实时配置各以两个独立冷启动窗口、每窗四轮复验。新增 `--pcm-reserve-probe` 用固定 PCM 在同个窗口配对比较推理前 700 与 240 毫秒储备，包含一次 310 毫秒延迟续包，每轮记录最后播放帧和欠载首次采样位置。两项新探针没有修改应用音频配置。

`ldplayer-token-budget-comparison-697492.json` 完整记录四窗口。两档各 8/8 有动态字幕、一次完整归档和完整播放，零正文及未定位欠载。按严格有声帧，256 为 P50 4.021、P90/P95 5.202、最大 5.202 秒；512 为 P50 4.154、P90/P95 4.706、最大 4.706 秒。每个窗口初始对话条目为零，四次冷启到可交互耗时 9.395、8.869、9.558、8.265 秒。实际模型网关及模型一致，顺序运行的小批样本不足以判定上限改变对长尾的因果效果，测试后两批 UID 均清理。256 保持为当前生产配置，正式验收仍未通过。按实际空闲时段链接去重了 32 个内容相同的 `inbetween_c5.model` 生成暂存，释放 640,544,768 字节，回执 `linked-identical-ani-inbetween-697492.json`。

`ldplayer-native-pcm-reserve-697492.json` 的 12 个固定音频运行均到达最后应有帧，原始系统计数全部在最终帧。降低原生推理前储备至 240 毫秒后，六对出声差值分别为提前 214、91，延后 59、44、66，提前 24 毫秒。该测试同窗交错顺序，三对续包额外延迟 310 毫秒。属固定 PCM 诊断，六对中只有三对提早，应用储备保持现值。验收 UID 已清理。

同一 Windows A 音色及固定中文，用主机真实 CosyVoice 做八对逐字提前发送与成句发送。八对 PCM 的内容及帧数均完全相同，有声 PCM 首包配对中位仅提前 12 毫秒，差值范围延后 43 到提前 95 毫秒。未更改 Android 的送词方式。回执 `tts-early-text-packets-ab-697492.json`。按 256 实测每轮反算，3.5 秒目标留给模型写出到首正文的时间中位 1.257 秒，而实测模型阶段 P50 1.749 秒，正文到首原始 PCM P50 0.725 秒。`ldplayer-current-clock-budget-697492.json` 只分解历史轨迹。

697492 雷电双讲探针六项全过，覆盖未确认首个字幕、确认插话、播放回声、等最终文本及关麦后尾句发送。模拟的是 ASR 回调和模型响应，A 音色及实际 AudioTrack 按产品路径运行，未测实体麦克风及真人听感。回执 `ldplayer-duplex-callback-receipt-697492.json`。

`ldplayer-formal-697492.json` 在三次独立冷启动及真实 ASR、模型、Windows A 音色下各跑十轮，末轮前各空闲至少 60 秒。30/30 首声、字幕、唯一完整归档及音轨最终帧全部达到。P50 3.896、P90 4.585、P95 4.691、最大 6.592 秒。第一窗第 3 轮在采样最后看到 258,560 帧，实际最终 258,859 帧。原始系统计数多一，未记录到出现位置，按严格口径计一个失败。其他 29 个系统计数采到的位置均在最终帧，已定位正文欠载零。最慢一轮模型请求写出到可见字为 4.497 秒。三窗口交互耗时分别 9.528、7.639、7.815 秒，分项见 `ldplayer-formal-stage-profile-697492.json` 及 `ldplayer-formal-entry-phases-697492.json`。隔离 UID 已卸载。

新增正式探针在观察到原生发送结束且只剩至多 1,920 帧时每 2 毫秒读一次游标与计数，其他采样与音轨保持原设置。代码已编译，旧正式收据按实际采样保留。

## 697493 Ani 资源外层存储及旧版未完语音

697492 的无云凭据进场对照使用两份同签名 APK。变体 `work/android_ani_trial/outputs/20261202-052617-258093/Ani-trial-entry-storage-probe.apk` SHA-256 `a70b710ca08bc028c92c93ba5df1027033d859f2652c1281d8739f3c58edc8b8`。437 个正文成员逐一解压后哈希相同，区别限定于两个 Ani Android `AssetBundle` 的外层 ZIP 方法。原包的五次启动到交互中位为 8.118 秒，直接存储的五次为 5.900 秒，换回原包三次为 7.814 秒。五次变体均比八次原包更快，Ani 角色阶段的合并原包中位从 4.407 降到 2.155 秒。三组均在角色就绪后撤罩并清理隔离 UID。总量增加 5,009,408 字节。回执 `ldplayer-entry-packing-comparison-697492.json`，入口 `--entry-only-probe`。

697493 合并两个已验证的存储策略。下一次语音提交前把旧版遗留的有正文未完回复通过原事务转成未完成轮次，保存原因和现有编辑草稿，从本轮语音历史排除该未完轮次。编辑框发送时原有未完回复选择仍可使用。备份 `work/android_ani_trial/backups/before-entry-storage-and-legacy-pending-697493`。

697493 验证包 `work/android_ani_trial/outputs/20261202-053338-433677/Ani-trial-validation.apk`，SHA-256 `134ab79db5d0151854961a25c615e3b86ce8dac792d433b5e42908f46f76af84`。基于已验证直接存储变体做同证书 v3 签名，验证 16 KiB 对齐、435 个未改成员、目标资源保存方法及两个变更成员的凭据扫描。全量入口已加 `ANI_ENTRY_BUNDLES` 对应配置和签后断言。已用同一 Apktool 和两个同路径合成文件做解包重打，`doNotCompress` 生效且文件字节相同，尚未重跑完整生产解包。生成暂存去重回执 `linked-identical-ani-face-entry-probe.json`、`linked-identical-ani-audio-entry-probe.json`、`linked-identical-ani-metadata-entry-confirmation.json` 和 `linked-identical-ani-native-library-697493.json`。

`ldplayer-model-legacy-pending-receipt-697493.json` 确认候选已安装。隔离档案预置旧未完记录及一个编辑草稿，继续说话后归档了旧记录、保留草稿、未将残缺正文送模型。本次仅一个新模型请求，首声 2.339 秒，实际音轨完整。使用回环模型、真实 ASR 与 Windows A 音色，验收 UID 已核对卸载。随后真实云服务批次在 ADB 流式安装超时且清理查询亦超时时中断，尚未给该批导入凭据。只重启独立 Ani Latency QA 实例后，Windows 界面实看停在 94% 并提示 G 盘空间不足。验收工具已改为写出明确的超时及清理待核验收据。

将 370 个经 SHA-256 确认内容相同的生成暂存文件关联到同卷硬链接，共释放 2,308,464,640 字节。路径只在带构建记录的旧 `decoded/assets`、`decoded/lib`、`decoded/res`。进场窗口恢复，ADB 确认 Android 启动完成、两个验收包不存在、反向转发为空。`ldplayer-disk-recovery-697493.json`、`linked-identical-generated-headroom-697493.json` 留证。真实服务复验重新用新安装会话执行。

恢复后一轮非流式安装返回 `INSTALL_FAILED_MEDIA_UNAVAILABLE`，未开始语音测试，已核对无验收包。恢复流式安装后完成了候选 `ldplayer-duplex-callback-receipt-697493.json`，实际 A 音色及音轨的模拟回声、插话与关麦尾句六项全过。两个固定入口图像暂未由第一次探针保存，已更正对 logcat 页眉的识别并重新运行。

`ldplayer-recheck-697493-stream.json` 记录两个空白档案的冷启动窗口和 8/8 个有字幕、完整出声、归档及排空的真实服务回合。2 毫秒末尾取样下正文或未定位欠载为零。两个窗口的进场为 6.820、6.034 秒，严格首声 P50 4.180、P90/P95/最大 8.128 秒，未通过。最长轮为空闲后的第一轮，模型请求提交到写出为 2.905 秒，其前的 HEAD 预热在 1.505 秒后失败。请求已发到模型首正文另耗时 3.022 秒。细分回执 `ldplayer-recheck-697493-stage-profile.json`，隔离包已卸载。

697493 的新版截图探针已实看 `ldplayer-entry-697493-2.png`，黑底、圆头像及白环在实际加载时出现。另两帧在系统切换窗口期间仍为启动背景。字幕首张截图记录的是下面的初始提示，动态字幕以实际运行日志及重复双讲回归为证。旧探针重复六项双讲通过和隔离 UID 卸载见 `ldplayer-duplex-callback-receipt-697493-visual.json`。

## 697494 空闲后的模型预热补试

首个 HEAD 的读超时仍为 1.5 秒，失败后延后 160 毫秒至多补试一次，第二次读超时 2.4 秒。短时间的连续语音依旧复用，开新请求、停麦或关闭时清除尚未执行的补试。应用的正常 POST 自行运行。预热无聊天正文。主机 11 项 SSE、4 项 ASR、分段及 HEAD 404/503 等回归通过。回退 `work/android_ani_trial/backups/before-warm-retry-697494`。

隔离验证包 `work/android_ani_trial/outputs/20261202-055808-629238/Ani-trial-validation.apk`，SHA-256 `1d007a8ebbbb696055542d7248ef456d80f16fc55c6040d7405fd1c13089fee6`。同证书 v3、16 KiB 对齐、435 个未改成员、两个直接存储资源包及修改成员的凭据扫描通过。基线 697493 在可控 HEAD 超时后的请求顺序为 `HEAD 404 → POST → POST → HEAD 503 → POST`，末轮等待满 60 秒、三条真实 ASR 和 A 音色完整排空。回执 `ldplayer-idle-model-transport-receipt-baseline-697494.json`。

候选长句档在首次 HEAD 发出后 1.676 秒发出补试。回环让补试响应在 1.85 秒返回，用户说完后 POST 复用了该 TCP 连接。短句档在首次 HEAD 发出后 1.681 秒补试，回环延迟补试的响应至 2.23 秒，POST 在补试发出后 1.694 秒用另一连接发出。两档中七次 ASR 与 TTS 真服务、回环模型均完整播放，单次归档，未见正文或未定位欠载，隔离 UID 均卸载。回执 `ldplayer-idle-model-transport-receipt-candidate-697494.json`、`ldplayer-idle-model-transport-receipt-candidate-short-697494.json`。真实网关的两窗口复验进行中。

已实看雷电实拍 `ldplayer-entry-697494-0.png`、`ldplayer-entry-697494-1.png`，背景为黑、同一头像周围白弧在不同位置。`ldplayer-user-caption-697494.png` 可见未说完的合成输入字幕位于输入框上方，输入框仍为占位文字，角色与输入框之间未出现弹窗。截图回执 `ldplayer-visual-capture-receipt-697494.json`。

`ldplayer-recheck-697494.json` 的两个新冷启动窗口中，8/8 轮字幕、唯一归档及完整排空，正文及未定位欠载零。进场耗时 6.630、5.747 秒。首声 P50 4.397、P90/P95 和最大 4.771 秒，首声中位数仍未通过，未启动同配置的 30 轮。模型写出 P50 5 毫秒、最大 9 毫秒，但没有真实 HEAD 失败进入补试，实际网关补试收益还没有现场对照。模型请求写出至第一正文 P50 2.109 秒，正文到首 PCM P50 0.709 秒。细分回执 `ldplayer-recheck-stage-profile-697494.json`，隔离 UID 已卸载。另在同一已签包通过 `--audio-reserve-ms` 仅为测试 UID 保存储备参数，保持 A 音色和模型，直接检查实际合成下 240 毫秒是否提早出声。

同签名包真实服务四窗口的储备对照见 `ldplayer-live-reserve-comparison-697494.json`。240 毫秒的两窗 8/8 完整出声和排空，发生一次未定位欠载。首 PCM 到有声帧的 P50 由 803 到 767 毫秒，P90 由 1,137 到 1,168 毫秒；整轮 P50 4.484、最长 7.517 秒，最慢模型阶段 5.501 秒。少量顺序样本不足以归因整体差异，现有储备继续使用。真实模型语音环境已核对清理。主机网关诊断脚本新增可传入温度字段，固定合成对白对比默认 0.7 和 0.35，仅作为诊断，没有修改发布配置。

`gateway-temperature-ab-697494.json` 在同网关、同 DeepSeek、同人物设定和合成对话历史下配对测温度 0.7 与 0.35，各八次回复完成。低温度四对提早、四对变慢，配对中位提早 67 毫秒，最大变慢 392 毫秒。保持 0.7。该主机诊断不代表 Android 可听首声。

另构建同版号的进场试包 `work/android_ani_trial/outputs/20261202-061821-266367/Ani-trial-engine-entry-probe.apk`，SHA-256 `a7caad1841027ccc64aa6eba6b2c0ace0b043e2929cf86aa6312dccb251ac8cd`。437 个 payload 成员解压哈希一致，只将九个 Unity 起动资源外层改为直接存储，原有两个 Ani 资源的策略延用。对照通过同证书、对齐与实际冷启动探针评估，不同于新发布包。

附加引擎资源的 A/B/A 在雷电分别冷启 3、4、3 次，原包合计交互中位 5.773 秒、变体 5.785 秒，引擎就绪中位 3.444、3.478 秒。包体增加 14,184,448 字节。无稳定提速，697494 依旧只把两个 Ani 资源外层直接存储。全部窗口均在角色就绪后撤罩，隔离 UID 已清理。`ldplayer-engine-entry-comparison-697494.json` 保存三批数值。

已用 697494、256 token 及原播放储备发起三窗独立 30 轮复验，使用 2 毫秒音轨末尾取样。固定验收门槛沿用。对附加 3,733 个内容一致的旧生成暂存作同卷硬链接，释放 851,484,672 字节；记录 `linked-identical-generated-final-headroom-697494.json`。还准备检查当前网关是否实际返回缓存命中统计。DeepSeek 官方描述缓存按相同输入前缀匹配，并通过 `usage` 返回命中 token 数。主机测试仅比较合成问答的首次、相同请求及延续历史，代码诊断选项增加 `include_usage`；是否传递以及性能收益待现网关实际响应。[DeepSeek 上下文硬盘缓存](https://api-docs.deepseek.com/zh-cn/guides/kv_cache/)
