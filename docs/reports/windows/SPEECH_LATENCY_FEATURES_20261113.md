# 语音、响应速度、动作与功能复现核对

日期：2026-11-13；Windows 1.1.2 改造副本。当前依据替代旧文档中的“连续语音未确认”等阶段表述。没有新增付费模型请求或购买服务。用户允许提示词缺失不强求，记忆不再苛求原版机制；本轮以语音准确性、首响、动作真实性与客户端范围为主。

## 实际耗时与边界

重载前 `/health` 的 recent_turns 中三次成功完成的现场对话（不是本轮制造的测试）如下，原始脱敏元数据在 latency-before.json：

| 样本 | 模型首字 | 首段音频发出 | 模型流读取完 | 全部音频发出 |
|---|---:|---:|---:|---:|
| e4532304bc75 | 4189 ms | 8053 ms | 5475 ms | 22961 ms |
| b34b452d2b2b | 4178 ms | 11328 ms | 4892 ms | 34768 ms |
| 7e0eea86a3b7 | 4933 ms | 9209 ms | 21460 ms | 65314 ms |

这些时间从提交给模型的阶段开始，不含录音、停顿判断或 STT。首字包含网络、网关排队与供应商处理，不能直接认定为模型本体算力。首字到首音频的 3.9–7.2 秒包含凑首句、TTS 请求、整段 MP3 下载/解码；旧计时无法把它们拆开。完成时间包含语音按正常语速发送的时长，并非纯计算耗时。音频发出不等于扬声器已实际播放，原 Unity 动画/播放缓冲仍在其后。

本轮发现有限长度的文本队列会在 TTS/播放跟不上时反压模型读取，使旧 llm_done_ms 混入播放等待。改成独立文本队列（请求输出仍受 max_tokens 限制），保留有界音频队列和原发送顺序。新增 first_phrase_ready_ms、tts_first_request_ms、tts_first_request_duration_ms、tts_compute_ms、tts_segments、audio_duration_ms、tts_done_ms、reply_chars。tts_compute_ms 为每段实际合成请求/解码的总耗时；tts_done_ms 仍可能含音频队列等待，不应单独当纯 TTS 性能。松开后识别时间 recognition_after_release_ms 单列，不计说话时长。原 API / 语音“查看运行状态”“识别诊断”可查看相关信息。

首段目标由当前 14 改为 8 字，后续仍为 50 字；模型、音色、思考档案不改。提示词引导先给简短口语回答，用户明确要求详细时再展开。这些会减少凑句和冗长朗读，但新版真人首响改善幅度尚未验收，不能宣称达到固定秒数。

两次独立 Edge-TTS 合成测试均为固定非用户文本，约 5 秒后 ClientConnectorError，未获得 MP3；见 tts-network-benchmark.json。说明本次测试时网络可达性有缺口，不是有效的 TTS 成功延迟基准。没有据此擅自更换聊天模型或音色，更不能从连接失败推断其他付费服务更快。

## 免费云端与本地识别

