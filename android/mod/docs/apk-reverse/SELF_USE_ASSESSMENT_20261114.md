# Android 资产与 EXE 自用版对照初查

2026-11-15运行补充：[雷电与原包实测](LDPLAYER14_RUNTIME_VALIDATION_20261115.md)已确认Android14环境、四原包安装、MainActivity及Unity/IL2CPP初始化；Google Play许可/Google或Apple登录阻塞角色与语音验收。[工具清单](MOBILE_TOOLCHAIN_READINESS_20261115.md)为当前编译/调试环境依据。本文11-14“无安装实测”等结论保留历史，不代表当前进度。

后续依据（2026-11-14）：手机版具体功能与用户确认的免厂商登录、取消饥饿/充值门槛、自有API、小窗/看屏幕/通知目标，见[MOBILE_SELF_USE_SPEC_20261114.md](MOBILE_SELF_USE_SPEC_20261114.md)，优先于本文初查建议。桌面当前机制以[11-14记忆/日记/视觉专题](../reverse/00-report/MEMORY_DIARY_VISION_POLICY_20261114.md)为准：持久会话、LLM工具主动请求记忆/摘要、每日定时日记及默认聊天LLM图片路由；新自动开关保持关闭，真实模型质量未验。本文“Session纯内存/无滚动摘要”等旧观察不再代表桌面当前状态，保留初查证据和历史语境。

日期：2026-11-14（Asia/Ulaanbaatar）。本轮仅调查和文档同步：未改产品执行代码、配置或二进制，未安装应用、读取密钥/日记正文、启动连接器或调用模型。

## 当前判断

现有 Android 材料足以开始有依据的自用化设计与小范围适配试验；还不是可直接编译的完整工程，也没有已验收的 Android 自用版本。建议参考桌面版“保留原角色渲染与动画运行时，适配自己的会话后端”的方向。Android 使用 Java/JNI 宿主和 IL2CPP，需要独立适配，不能照搬 Windows Mono DLL 补丁。

当前依据为实际文件及 `05-evidence/self_use_review_20261114.json`。桌面运行结论沿用根目录 HANDOFF 的最新章节，本轮没有重新验收桌面运行。

## 资产与实际检查

