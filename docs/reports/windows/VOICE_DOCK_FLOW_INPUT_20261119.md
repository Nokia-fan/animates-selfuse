# Windows 原麦克风、语音续接和输入保护实测

2026-11-19，UTC+8。适用 `G:\animates\work\mod_workspace` 当前 Windows 副本；不适用 Android。补充并取代本日早期窗口及11-16麦克风定位文档中的当前部署结论，历史证据保留。

## 已部署行为与原链路来源

- 字幕开关挂在原 `MicModeCanvas`，与原麦克风同Canvas，右偏44逻辑像素。沿用原Unity Button/Image，不再使用独立折叠OS窗；原麦克风静音按钮不改。字幕展开/收起与连续语音开关分离，隐藏不取消识别/回复，不丢草稿。点击区域/跨DPI仍需真人验收。
- 展开调用原 `ShowInputWindow`，临时绕开旧 `inputUserPosLogical`，不删除原保存字段。输入窗按原角色窗中心与屏幕工作区定位：下方12逻辑像素优先，空间不足可转上方，最终夹在工作区内。每150ms角色跟随，用户原window-drag会暂停本次跟随；普通PTT/文字输入也沿用该定位。它是基于原窗口字段/回调的本机适配，不声称与原算法逐字等价。
- 原右键HTML/宿主resize链中加入四项：收起人物（托盘）、缩小、放大、游戏输入保护。复用原角色缩放回调及PlayerPrefs，收起继续使用早期已修好的原托盘隐藏/恢复，不用普通最小化留下标题条。
- 原 `GlobalHotkeys.OnHotkeyFired` 可能在后台唤起输入；原 `HandlePTTInput/HandleShowAreaInput` 还存在每帧轮询。因此两条途径都增加默认开启的本机保护，外部应用前台不激活桌宠，已经开始的按键仍能释放/结束。原OS钩子仍传给CallNextHookEx，不吞键、不注入/重映射手柄。关闭首层菜单保护可恢复旧后台快捷键。继承早期NOACTIVATE、无模拟Alt/AttachThreadInput升级、全屏让位和被动Unity导航禁用。真实外接手柄干扰是否完全消除尚未验收。

这些来源均为当前本机代码与原IL观察，不是官网规格承诺。原 NoOpPerformanceTracer 运行契约、角色/换装/记忆/日记及隐私门控不改。

## 连续语音识别/取消修正

`continuous_voice.py` 在已排队/回复忙时不再让环境音重新触发PTT取消当前LLM；保留主动接话让出例外及播放期间识别门控。静音只停止新采集，不取消已采集的识别与回复；明确停止模式仍取消。`bridge_engine.py` 的微软临时字幕回调仅在录音期有效，最终百炼ASR不再等待预览进程清理，finally仍收尾资源。

更新重启保留原静音状态：辅助DLL读取工作目录中五分钟内的一次性 `preserve-mic-mute.once` 标记，消费后删除，无全局任务。最后部署时连续模式开、静音开；测试未擅自开启用户麦克风。

目前仍是半双工，最终云端识别在自然停顿后上传，微软临时预览准确率不等于百炼最终准确率。本轮固定音频识别正确，不代表真实麦克风、噪声、口音全部正常。

## 句间连贯性与尾音

保留原hybrid融合分句、6字符尾部预读、UTF-8字节预算、1200ms已备音频目标和900ms最多等待。新增：

|设置|当前默认|范围/用途|
|---|---:|---|
|tts_prefetch|2|1–2，有界并行TTS预备，原文本/情绪顺序发送|
|tts_coalesce_wait_ms|80|0–400，同语气短文本最多合并32字；legacy强制0|
|tts_tail_stretch_ms|120|0–200，0关闭，仅在等待未完续句时尝试延展|

原客户端“API / 语音”已提供三个数值项；推荐按钮填入2/80/120，原分句回退按钮填1/0/0并恢复legacy、reserve0/450ms固定缓冲。私有配置未重写，未指定字段使用新默认，已有显式配置优先。

`speech_prefetch.py` 最多两次合成并行，保持文本/情绪顺序，错误/取消回收任务；不增加LLM调用，但同一时刻可能有两个语音请求。`speech_tail.py` 为无新依赖的短WSOLA：对稳定有声末尾约200ms做波形对齐重叠，尽量保持音高；静音、DC、噪声、周期性不足或过长尾静音则不处理。只在播放末400ms以内、后段PCM未就绪、合成未结束且当前不是完整句末标点时尝试，最多延长设定毫秒，不补词、不改变整句速度。它不能预测“天气”尚未生成的“气”，也不能把数秒断档伪装成自然连读；极短尾音/不稳定辅音跳过属于预期。CPU处理在后台线程，真实固定音频一次120ms延展计算约69ms；另一次拒绝不稳定波形计算7ms。真人自然度尚未验收，觉得拖尾可直接设0。

