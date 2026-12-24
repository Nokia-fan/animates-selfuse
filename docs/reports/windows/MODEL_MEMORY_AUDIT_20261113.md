# 原模型、记忆和多模态来源核对（2026-11-13）

## 后续更正：原版优先与真人连续语音确认

原底部连续麦克风已由用户确认有字幕且自动回复；下文待确认是此前历史状态。识别准确率和自然打断仍不作通过。更深入的提示词/触发核对见 [ORIGINAL_PROMPTS_FLOW_20261113.md](ORIGINAL_PROMPTS_FLOW_20261113.md)：原版优先，但目前缺少服务端 flush 调度与提示词，不能用六轮、日历统计或引导记忆卡推定原版长期记忆规则。自制整理保持替代实现标识，默认关闭，本轮未修改运行配置。

范围：原Windows 1.1.2的恢复C#、WebUI TypeScript和当前独立改造副本。未取得厂商服务器源码/运行配置，未登录厂商账户或抓取其他用户会话。没有把Android 1.7.2当Windows版本证据。

## 原版能追溯到哪里

| 能力 | 客户端证据 | 可确认/不可确认 |
|---|---|---|
| 会话与大模型 | `reverse/02-managed-source/Assembly-CSharp/PipecatSessionService.cs`，CreateSession只提交角色/遥测会话ID，获取token、wsUrl、sessionId | 模型选择隐藏在服务端；这些返回字段没有LLM型号。Pipecat是协议/会话链路线索，不是模型名称。不能据此指定GPT、Gemini、DeepSeek或Grok |
| 记忆与日记生成 | `reverse/03-webui-source/src/shared/api/diary.ts`第1段注释明确：由memorizer在conversation flush后写日记，经animate-server的relay.ts提供 | 该客户端有展示/获取接口，没有找到对应memorizer生成服务实现。memorizer是组件名，不是LLM型号；不能说生成算法完整放在客户端 |
| 日记页面 | 同文件及renderer/diary/useDiary.ts、model.ts、App.tsx | 列表v2、summary、已读read；五种心情、插图URL、相伴/连续天数。summary指列表统计/当前想法摘要接口，不是“让LLM总结对话”的客户端函数 |
| 语音识别 | MicrophoneController.UpdateContinuous、PipecatConversationController.SendUserAudio/Continuous、PipecatFrames | 原音频上传服务端，接收user-transcription；本地有回声消除和采样处理，但这些不等于识别器。没有确证原STT供应商/模型 |
| Whisper字样 | WebUI renderer/subscription/data.ts、App.tsx | 是订阅档位/package名whisper_monthly等。不能当OpenAI Whisper识别器证据 |
| 连续语音 | WindowsUIController.ApplyContinuousVoice；MicrophoneController.UpdateContinuous；PipecatConversationController的user-started/stopped-speaking | 原客户端持续上传音频并等待后端分句/识别事件。绿色麦克风只表明原界面开关，不能证明改造后端已处理 |
| 图片/屏幕 | PipecatFrames.SerializeScreenshotFrame、SerializeCameraFrame；ConversationController.CaptureAndSendScreenshot/Camera | 原端发送JPEG/图片帧及MIME等元数据。未找到客户端视觉语义模型或确证后端视觉型号 |
| 视频通话 | 同相机帧链+音频链 | 可以确认相机画面/音频通道；仅凭这些不能区分后台逐帧视觉、原生音视频大模型或其他组合。完整视频通话不可用不能靠开关掩盖 |
| 语音合成 | 下行PCM帧、bot-tts-text等事件 | 能恢复协议与播放链，不能从PCM可靠反推原TTS模型或角色原音源 |
| 动作/口型 | AIAnimation.Runtime/AnimationGenerationCPP.cs的ACC_LoadModels；原生AnimationCPP/ONNX Runtime/DirectML清单 | 有本地动画推理路径，和聊天/视觉/STT不是同一模型。没有恢复可独立使用的完整模型工程/明文权重，不做供应商猜测 |

