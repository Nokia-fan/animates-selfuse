# Windows原链路主动接话实现与验证

后续真实运行与修复：[部署后调试报告](FOLLOWUP_DEBUG_20261114.md)。本报告保留初次交付时点；当前已验证真实主动回复进入原Unity音频推理，并修复取消/状态遗漏及背景切换越界。

日期：2026-11-14。当前桌面主动接话实现依据；原设计来源仍见[Windows设计追踪](WINDOWS_PROACTIVE_DESIGN_20261114.md)。本轮不改Android，不覆盖原安装器、解包基线或历史发布包。

## 实现范围和原版来源

复用原typing.start/stop活动上报、语音WebSocket、response.start/done、二进制音频、bot-tts-text/bot-transcription与effect.start。客户端继续用原字幕、语音推理、角色动作与情绪呈现。原MakeSureCharacterInterrupted负责停止原音频推理/播放，新辅助DLL在Unity主线程按响应ID调用它。

原服务端Turn Manager/follow-up chain只找到客户端注释和接收契约，没有恢复算法、间隔或提示词。本轮的安静等待、限次和接话指令均为自用替代实现，不标为原厂方案。没有新增Windows Toast、退出后推送、离线问候或通用自主思考功能。

## 使用方式与费用边界

使用原启动入口work/start_mod.ps1，角色右键→设置→API / 语音，勾选“启用主动接话”，保存配置。默认关闭；本轮部署后仍关闭，没有自动开启持续模型调用。默认安静等待30秒，可设10–3600秒；每轮用户对话最多尝试1次，可设1–3次。运行状态中可看armed/attempts/typing/running。

只有一轮真实用户输入成功完成，且音频播放结束后，才开始等待。新连接/重连/启动不主动问候；断开后不补发。每次成功用户回复重置次数；主动回复不重置、不制造用户轮次。失败、取消和模型选择不接话都消耗一次，避免自动重试导致连续费用。手动停止和清空该角色记忆会停止当前链。

接话会把该会话的已有上下文发送给当前自有模型，产生额外费用；每次仍受配置的输入UTF-8字节预算和输出max_tokens限制，不声称是精确计费Token限额。接话禁用记忆工具声明/工具续答，不递归触发后台整理。日记/记忆总许可与单条许可、摘要逐版本批准继续生效；不主动取新图片、截图或摄像头，也不调用QQ/Telegram。

## 不打断用户的处理

- 所有在线桌面会话的打字、PTT录音、连续语音候选/活动、识别任务、待处理用户输入、正常回复和音频未播完，都阻止新的接话。
- typing.stop后重新等待；新用户提交优先取消接话，再排队正常回复。生成、分句、合成、预缓冲和每个音频包发送前均检查活动代次；取消时回收生产、合成、发送任务。
- GetLastInputInfo只取Windows最后输入的时间，不读取按键内容、窗口、文本或屏幕；在其他软件打字/移动鼠标时也等待。取不到空闲时间时暂停接话。调度每250ms检查，不能保证零毫秒取消。
- 已经开始的主动音频发送local.followup.cancel及其响应ID；辅助DLL在主线程仅在currentSpeakingId匹配时调用原中断方法。延迟取消消息不会打断新的用户回复。
- 连续语音仅在主动音频期间允许VAD探测以取消接话，普通回复仍保留原半双工保护。没有新增经过验收的声学回声消除，扬声器回声可能触发取消；麦克风质量、真人全双工和自然打断听感未验收。原输入事件丢失时保持暂停，属于保守处理。

## 会话与存档

主动请求没有伪造user消息；模型可输出[[SKIP]]选择不接话，标记在流式分片阶段拦截，不进入字幕/TTS。失败不向角色字幕播报上游错误，诊断状态仍记录失败。

成功接话在当前Session中只追加assistant消息；持久存档事务性追加到最近的原用户轮次assistant正文，必须匹配原轮次ID。用户轮次计数不增加，避免驱动额外按轮机制。已经被整理的旧轮次追加后，不自动重跑旧摘要/日记；相关增量回补仍是缺口。

