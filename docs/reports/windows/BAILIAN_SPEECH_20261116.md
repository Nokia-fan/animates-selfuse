# Windows百炼TTS/STT接入与真实验证

2026-11-16（UTC+8）。范围为G:/animates的Windows自用工作副本。用户授权使用其提供的百炼Key接入TTS/STT；本轮两项均接入。没有改Android源码/APK/手机密钥、原安装器、解包基线或厂商账户。原厂服务端未恢复，不把云端语音接入称为离线闭环。

## 当前配置与使用

- TTS来源bailian，qwen3-tts-flash-realtime，系统音色Cherry；北京入口https://dashscope.aliyuncs.com。当前voice为系统音色，未进行音色克隆。后续需录音、创建与目标实时模型兼容的音色，再填写voice ID，不把其他模型的复刻ID通用到此模型。
- STT来源bailian，qwen3-asr-flash，https://dashscope.aliyuncs.com/compatible-mode/v1；中文。沿用原按住说话及连续VAD录音边界，松开/停顿后云端返回最终识别，不是实时上传麦克风的云端流式听写。
- 原“设置→API/语音”两个来源下拉均有百炼，新增“填入百炼 TTS / STT 配置”。预设只填写地址/模型/音色，不复制聊天密钥或自动开启录音；选择需要的功能并保存。现用配置两项均已启用。
- 原stt_local_preview=true保留，本机微软只负责临时字幕，最终发送聊天模型的文本以百炼结果为准。识别失败明确提示，不把临时识别或空文本冒充云端成功。
- 原tts_fallback_windows=true保留；云端失败可沿用微软60秒临时回退，诊断tts_actual_provider区分真实来源。更改模型现在也清除旧回退冷却，避免换模型后仍卡在旧降级状态。本入口当前按模型原速发声，tts_rate必须0，不静默假装滑块有效。
- Key只写本机bridge_config.json中的tts_api_key、stt_api_key；已有私有本机备份同样不交付。public配置仅回显“已配置”布尔，不回显密钥。聊天LLM/Key、记忆日记/分享许可及其他非语音配置逐项比对不变，未导入手机或嵌入代码/交接包。

## 接入依据与实际实现