| 项目 | 本轮检查 | 边界 |
|---|---|---|
| 包结构 | Manifest：inc.animation.animate，1.7.2 / 6974，minSdk 30、targetSdk 36；原生 ABI split 为 ARM64 | 不将安卓版本号用于 Windows，桌面历史基线为 1.1.2 |
| Unity/C# | 原记录 Unity 6000.3.18f1；门控重数 104 DLL、9,607 C#、10,433 ISIL 文件 | 抽查 ActivityAndroidBridge、PipecatSessionService 方法仍为 throw null；历史 body_recovery.json 记录 60,483/60,530 个方法体为占位，本轮未重跑全体分析 |
| Java/smali | 门控重数 Java 13,454、smali 13,988；实读宿主、JNI、序列化与连接代码 | 有混淆和 jadx 恢复失败的方法，如 bq/n0.java；导出不等于可编译 Gradle 工程 |
| 角色 | CharactersBuildConfig 实读 8 个 ID：Yuki、Nixie、Bot、Raccoon、Jareth、Ani、Mika、Valentine | Android 随包仅 6 个 bundle：公共资源/脚本/内建资源各 1，Yuki 资源与场景各 1，Nixie 场景 1。未完整核对 catalog 和依赖，不能称八角色全部离线可加载 |
| 分发 | Android Addressables settings 启用启动 catalog 更新，含远端 Android catalog 和 PlayAssetDeliveryInitialization | 不能直接套用桌面 Windows64 bundle；其余角色资源位置/版本须另核，本轮未下载 |
| 签名 | 随项目 JRE + apksigner.jar 重新验四个 signed/*.apk，退出码全部 0 | 不证明安装/启动/厂商完整性检查通过；Manifest Application 仍为 PairIP，启动影响未测试 |
| 已签 XAPK | 重算 371,179,002 字节；SHA-256 为 7482effb914386da2160a233ac9b75a04364cd56634bc1f2ea7e4a9f3ec38685，与原记录一致 | 无新包、无真机/模拟器验收；仅在当前 PATH 和项目工具目录未找到 adb，未查全盘 |
| 模型 | 既有加密载荷、部分明文及 5.63% 密钥流恢复记录仍在 | 本轮未重做密码分析/解密；partial 不能当完整模型。应先验证原生加载链，不能预先断言自用接入必须先解密全部模型 |

## 会话、音频和动画入口

以下路径相对 `03-java-source/with-res/sources/`：

- `inc/animation/animate/MainActivity.java` 含原生 UI 容器与 UnityPlayerForActivityOrService；`inc/animation/sdk/internal/unity/NativeBridge.java` 加载 il2cpp，声明角色加载、语音推理、表情、中断等 JNI 方法，并接收角色加载、语音完成和实际场景状态回调。应保留这些运行契约。
- `inc/animation/datasource/pipecat/proto/Frame.java` 的 audio/message/screenshot/camera 为字段 2/4/5/6；`AudioRawFrame.java` 的 PCM/sampleRate/numChannels 为 3/4/5。本轮提取常量，与 `../work/bridge_protocol.py` 的对应子集一致。尚无端到端互通证明。
- `zp/d.java` 按 wsUrl 建 WebSocket，可带 Bearer，构造音频/消息 protobuf；`zp/n.java` 的协商结果含 wsUrl/token/sessionId。`bq/f0.java`、`bq/h0.java` 是 send-text + data.content；`bq/n0.java` 列 response.start、response.done、effect.start、user-transcription 等，`bq/s0.java` 特效载荷为 id。握手、字幕、轮次 ID 和全部回执尚未核全。
- NativeBridge 的 appendInferenceSpeech / completeInferenceSpeech / interruptInference / playEffect 及 onInferenceAudioReady 是保留原音频驱动动作的候选边界。`ai/i.java`、`cr/d.java`、`ev/m.java` 可见完成、中断及表情调用。声明和局部调用不等于整链运行通过。
- `inc/animation/foundation/audioengine/internal/AudioEngineNative.java` 有采集、播放队列、VQE、参考音频和设备 JNI；`ConversationService.java` 管前台服务生命周期。桌面半双工经验不能证明 Android 回声消除/双向同时讲话/自然打断已经可用。

## 桌面版可复用经验

| work 下入口 | 可借鉴或移植 | Android 另需适配 |
|---|---|---|
| model_protocol、bridge_settings | API 基址+模型独立的思考参数、模型流式请求、脱敏保存 | 原生设置、手机凭据存储、错误呈现；不复制现有密钥/账号数据 |
| bridge_protocol、bridge_engine | protobuf 子集、会话队列、模型→分句→TTS→有序音频、完成/取消设计 | 全部握手/事件、音频格式、JNI 推理输入、播放完成回执 |
| speech_buffer、conversation_text、expression_stream | 自然分句、预缓冲、文字清理、同次模型请求提取情绪的思路 | 手机播放反压/断档实测、语音 ID、角色特效映射；不直接套用白名单 |
| context_budget、local_store、local_reflection | UTF-8 文本预算、角色隔离、本地日记记忆和双重发送许可 | 手机持久化/生命周期；既有整理缺持久任务、检索和滚动摘要，不能称完整闭环 |
| native-settings、patch_*.ps1、windows_* | 原界面集成、保留追踪器契约、恢复回执的经验 | WebView2/Mono/PowerShell/System.Speech/Windows 窗口接口不能直接部署 Android |

旧 desktop_cross_reference.json 的 8,122 个同名类型、5,741 个桌面有方法体类型，是历史名称级索引，不是 Android 语义等价比例。脚本说明“exact behavioural reference”表述过强；跨版本仍须按签名、调用链和 ISIL 核对。本轮未重算该索引。

桌面版已有用户确认的角色切换、文字回复、连续麦克风字幕/自动回复经验。语音缓冲主要为模拟/局部链路证据，自然打断、完整视觉/视频、长期记忆自动闭环和真实连接器仍有缺口，不能在 Android 计划中写成已解决。

## 新发现与更正

1. `verify_apk.py` 本轮实际 20/20。count_glob 重数文件，zip_entries 核成员数和 ZIP CRC；很多 json_field/ledger 检查读取旧 JSON/日志，没有重做反编译、dex 往返、资源枚举、密码分析或签名。它不能支持“STATUS 每个数字全部重算”。四个 split 签名和 XAPK 哈希是本轮另行实查。
2. 失败 JSON 的 7 项实际为 Font Texture PermissionError **4**、PlayerSettings **1**、MonoBehaviour **2**。旧 STATUS 字体项写 3，表格合计只有 6；第四项在 unity default resources。本轮更正计数，旧“零尺寸占位”原因未逐对象复验，不把重数当成七项原因全部重验。
3. README 把 signed.xapk 写为“is installable”，与无安装验收不一致，已改为本地签名产物、安装运行未验证。
4. Android network_security_config 的基础配置禁止明文；桌面桥接仅监听 127.0.0.1，协商返回 ws://127.0.0.1。手机不能直接按现状连接电脑。若选择电脑辅助验证，需单独适配可达地址、鉴权、TLS/限定测试网络策略与防火墙，不能只改一个 API 地址或直接暴露现有管理接口。

## 建议下一步（尚未执行）

1. 在新的 Android 工作副本保留原 split 和恢复基线，记录设备环境，先验安装、冷启动、一个随包角色和原生动画推理。无需先恢复全部 C#；若签名/保护壳差异导致失败，以实际错误记录阻塞。
2. 追完 Java 协商→WebSocket→消息分派→JNI 的一条调用链，再验证“文字→自有模型→字幕→语音→原角色动作”。电脑辅助后端仅为候选验证路线，尚未决定最终手机架构。
3. 最小链通过后补原生 API 设置、STT/TTS、取消/重连、其他角色资源、记忆许可和独立安装。手机独立运行与依赖电脑服务是不同目标，实施前须明确。

本轮同步根目录 HANDOFF/CHANGELOG、apk-reverse 的 STATUS/README 及桌面工作副本 docs 交接文档与本报告。仅文档和元数据证据，无新发布包/文档 ZIP，未覆盖历史 EXE/XAPK/交付归档。
