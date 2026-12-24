# Windows 流式音频与识别延迟修正

2026-11-19 UTC+8；当前 Windows 副本 `G:\animates\work\mod_workspace`。用户确认上一版语音更流畅，本轮继续处理识别/首次回复等待。承接 VOICE_DOCK_FLOW_INPUT_20261119.md，原角色/托盘/输入保护/字幕按钮不重改；Android不适用。

## 查到的实际阻塞

客户端与本地桥接已有原WebSocket，模型请求已使用HTTP SSE流；模型HTTP流不要求改成WebSocket才能增量读。问题在于旧桥接把每句TTS的所有 `response.audio.delta` 收齐，再等 `response.done`、`session.finished`及关闭，才交给原客户端。最终语音识别也在停顿后才整段HTTP上传，微软临时字幕不是实时云端识别。

更新前当前服务安全快照在 `work/stream-pipeline-backup-20261119-203941/baseline.json`，两条既有完成会话仅输出计时/字数，不抄原文：

|阶段|会话A ms|会话B ms|
|---|---:|---:|
|模型首字|3323|3665|
|模型全部正文|3670|3679|
|供应商首PCM|6555|7920|
|桥接首音发送|14263|17905|
|首次播放预缓冲等待|0|0|

这两次主要等待在模型正文之后的语音路径，不能全归DeepSeek，也不是预缓冲人为多等十秒。网络/服务端分块生成和结束流程仍混在供应商总耗时中；没有供应商服务端追踪，不能把总耗时标成纯模型计算。

## 已实施

1. `bailian_speech.py` 支持异步PCM sink：每个有效偶数字节增量到达即送下游，不等完整句。结束于response.done，发送session.finish释放资源，WebSocket关闭最多等0.5s；原整句API仍保留。首PCM前默认12秒超时，完整单句120秒音频上限保留。网络接收超时与下游播放背压分开，避免长句仅因播放超过请求时长被取消。
2. `speech_stream.py` 新增有界两句预备→每句PCM流→原发送任务。保持文本/情绪顺序，100ms左右包转发，每句末400ms暂留以保留短尾音处理；取消/失败回收任务。首句仍受既有1200ms储备/900ms最大等待约束。这里没有每句再等一次900ms。短于400ms的句子要收齐后发属边界情况。
3. 在LLM读取期间并行准备首句TTS连接，取得首句后立即提交；后续句仍使用最多两请求预备，不声称全轮只用一个供应商WS。每轮结束/取消关闭预备连接，无常驻TTS连接池。
4. `bailian_live_stt.py` 新增百炼 `qwen3-asr-flash-realtime`：录音期间以100ms PCM块上传，原本地VAD决定句末后commit；云端text+stash作为预览，只有completed最终文本提交LLM一次。用有状态线性重采样变16kHz单声道，跨任意包边界保持相位，不写磁盘录音。实时接口失败可回退原配置的整段ASR模型，单独保留原stt_model。
5. 连续语音明确开启且未静音时，预备一条ASR连接；每次成功回复后也可为下一句预备一次。最多保留20秒，不循环续租，不上传音频；静音/停止/断线立即回收，Key/地址/模型/语言变更不复用旧连接。下一次录音消费预备连接；若无可用连接则正常建连。手动PTT不在后台持续预录。模型/外部连接器/记忆日记许可保持。
6. 原设置“API / 语音”新增音频块即时发送开关、首PCM超时3–30秒、实时识别开关与独立实时识别模型。关闭音频块即时发送恢复完整句路径；关闭实时识别恢复原整段ASR。旧尾音/短句合并/并行预备参数保留。运行状态增加供应商首PCM/首句完成/流式实际使用，识别诊断增加实时/回退与阶段计时。不回显密钥。

默认 `tts_stream_audio=true`、`tts_first_audio_timeout=12`、`stt_realtime=true`、`stt_realtime_model=qwen3-asr-flash-realtime`；现有私有配置未重写，未指定字段继承默认。DeepSeek主模型未切换。

