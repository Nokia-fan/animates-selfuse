# 连接、角色、视图与本机识别复核（2026-11-13）

## 核实结果与修正

| 项目 | 原因与处理 | 证据/验收 |
|---|---|---|
| 无法连接 | 本地桥接进程不存在，直开 EXE 没拉起桥接；增加原客户端生命周期内的健康、按需启动、原 RetryConnectionNow 及空角色目录刷新 | 已实测直开 EXE 自动启动；单独停止已核对桥接后新 PID 恢复、WebSocket 重连 |
| UI 变了模型不变 | 先前只禁止 Sentry 初始化，PerformanceTracerProvider 仍 new WindowsSentryPerformanceTracer，抛 UnityInfo 未初始化，阻断加载/中断/切换 | 使用原包 NoOpPerformanceTracer。实际 Ani INITED、native 插件初始化；用户确认模型真正切换 |
| 角色数量 | CharactersBuildConfig 明确8个场景；原 catalog 包含全部文件；下载包是9个文件而不是9角色 | Yuki/Nixie/Bot/Raccoon/Jareth/Ani/Mika/Valentine；每个有场景；平台19，清点CAB依赖无缺失 |
| 资源接入 | 原本6个补充角色只在根 bundles，桥接只登记2个；保真复制9个文件，原 Addressables InternalIdTransformFunc 映射同名本地资源 | 复制哈希一致；运行日志发布8个loadable角色；实际角色切换用户通过，非每个角色逐一验收 |
| 只有桌面模式 | 原版已有 transparent/background/pip/enlarged/holographic 5模式；新增设置内明确入口，调用原消息 | 用户先反馈没看到入口；部署加资源哈希 URL，避免旧缓存。用户已确认入口出现，实际模式待逐项验收 |
| 只能设置中缩放 | 原 Compact 四角须菜单打开，原标记淡且菜单关后立即隐藏 | 原四角加亮至0.8，右键关闭后8秒可拖；原检测/OnResizeEnd/PlayerPrefs保留。用户已确认标记和拖动正常 |
| 语音无反馈 | 此前无STT服务；用户现授权传统微软方案 | 已安装MS-2052-80-DESK zh-CN；本机System.Speech适配启用，stdin内存WAV，不取API密钥。合成中文音频实测识别通过；真人链待反馈 |

## 本机识别方案

windows_stt.ps1 载入 DictationGrammar，SetInputToWaveStream，按住说话松开后识别；桥接使用隐藏子进程，超时/取消会终止收尾。合成测试仅本地生成音频“你好，今天天气很好”，识别结果“你好今天天气很好”，没有麦克风访问或网络API；不代表真人准确率或嘈杂环境表现。语音识别不联网，但识别出的当前用户话语仍按对话功能发给自有 LLM，TTS 仍默认 Edge 在线。

官方接口依据：[InstalledRecognizers](https://learn.microsoft.com/en-us/dotnet/api/system.speech.recognition.speechrecognitionengine.installedrecognizers?view=netframework-4.8.1)、[SpeechRecognitionEngine](https://learn.microsoft.com/en-us/dotnet/api/system.speech.recognition.speechrecognitionengine.-ctor?view=netframework-4.8.1)。这里使用本机实际安装的识别器，不替用户安装语言包或修改隐私权限。

## 验证范围

- 31项本地回归通过，原25项扩展角色目录/依赖断言和Windows免API配置校验。
- IL检查：Bootstrap、UpdateData Tick、HandleChannel、NoOp初始化、四角检测/显示以及无System.Private.CoreLib引用。
- 用户实际通过：窗口缩放/设置最大化、模型真正切换、文字回复。不能把此前“UI切换成功”算真实模型切换通过；异常修复后的反馈才是当前结论。
- 运行证据：实际Ani场景已INITED、8个loadable角色、bridge断开后恢复成功、本机微软识别synthetic smoke成功。
- 尚未验证：最新视图入口/模式、四角、真人STT完整链，以及每个角色的全部动作/语音/打断。

## 保留与风险

原安装器和解包基线未改；DLL修改保留恢复副本，下载bundle原件保留。当前是本机改造副本，venv依赖基础Python，不是完整可移机安装包。不能宣称所有厂商出站、资源、登录残留已清除。QQ/Telegram/搜索/电脑控制/视觉视频仍是未完成项。