## 实际验证

| 验证 | 结果及边界 |
|---|---|
| 完整Python回归 | 100项通过，127.979秒，work/native_runtime/tests-followup-release-20261114.log。含13项新增主动接话测试，其他为既有对话/语音/连接器/记忆等回归；模拟模型/PCM及本机假HTTP不等于真人体验 |
| 取消与节流 | 覆盖打字、PTT、连续语音、识别、系统输入、跨会话阻塞；生成/合成/播放取消；失败/跳过限次、关停/重连不自启、用户新输入抢先和次数重置 |
| 原生辅助DLL | PS5实际编译部署；隔离反射契约3项通过：匹配取消、不相关响应不动、过期取消不影响新用户回复。不是原角色扬声器实测 |
| JavaScript | node --check通过；源JS与部署JS一致，原settings HTML缓存版本263fbf2771cd。没有重新打开可视设置页面逐控件验收 |
| 真实网关模型 | 用户通知已提供Token后，仅从本机读取、不回显。2个有界请求，固定隔离测试对话，无用户历史/日记/记忆上传，无密钥落入临时配置 |
| 真实普通回复 | deepseek-v4.1-flash：模型首流片段2745ms、可读正文3757ms、首句就绪4041ms、首句Windows TTS569ms、首音频发出4613ms；模型读完4043ms，音频5470ms，全部发出9746ms，55个二进制音频包、1个字幕段 |
| 真实主动请求 | 2668ms返回[[SKIP]]，按设计不出字幕/音频；次数1，存档用户轮次仍1。真实模型选择接话并实际出声仍待验收，主动音频下行仅模拟覆盖 |
| 部署运行 | 身份校验停止旧实例、编译辅助DLL、刷新原设置资源、启动成功。client-20261114-204818.log；18081/诊断6，两次健康采样均1个客户端；开关false，未armed/未运行，Windows空闲时间API可用 |

本次约4.6秒首音频主要包含模型等待及正文/分句就绪，首句TTS自身约0.57秒；全部音频发送约9.7秒含约5.47秒语音时长，不能把它全部归因于模型慢或TTS慢。仅一次固定短句，不代表长期延迟、TPS或扬声器实际播放时间。没有查询价格或假定余额，不从这些时间推断费用。

## 产物、入口与回退

新增work/followup.py、work/test_followup.py、work/verify_followup_live.py、work/verify_followup_native.ps1；修改bridge_engine/http/settings、continuous_voice、conversation_archive、native-settings/LocalActivity.cs、local-settings.js、client_features.json；部署WebUI/local-settings JS和settings/index.html及Animates_Data/Managed/Animates.LocalWindows.dll。无新依赖或模型下载，临时数据在G盘work/download_tmp。

辅助DLL SHA-256：af2f55748dcbff48dfc820ce17e90386d3ef5fbe3ccab62b4095ccb6e74ef960。辅助DLL使用Windows PowerShell5执行work/compile_runtime_depth.ps1构建，未重补Assembly-CSharp或更改遥测NoOp契约。

备份work/followup-backup-20261114-203116，含修改前源码/辅助DLL/构建脚本、部署JS/设置HTML及功能清单。回退先用work/stop_mod.ps1按身份停止，再恢复配套源码、DLL与WebUI，保持主动开关关闭，最后start_mod.ps1；本轮未实际执行回退。用户配置、数据库和私有日志不进入交付包。

本次新包仅是配套文档ZIP及安全验证摘要，位于outputs/20261114/followup下的时间戳目录，不是新完整客户端安装包。docs包含AGENTS/HANDOFF/CHANGELOG、本报告及必要设计来源；包内文档逐字节校验，校验清单排除自身，ZIP另记SHA-256，历史包不覆盖。

下一步：开启后真人验证原角色主动发声、字幕、鼠标/打字/麦克风中断；核对回声误取消和持续使用时延。原厂隐藏提示词、系统通知、真实视觉/完整视频、搜索、电脑控制、QQ/Telegram平台验收与跨机独立安装等原有缺口不因本轮而消失。