流式已输出部分PCM后发生错误时，不从头用微软重读同句，以免重复；明确报告中断。只有首块输出前失败才按已有许可回退微软并短暂熔断60秒。新增逐请求actual_provider标记，避免并行请求因共享熔断时间误报来源。现有无音频遗失/重排及取消路径经测试，不表示所有网络错误均已消失。

## 实测与限制

所有“首音”均为桥接向原PCM协议发送，不等同扬声器听到；模型计时不含录音/识别。所有真实录音测试素材为既有固定合成“你好”，无用户麦克风采集。

### 本地检查

`work/native_runtime/stream-unit-path.txt` 指向最终47项通过结果：新增流式模块11项、continuous10、prefetch/tail11、buffer9、百炼协议6。包括供应商故意不发done时原PCM已到、逐字节PCM不丢不重、部分输出失败不重读微软、首块前失败可回退、取消关闭WS、TTS先于模型正文建连、ASR开口前预备不上传/静音关闭、预览不提交/最终只提交一次、包边界重采样一致、失败转原ASR与配置校验。均为隔离/本地协议，不代表真人听感。

JS `node --check`通过；源JS与部署JS字节一致，原settings/index.html缓存标记与新JS SHA一致。本轮未改原生DLL，不为桥接改动重跑角色/换装/窗口全套；上一轮17项原生窗口是该轮记录。

构建中首次插入warm方法时误将原note_activity的跨会话让出循环留在同步方法尾，语法检查失败；已归回原async方法，后续47项通过，失败候选未部署。脚本工作目录首次命令路径误写也未运行测试；不将这些命令称通过。

### 真实服务固定句试验

`work/stream-latency-20261119-204542/results.json`：

|项目|旧完整句|增量音频，尚未提前建TTS连接|
|---|---:|---:|
|结束录音后ASR ms|8551|4273|
|LLM首字 ms|3538|4417|
|文本提交后首音 ms|13839|12792|
|供应商首句完成 ms|旧路径未单独记录|15648|

增量首音早于完整句结束2856ms，证明管线不再等整句；这不是受控速度统计。两次云端波动、语音播放长度不同，不用作固定提速比例。

加入TTS提前建连后的 `work/stream-latency-20261119-204814/results.json`：固定句真实ASR/DeepSeek/百炼均通过。LLM首字5052ms、供应商首PCM6760ms、桥接首音7819ms、供应商首句完成9428ms；预缓冲659ms，首句返回9945ms，全部发送10330ms。TTS连接在LLM等待期间完成（connected3367、ready3902ms，均相对连接准备起点），隐藏了部分串行开销。

同次ASR却更慢：连接5514ms、created6747ms、ready7296ms，结束录音后最终文本还等7570ms。此时固定录音只约3秒，握手未能在说完前完成；说明单靠“边上传”不能消除冷连接，不能承诺识别都更快。后续才加入连续开启/回复后的20秒一次性ASR预备，相关生命周期及复用有本地契约；真人长时间闲置后的冷启仍待验。

### 最终当前原客户端

`work/stream-native-20261119-205357/results.json`，一次明确标记接口测试写入原客户端档案，无录音：

- DeepSeek首字4476ms，正文4480ms完成；保留用户主模型。
- TTS准备连接2253ms、ready2781ms，在模型正文前已就绪。
- 供应商首PCM7364ms，桥接首PCM可用7396ms；首音8306ms，预缓冲910ms。
- 供应商首句完整15544ms、返回16053ms；原客户端首音早7238ms发出，实际provider=bailian，整轮完成16178ms。
- **仍有3次发送侧断档，合计5048ms，最大4261ms**，17字/3120ms语音。数据到达过程不连续，整句收齐旧策略会掩盖这种等待但首音更晚；增量放行后更早发声但不能凭120ms尾音补几秒缺口。不能只展示首音提早而宣称流畅度全部通过。