用户选择云端优先，密钥稍后自行填写。2026-11-13 核对 [硅基流动官方价格页](https://www.siliconflow.cn/pricing)：FunAudioLLM/SenseVoiceSmall 标为免费；其 [转录接口](https://siliconflow.readme.io/reference/createaudiotranscriptions) 使用 `/v1/audio/transcriptions`、multipart 的 model/file，返回 text。价格、限速、账号实际可用性会变化；当前无该平台密钥，没有验证账户额度或云端真人准确率。

已在原 API / 语音页增加“填入 SenseVoice 云端配置”：只填 https://api.siliconflow.cn/v1 与 FunAudioLLM/SenseVoiceSmall，不自动开启、不复用聊天密钥。用户填该平台密钥并保存启用后，才会把本段语音上传识别。当前仍保留原 Windows zh-CN 配置。

同时准备 Azure Speech 短音频 REST 选项，填 HTTPS 资源域名与 Speech 密钥，不要求模型名；自动转成 16kHz/单声道 PCM WAV，处理错误与空识别。其官方说明 [短音频接口](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/rest-speech-to-text-short) 只返回最终结果；[Azure 免费服务页](https://azure.microsoft.com/en-gb/pricing/free-services/) 当前列实时 STT 每月 5 小时免费，实际适用性以资源及区域为准，未替用户创建资源/付费。

云端识别当前为整段最终结果，非真正的云端流式识别。新增 stt_local_preview，可选择用本机微软识别提供临时字幕，最终文本始终以云端为准；关闭可减少本机识别计算。修正原代码“只要 live.finish 有字就跳过最终 API”的逻辑，避免把微软临时识别误当云端结果。不配置云端时 Windows 原实时链不变。云端已接适配不等于已激活或精度已提高。

本机核对为 i5-14490F（10核16线程）、约16GB RAM、GTX950。独立基准环境在 G:/animates/work/asr_benchmark_env，已装 sherpa-onnx/core 2.0.1、psutil 7.2.2；不注入 bridge_env。尝试获取官方 iic/SenseVoiceSmall-onnx 的 241216270 字节量化模型及 funasr-onnx 依赖，境外连接失败、国内下载也较慢，模型只有 .part，未校验完成、未加载推理。已停止这些下载，不留后台任务。**本轮没有本机 RTF、CPU 或内存基准，不能据硬件型号保证实时，也不能说本机承担不了。** 因用户云端优先，本轮先交付云端配置路径，等待密钥后现场比较；本地实测保留为后续可选项。

所有新增环境/模型目标均为 G 盘。发现 pip 默认 C 盘缓存后，停止相关安装，将可明确归属的 18 个缓存文件共 21594137 字节及 6 个本轮 pip 临时目录迁移至 G 盘。后续 install_asr_benchmark.ps1 固定 PIP_CACHE_DIR、TEMP、TMP 到 work/download_cache 与 work/download_tmp；没有清理其他项目缓存。该规则写入 AGENTS.md。

## Markdown、表情和动作

本轮更新实际全局提示词（原内容保留并追加口语约束），引导纯文本、不写 Markdown 标题/加粗/表格或动作旁白。用户仍可在原提示词页编辑。新 conversation_text.py 在 native 字幕与 TTS 边界清理格式：保留强调文字和链接标题，不朗读链接 URL、emoji、代码围栏内容及可识别的舞台动作说明；保留普通括号事实，不粗暴删除所有括号。避免链接/星号动作跨 TTS 分段被拆坏。该清理不是完整 Markdown 渲染器，也不是任意格式语法的完整兼容。

动作分三层核对：

1. 新增的打字、监听、等待动作是有限状态映射（例如 Ani phone），不根据回复语义选择情绪。用户已确认打字/等待均有动作。
2. 原 PipecatConversationController.OnBinaryFrame 把 PCM 转 float 并调用原 AnimationConversationController.OnRealtimeAudioDelta；后者沿原 scheduler/AnimationGenerationCPP 的音频编码、脸部/身体推理链。该路径保留，不能把所有说话动作描述为桥接固定挥手；但本轮没有多句情绪语音的真人视觉对比，不能保证丰富程度与原版一致。
3. 原 AIEmotionType 有 16 个枚举，EmotionEffect/ParticleEffect 存在。但枚举/资源存在不证明当前每个角色启用，也不证明正确匹配语言。桥接没有从 LLM 传语义情绪/动作时间轴；Edge 当前普通音色没有配置丰富情绪合成。气泡、粒子、语义表情与说话时机的对应关系仍未验收，不能标为原版完整复现。没有用随机表情或关键词猜测伪造情绪系统。

## 客户端功能核对清单

UI 自动化 list_windows 未列出透明 Animates 窗口，本轮没有冒充点遍所有界面。清单来源为原 context-menu/App.tsx、input、settings/PreferencesPane/CompanionPane、diary、view-mode-popup、onboarding-memory，原 Unity 协议，现有桥接，以及用户已给出的现场反馈。下面是18个复核项：8项基本路径已有现场确认、6项仅部分保留/替代/待逐项验收、4项关键链未完成；不是按源码函数数量算的覆盖率，也不代表8/18原版等价。

| 功能复核项 | 当前状态 | 依据/限制 |
|---|---|---|
| 角色选择与真实场景切换 | 基本路径已确认 | 原资源8角色；用户确认模型切换，不是8角逐一全动作验收 |
| 文字聊天 | 基本路径已确认 | 用户有实际自有 API 回复 |
| 按住说话与临时字幕 | 基本路径已确认 | 字幕可见，准确性仍不足 |
| 原底部连续语音 | 基本路径已确认 | 用户确认字幕+停顿自动回复，仍半双工 |
| 人物缩放/四角拖动 | 基本路径已确认 | 原缩放回调/PlayerPrefs，用户确认 |
| 设置窗口最大化 | 基本路径已确认 | 用户确认；其他窗口收起入口不能据此全部视为验收 |
| 原窗内 API 设置/底部切换 | 基本路径已确认 | 用户确认旧版配置/选项卡；本轮新增云端项等待现场使用 |
| 打字/等待反馈动作 | 基本路径已确认 | 用户分别确认，非语义情绪 |
| 语音合成与原播放链 | 部分替代 | Edge普通音色能说话，非原角色音源；当前联网测试失败 |
| 音频驱动脸部/身体动画 | 保留路径，部分待验收 | 原音频推理调用保留，表现差异未对比 |
| 透明/背景/画中画/放大/全息视图 | 入口保留，待逐项验收 | 原 SET_VIEW_MODE，入口已见，不能当全部实际模式通过 |
| 设备、音量、热键、语言、外观、启动/直播隐私设置 | 原 UI/宿主保留，待逐项验收 | 确认原 PreferencesPane 有对应行，未全面实际操作 |
| 提示词编辑 | 自有扩展/部分替代 | 编辑自有全局、角色与任务模板，非原厂全部隐藏提示词 |
| 日记/记忆、已读与编辑 | 本地替代 | CRUD及生成回归通过，未恢复原memorizer完整策略/配图/长期检索 |
| 语义情绪、气泡与动作时间轴 | 未完成/未验收 | 原枚举/特效存在不代表当前语义对应 |
| 相机视觉与视频通话 | 未完成 | 适配/配置准备，无视觉模型、真实视频未验收 |
| 展示区域/截图语义理解 | 未完成 | 原截屏入口/帧协议在，端到端视觉未配置 |
| Telegram连接器 | 未完成 | 原菜单与managed-bots路径存在，未实现本机替代后端 |

原账户/订阅/额度/支付、厂商遥测及更新不是这轮“复现”目标；不能用返回空 JSON 当实现。QQ、联网搜索、电脑控制属于用户要求的扩展，此次范围未在 Windows 原菜单代码确证为已启用的出厂能力，当前也未实现。不能说客户端所有功能基本复现；较准确的结论是桌宠基本对话与操作可用，多个高级链仍有明确缺口。

## 修改、验证和交付

- 修改 bridge_engine/settings/http.py、native-settings/local-settings.js；新增 conversation_text.py、test_speech_quality.py、隔离基准安装脚本。保存 speech-speed-backup-* 的源码和部署 WebUI，可恢复；未改 DLL 或原解包基线。
- 53项本地回归通过，包含慢 TTS 时模型完成时间独立、Markdown不进入native字幕/TTS、跨分段链接/动作、云端最终结果不被临时字幕替代、Azure WAV/headers/错误处理。模型和云端 API 均为mock；不是云端准确率或真实首响验收。
- node --check 通过；只部署对应 WebUI JS和资源哈希；核对身份重启改造客户端与桥接，已实际重新连接。健康状态已报告格式清理/分段计时能力；新版真人对话、云端密钥接入、准确率/首响改善仍未验收。
- 同步 AGENTS/HANDOFF/CHANGELOG、专题和副本 docs；提供带 SHA256 的独立文档/证据包，不打包用户配置、数据库、原始日志或 .part 模型，不产出新完整安装器。