在上述Windows WebUI API/日记及会话核心中，没有得到可信的原云模型型号。公开检索也未取得足以证明该安装版本实际后台选型的厂商资料；不拿第三方同名项目或Pipecat通用示例补全结论。继续追溯需要对应版本服务器配置/源码、厂商正式技术资料，或经授权的本账户实际会话配置；本轮没有这些证据。

## 本轮接回的部分

1. 保留原日记窗口和relay路径，数据改读本机SQLite。补齐已读持久化、未读数、最新想法；相伴/连续天数根据本地日记日期计算，明确stats_source=local_diary_dates，不伪称厂商完整活动统计；缺少IANA时区库时回退UTC。插图image_url仍为空，未实现日记配图。
2. 新local_reflection.py是自有实现，不能称恢复了原memorizer。使用当前配置的自有LLM，把本角色当前内存中最近最多6轮已完成对话整理成一篇日记和最多8条候选记忆；不读取既有日记/记忆、图片或录音发给模型。
3. 设置日记/记忆页有手动“整理当前会话”与默认关闭的自动整理；自动间隔默认6轮，用户开启后才额外请求模型。没有额外自动付费实测，本轮全用mock。
4. 生成内容在本机原子保存、角色隔离、同会话内容去重，send_to_api固定false。生成出的“记忆”是模型候选，可能出错，可编辑/删除；不把自动提炼等同事实正确或成熟长期记忆系统。
5. 原有总许可include_local_context和单条send_to_api双开才将保存记录用于后续聊天；自动生成开关不替代发送许可。没有向量检索/语义遗忘合并等完整记忆系统。
6. 提示词页新增记忆提炼、日记生成的实际默认提示词，可启用自定义；这些只用于整理任务，不进入普通聊天。原厂隐藏提示词仍未知。

## 连续语音改造与验证

原桥接只处理PTT，忽略持续PCM。本轮原LocalRuntime每帧核对ContinuousMode、静音、WebSocket对象，只在变化/重连时发自有start/mute/stop事件，沿用原开关。后端20ms分块、300ms预录、默认200ms连续音量触发、800ms停顿自动结束，单段最多15秒；音量阈值/噪声倍率/触发停顿可在原设置API页调。

分句复用真实Windows流式识别、原user-started/stopped-speaking与字幕；UpdateContinuousPill自动关闭改为保留原text窗口，手动关闭仍在。静音/关闭丢弃未提交语音并收尾识别；角色发声期间暂停识别以避免回声。这是半双工首版，不能声称连续模式自然打断、噪声鲁棒性已通过。

实测发现停止后的静音更新覆盖共享RMS，导致有字幕却被误报近静音；修为使用本段不可变音量快照。真实合成音频→原二进制协议→VAD分句→实际微软识别→一次mock回复通过，continuous-smoke.json记录8次临时反馈、最终中文正确；没有真人麦克风/网络模型访问。用户此前确认PTT临时字幕能显示，但不够准确；连续模式真人验收仍待反馈。

48项Python回归通过，包含自动整理默认关闭/开启间隔、JSON失败不保存、同段去重、角色/隐私隔离、原日记read/summary；10项隔离原生契约、11项IL检查及所有方法栈校验通过。真实整链合成测试不替代原绿色麦克风现场验证、界面或生成内容质量验收。

修改入口：work/continuous_voice.py、local_reflection.py、local_store.py、bridge_engine/http/settings.py、native-settings/LocalActivity/LocalRuntime.cs、local-settings.js/local-input.js、patch_window_actions.ps1和测试/文档工具。DLL/WebUI旧版本在interaction-fix-backup-*，数据库使用SQLite在线快照保存在local_data/before-continuous-*，均不打包用户数据。当前仍依赖本地Python/原载荷/自有服务，未产出完整新安装器。