`work/stream-wire-20261119-205438/results.json`：固定PCM经实际原WS处理器、连续模式、真实实时ASR→DeepSeek→PCM回到连接，8项通过，实时ASR=true、预备连接已消费、模式未关、不需关麦触发。ASR结束后7125ms；该轮DeepSeek首字7336ms，TTS前置连接失败后沿既有许可用微软，首音8231ms。此测试验证实时识别/WS/自动回复链，**不能当最终百炼TTS通过**。保留actual_provider=windows，不用“real”标签冒充全部供应商成功。

桥接/原客户端已通过原start_mod重启，启动日志 `client-20261119-205240.log`，保留连续模式静音状态。日志原文不打包；运行PID只作当时诊断，不作永久身份。

## 网络与模型的结论

识别包括本地800ms停顿判定、连接/会话配置、上传及服务最终转录；云端预览仅录音中展示，最终以completed为准。此次连接本身曾耗5.5秒，另有服务等待，不能全归ASR模型，也未得到独立供应商计算耗时。预备连接仅在开关允许且20秒窗口内有帮助，超过窗口照常冷连接。

文本生成仍是流式，当前样本首字约3.5–7.3秒，后续正文大多很快完成；正文读完与语音播放完全结束是不同指标。音频首块与后续供应商音频存在波动，首PCM前等待、音频分块断档仍是主要缺口之一。桥接现在已经解除整句/结束等待，但没有承诺网络/供应商稳定或首字瞬间响应。没有擅自切聊天模型或更换音色来掩盖问题。

下一步若继续优化，应按用户实际网络对TTS供应商首PCM和分块到达做重复采样，再比较更快音色/供应商或更长缓冲的取舍；不能直接把实时发送、长缓冲、低延迟和绝无断档同时标通过。真人麦克风准确率、最终自然度、极端长句/长时运行、全双工仍未验收。

## 来源、文件与恢复

官方协议核对：[百炼TTS交互](https://help.aliyun.com/en/model-studio/interactive-process-of-qwen-tts-realtime-synthesis)、[ASR客户端事件](https://help.aliyun.com/en/model-studio/qwen-asr-realtime-client-events)、[ASR服务端事件](https://help.aliyun.com/en/model-studio/qwen-asr-realtime-server-events)。实现使用音频增量/commit/final事件，不将临时预览作为最终转录。页面参数与示例若有出入，以本轮真实服务与请求结果为证，不复制示例中的固定sleep。

备份 `work/stream-pipeline-backup-20261119-203941`：本轮前桥接四文件、源/部署设置JS与HTML、根三文档、功能清单、基准JSON；verify_continuous_wire.py修改前也追加备份。新增源码speech_stream.py、bailian_live_stt.py及测试工具不在旧备份，可保留但旧入口不使用。

修改bridge_engine.py、bailian_speech.py、bridge_settings.py、continuous_voice.py、native-settings/local-settings.js及部署副本/settings/index.html；新增test_stream_pipeline.py、run_stream_pipeline_units.py、verify_stream_latency.py、verify_stream_native.py、verify_stream_wire.py。旧verify_continuous_wire.py的mock显式关闭实时ASR，避免mock模式意外调用真供应商。新增文档/增量打包脚本另见本轮HANDOFF。

原生配套DLL保持c3a1ed6c…/3f3b60aa…，不与旧单DLL混用。无新依赖/下载，缓存/临时文件均G盘。私有Key仅原配置，未嵌入源码/文档/包；原资源、Android及用户档案不覆盖，固定原客户端测试记录为唯一主动写入的一条标记测试。

恢复可在原设置关闭两个新开关；完整回滚先work/stop_mod.ps1，按本备份还原桥接、源/部署JS/HTML、文档/清单，再work/start_mod.ps1，不覆盖bridge_config.json。增量包需要现有资源/Python/WebView2，非独立安装器；包不包含私有配置/DB/用户录音/原始日志。