当前百炼WebSocket虽然分块返回，但桥接仍等单句完整PCM再发原客户端；新增供应商session ready/first PCM/done/finished/return计时只是观察，并未完成首PCM直接播放。不能把此更新称真正的音频全链低延迟流。

## 实际结果与失败

计时“首音”为发送到原音频协议，不等于扬声器已播放；模型计时从提交识别文本开始，不含录音/识别。

|证据|结果|范围|
|---|---|---|
|`work/voice-dock-check-20261119-201850/results.json`|17项通过|当前Unity对象Button.onClick、原HTML数值ack、Win32尺寸；含四菜单、真实缩放/隐藏、三轮开合、角色+60px输入同移；非真人鼠标|
|`native_runtime/voice-dock-dom.json`|14项通过|合成DOM/宿主消息，非屏幕像素验收|
|game-input-contract指针|15项通过|托管隔离契约，含后台拒绝/录音释放/轮询收尾；非真实游戏|
|voice-ui-contract / desktop-contract|15 / 6项通过|活动/原窗口策略隔离契约；主动取消另3项通过|
|voice-flow-unit指针|36项通过|continuous10、prefetch/tail11、buffer9、百炼进程内协议6；无真实API|
|voice-dock-il-delta.json|5473方法比较，仅3处改变|相对本轮前，原PTT/区域轮询/全局回调；此前4处桌面修正保留|
|`work/voice-wire-20261119-202042/results.json`|8项通过|固定PCM+模拟服务，采集后静音不取消；非真实供应商|
|`work/voice-wire-20261119-202207/results.json`|8项通过|固定合成“你好”PCM经原WS处理器→真实百炼ASR→真实DeepSeek→真实百炼TTS，模式未关且自动回复；隔离无Store/档案|
|`work/voice-reply-20261119-195046/results.json`|早期原客户端真实百炼发送通过|阶段一，不能覆盖最终失败|
|`work/voice-reply-20261119-202245/results.json`|最终云端provider断言失败，微软PCM已发送|原客户端正文成功，百炼TTS超时，必须保留失败|

单元第一次聚合因测试把Session.audio设成bytes而非bytearray失败，改测试fixture后36项通过，未为此修改产品。原生201228轮“尺寸恢复”0.5s误断言失败，改等原异步resize至最多6s后17项通过，失败记录保留。旧16项独立麦克风DOM断言已不适用于本版，不拿旧通过替代新按钮检查。

真实隔离全链：ASR6491ms，LLM首字2476ms，首句凑齐3518ms，TTS5852ms，识别提交后首音9372ms，全部发送10989ms；固定录音回放全过程21434ms，8项检查通过。测试没有采用户麦克风，不以此判断真人识别率。

最终原客户端固定标记测试只向现有档案写一条明确的接口测试（无需记忆），不录音：DeepSeek首字3015ms，百炼约30秒超时后按既有配置转微软，TTS阶段31083ms，首音34160ms，结束36358ms。原配置DeepSeek和语音供应商未切换；这是TTS云端不稳定的真实缺口，不能说全部正常。超时发生在收到供应商首PCM之前，单此观测不足区分网络、排队或供应商内部原因。

两次固定独立基准 `work/latency-check-20261119-193700/results.json`：ASR4383–10125ms、LLM首字3536–3826ms、TTS6239–9763ms、文本提交后首音10348–13301ms；预缓冲等待均0。连接观测约1.075–4.464s，DNS1–137ms，但不能从HTTP计时完全拆出服务端计算。固定百炼协议阶段样本 `tts-timing-20261119-194046.json`：ready3102、firstPCM5924、done9287、finished9798、return11400ms，音频2400ms，说明单句收齐/结束握手也影响首音，不能只归咎LLM。

### 固定节奏语音实验

`work/speech-naturalness-20261119-201202/` 使用模拟LLM每180ms输出节奏及真实百炼，实验中关闭微软回退并核实provider；只记录PCM发送节奏，不代表原扬声器听感。