官方依据：[Qwen-TTS实时WebSocket协议](https://help.aliyun.com/en/model-studio/interactive-process-of-qwen-tts-realtime-synthesis)、[Qwen-ASR音频输入协议](https://help.aliyun.com/zh/model-studio/qwen-asr-api-reference)。北京标准域名使用给定Key已实测成功，因此本轮无需额外猜测业务空间ID。原设置地址仍可改成相应地域/业务空间支持的入口；地域Key不通用，未验证其他地域。

新增work/bailian_speech.py，使用已有aiohttp，无新SDK/依赖/模型下载。TTS通过wss域名/api-ws/v1/realtime?model=…握手，等待session.created/updated，commit模式提交一段文本，接收Base64的24kHz单声道16-bit PCM，确认response.done后结束会话。超时、错误、残缺音频或失败结束均不返回半段结果；取消会关闭连接。只输出固定错误/HTTP状态码，不输出供应商原错误体或带凭据URL。

现有Engine仍按原SpeechBuffer分句；每段建立一个云端实时会话并收齐该段PCM，再交给原预缓冲、节奏发送及Pipecat序列化。云端首包到达、整句合成完成、桥接发送、扬声器播放是不同阶段。本轮没有改成一条跨整轮的持久双向TTS连接，也不能把tts_first_chunk_ms当作云端首包时刻；当前统计的是该段可供Engine使用的完整PCM返回时间。

STT把本段现有PCM封成WAV后以Base64 Data URI交给/chat/completions的input_audio，使用asr_options，不误发到OpenAI的/audio/transcriptions。只发送本段录音，不附聊天历史、图片、日记或记忆。检查完整文本/finish_reason，限制编码输入与响应大小，分块读取响应，拒绝截断结果。

配置校验增加明确的bailian来源：HTTPS（单元测试仅本机HTTP例外）、TTS仅填域名/实时模型/原速、密钥/模型非空、无URL凭据或查询串。原OpenAI/Edge/微软/Azure分支保留。没有改原Unity DLL、动画/口型C++或UI宿主转发协议；保持原角色和NoOp遥测契约。

## 验证：分清供应商、协议和实际客户端

1. **真实供应商固定文本往返**：work/bailian-live-20261116-120658/verification.json。文本“你好，这是语音接口测试。今天天气很好。”；TTS耗时1240ms，输出3680ms、24kHz单声道PCM（RMS2126）；ASR耗时521ms，正确识别固定内容。禁止微软回退，确认是真实百炼。固定测试WAV仅存在该G盘目录，不含用户录音。
2. **真实供应商＋原桥接协议**：work/bailian-protocol-20261116-121058/verification.json。独立数据库，固定合成录音经原ptt.start/stop或local.continuous.start/VAD→真实百炼ASR→固定本机测试回复→真实百炼TTS→原PCM二进制帧。PTT识别667ms、TTS764ms，接收23帧107520字节；连续模式识别611ms、TTS711ms，接收21帧99840字节；均audio_sent、实际provider=bailian，禁用微软回退。这里LLM是固定测试回复，不能用其首音频769/713ms冒充真实LLM端到端延迟。
3. **实际Windows客户端**：重启连接完成后，经现有本机console/chat提交一条明确标注“接口测试、不需要记忆”的固定测试请求，进入正式对话档案，不伪装成用户事实。work/native_runtime/bailian-native-20261116.json：现有deepseek-v4.1-flash首字2684ms，LLM完成2685ms，TTS881ms，首音频发送3566ms，音频长2160ms，发送完成5358ms，audio_sent、tts_actual_provider=bailian。未触发记忆请求。证明实际客户端连接链发出了百炼音频；没有人工听感、真人麦克风或口型画面验收。
4. **回归**：119项完整Python回归112.085秒通过；之后增加异常结束结构保护，最终6项百炼相关回归1.187秒通过。覆盖PCM帧拼接、会话结束/取消关闭、HTTP错误和正文不泄漏、ASR分块JSON/截断拒绝、密钥公示脱敏、配置校验与更换模型退出临时回退。JS语法、既有6项DOM/宿主模拟通过；没有把DOM当原设置窗口可视验收。
5. **正式部署只读核对**：work/native_runtime/bailian-deployed-20261116.json，12:15:01，桥接10588/18081/诊断6，1个原客户端连接；本机公开配置两项bailian且启用、密钥仅“已配置”；源/部署JS相同，缓存6cc7d4287e7a，非语音配置未变。启动client-20261116-121354.log；最新真实测试见上条。

以上本轮真实百炼请求共4次TTS、3次ASR，另1次既有聊天LLM；未进行音色创建、训练、压力测试、购买或充值。用量按账号服务计费，本轮没有取得完整账单，不能据延迟或字节数猜测成本/免费额度。

## 文件、交接与未验证

主要入口：work/bailian_speech.py、bridge_engine.py、bridge_settings.py、native-settings/local-settings.js、client_features.json。验证工具：test_bailian_speech.py、verify_bailian_live.py、verify_bailian_protocol.py、verify_bailian_deployment.py、verify_bailian_native.py；后者会提交正式固定测试轮次，交接时不要当只读工具反复运行。供应商测试工具也会产生API用量，不自动重跑。

修改前备份work/bailian-backup-20261116-120425；保留原代码、源/部署页面和私有原配置，绝不打包。回退先work/stop_mod.ps1，恢复对应代码/页面及原语音选项（previous-voice-settings.json），不要覆盖后来修改的LLM设置或用户DB，再work/start_mod.ps1。此前微软路径仍保留。

原DLL哈希未变：Animates.LocalWindows.dll a94ede3772bf814639ea5d096e3bf3f493f2d3924ad0761d52db25270e2a1ef7；Assembly-CSharp.dll 18bb1e2b48b1a1f51ba50871f0c03a264ea4beb322f72ea28bd2bb81574f08e5。

原设置布局/用户实际听感、嘈杂真人麦克风准确率、全双工/AEC、云端实时临时识别、长时稳定性、多地域/其他百炼模型、自定义音色兼容/克隆、语气情绪指令映射仍未验或未做。Android独立语音入口尚未在本轮接入百炼，不将Windows成功套到手机。没有因为接口成功而将这些缺口标记完成。

AGENTS状态、HANDOFF、CHANGELOG、本报告、功能清单和副本docs同步；outputs/20261116/bailian-speech提供明确白名单的增量源码/页面/文档ZIP，依赖既有自用副本、Python环境、WebView2，不是完整安装器。包内不含配置/密钥、私有DB/对话、用户录音或原日志；仅固定测试和安全验证元数据。文档源/副本/ZIP逐字节核对，manifest排除自身，ZIP SHA另附，历史交付不覆盖。所有新增测试/缓存/临时/备份在G盘。