|试验|首音ms|发送断档ms|全部发送ms|
|---|---:|---:|---:|
|串行1/0/0|9549|5153|19642|
|两段预备2/0/120|12408|未测得|17124|
|整句合并2/200/120|15128|未测得|19942|

预备减少了该次中途断档，但首音更慢；各次云端波动及部分并行测试影响，非受控统计，不能承诺普遍更快。整句等待更长，因此最终采用更短80ms、32字上限；此默认组合单独经本地回归/最终真实链检查，非上表相同参数重复验收。该轮尾音保护跳过不稳定波形；早期 `speech-naturalness-20261119-200838` 尾音120ms配对样本可试听，但该早期实验未禁回退/未记录provider，不能用作纯百炼A/B。两轮固定合成WAV保留，不含用户录音。

## 文件、构建与恢复

源文件：`work/native-settings/LocalVoiceDock.cs`新增，LocalDesktop/LocalWindowActions/LocalActivity/LocalRuntime更新，LocalWardrobe随编译保留。local-input.js替换旧OS小窗，local-context.js新增，local-settings.js增加参数；部署同名JS及input/context-menu/settings三HTML缓存标记同步。`compile_runtime_depth.ps1` 使用PS5与G盘临时目录编译6源文件；`patch_voice_dock.ps1` 需要现有dnlib，幂等检查/注入3处输入保护。

桥接：continuous_voice.py、bridge_engine.py、bridge_settings.py、bailian_speech.py；新增speech_prefetch.py、speech_tail.py。bailian_speech只补无正文计时，不改供应商协议。client_features.json已更新当前范围；未声称视觉/QQ/联网搜索/电脑控制等未验功能完成。

部署SHA-256（两DLL成对）：

```
Assembly-CSharp.dll     c3a1ed6cdb73a9997ce1a3ed39a67ee236b18d5de4ae9b66fee3ebbffff1c4dd
Animates.LocalWindows.dll 3f3b60aa06e28a27063595d38a1bea181b8336f1720ca99891fd10254d796f7f
```

最终启动日志标识 `client-20261119-201747.log`；部署安全摘要 `work/native_runtime/voice-dock-deployment.json`，当时1客户端、DeepSeek、连续模式开且静音开，不把PID当永久状态。运行仍使用 `work/stop_mod.ps1` / `work/start_mod.ps1 -ClientTimeoutSeconds 100`。构建前停止已核身份客户端，执行Windows PowerShell5的compile_runtime_depth.ps1后patch_voice_dock.ps1；检查用verify_voice_dock_il.ps1及patch的InspectOnly，避免把旧仅4处改变的历史IL断言用于新版。

可恢复备份：`work/voice-dock-backup-20261119-192746/` 为本轮前，嵌套work保留源/JS/HTML/两DLL；根文档和功能清单也保存其中。阶段二 `work/voice-flow-backup-20261119-200219/` 仅用于回到阶段一，不当本轮前完整备份。首备份中bailian_speech.py为移除计时后的原版；instrumented-first-copy文件不当原版使用。回滚先停服务，同时还原两个DLL、受影响源码/部署JS/HTML/编译脚本和文档，私有配置不覆盖。只还原单个DLL会破坏引用契约。

新增验证/打包脚本与当前证据均在G盘。环境使用现有bridge_env，不下载依赖；TEMP/TMP/PIP_CACHE_DIR均定向work/download_tmp/download_cache。原安装器/解包基线、角色资源、Android、Key、账户/连接器配置、用户档案与记忆/日记发送许可未改。

## 交付与未验

`work/package_voice_dock.py` 在 `outputs/20261119/voice-dock/时间戳/` 生成allowlist增量ZIP和delivery.json，不覆盖旧包；含配套两DLL、必要源码/JS/HTML、测试、安全JSON及docs根三文档/本专题。逐项SHA-256清单排除自身，ZIP另附哈希；比对源/副本/ZIP文档一致，检查ZIP结构与配置Key字符串。排除私有配置、DB、原始日志、用户录音。不是独立安装器，需要匹配的现有Windows资源、Python环境、WebView2和本机组件。

仍未验/未完成：真人点击与跨DPI多屏、实际游戏/手柄，真实语音准确率/音质自然度、全双工、供应商首PCM直接播放、百炼长时稳定性。尾音120ms不能修复30秒超时；下一步优先处理TTS供应商等待/首PCM链而非盲目增加统一延迟，保持用户选定DeepSeek。未来改变回退/重试/供应商应独立记录实际结果。
