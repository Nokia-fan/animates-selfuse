from pathlib import Path
import shutil
root=Path(__file__).resolve().parent.parent
reports=root/'reverse/00-report'
history=reports/'HANDOFF_BEFORE_RECOVERY_20261113.md'
if not history.exists():shutil.copy2(root/'HANDOFF.md',history)
handoff='''# Animates 自用改造交接与现状

最近更新：2026-11-13（Asia/Ulaanbaatar）。当前依据：[连接、角色、视图与本机识别复核](reverse/00-report/RECOVERY_REVIEW_20261113.md)。交互状态见 INTERACTION_STATE_20261113.md；原生配置阶段见 NATIVE_REBUILD_20261113.md；完整性基线仍是 COMPLETENESS_REVIEW_20261112.md。旧阶段交接已保留，不覆盖历史包。

## 已确认

- 用户实际确认：角色模型真正切换、文字输入有回复；此前已确认原应用内选项卡、配置读取、人物 +/-、设置最大化正常。不是只修改 UI 名称。
- 原 CharactersBuildConfig、catalog 和场景 bundle 对账为 8 角：Yuki、Nixie、Bot、Raccoon、Jareth、Ani、Mika、Valentine。平台均为 Windows64（19），本次清点的 CAB 序列化依赖无缺项。9 个补充文件已经保真复制到改造副本；不代表逐一真人验收所有角色动作。
- 原“UI 换了模型不换”的直接阻断是性能追踪器在 Sentry 初始化停用后抛错。现选择原包自带 NoOpPerformanceTracer，避免遥测破坏场景加载、语音及中断逻辑。修复后 Ani 实际场景 INITED、本地推理插件初始化成功。
- 客户端直开 EXE 可自动启动缺失的桥接；原 UpdateData 钩子检查健康、重试连接和空目录。已实测单独停止核对身份的桥接，客户端保持运行，新桥接自动恢复且 WebSocket 重连成功；不是长时稳定性证明。
- 本机存在微软 zh-CN 识别器 MS-2052-80-DESK，已选择并启用。真实本地合成中文音频→识别器测试返回“你好今天天气很好”，最新识别耗时见 windows-stt-smoke.json，无麦克风访问、无网络 API。真人麦克风尚未通过：上轮已收1045帧但识别无文字；新增音量/时长诊断、原输入窗识别字幕，修复EOF二次识别覆盖已识别文字，并裁去长静音。最新现场复测待用户确认。
- 31 项本地回归通过；模型调用使用 localhost mock。用户现场文字测试确实使用自有模型；代理没有额外自动付费模型验收。

## 使用

1. 根目录 启动Animates自用版.cmd 调用 work/start_mod.ps1；精确客户端入口 work/mod_workspace/Animates.exe。现在直开该 EXE 也有原生桥接恢复，但必须保留相邻 work/bridge_env、Python 基础运行时和脚本，本版仍不是独立安装器。
2. 右键角色→设置。新版底部为“原生设置、API / 语音、角色 / 视图、提示词、日记、记忆”。全部沿用原 WebView、宿主 nativeApiFetch 和原 Unity 消息，不打开浏览器。
3. 角色切换使用原 CHARACTER_CHANGED；视图使用原 SET_VIEW_MODE：透明桌宠、带背景桌宠、画中画、放大/全屏、全息。此前用户没看到新入口，已加入资源哈希版本 URL 防旧缓存；新版“角色 / 视图”入口用户已确认出现；具体模式变化仍未逐个验收。
4. 右键后原四角标记加亮，关闭菜单后保留约 8 秒，复用原拖拽检测、OnResizeEnd、分辨率和 PlayerPrefs；设置页 +/- 保留。用户已确认新版四角明显且能拖动。
5. 设置右上角可收起、工作区最大化/还原；收起后右键→设置恢复。人物收起/恢复沿用本机窗口接口。
6. API / 语音可配置自有模型、独立思考协议、TTS、视觉及识别。本机识别默认 windows、zh-CN、启用，不要填 API 密钥；按住说话后松开识别，连续 VAD 未实现。
7. 模型为用户网关 deepseek-v4.1-flash；当前该 endpoint+model 档案关闭思考，其他模型不继承。DeepSeek thinking 与兼容 reasoning_effort 区分。每个网关支持的档位仍须实际验证。
8. TTS 仍是 Edge-TTS zh-CN-XiaoxiaoNeural，可改自有 /audio/speech；不是 Ani 原音色，仍依赖微软在线 TTS。视觉 API 为空/关闭；视频通话未完成。

## 数据与诊断

- 凭据仅在 work/bridge_config.json，界面不回显、空值保留，原子保存并有本地备份。不得打包配置、备份、用户 SQLite、原始日志。
- work/local_data/animates.sqlite3 存角色提示词和手工日记/记忆、软删除及快照。总许可 include_local_context 和单条 send_to_api 同时开启才随请求发送；默认均关闭。提示词编辑仅限自有后台拥有的模板，原厂隐藏提示词未知。
- Bridge 的音频/图像只在内存暂存：PTT 最长30秒，Windows STT 通过子进程 stdin WAV 管道识别，子进程超时/取消会收尾；图片每来源只保留最新一帧随下一轮发送，不进入后续图像历史。原应用录音器/日志尚未全面审计。
- /health 和 /api/local/status 提供无正文/密钥的状态、输入计数、时延，以及 native_state 实际场景/视图/时间。不要将选择器选中值当实际模型。原输入窗口增加连接/识别/错误提示。
- mod_runtime/native-runtime.log 是原生恢复事件；native-bridge-owner.json 记录真实服务 PID/创建时间，处理 venv 启动器与实际 Python 子进程差别。脚本停止/重载仍核对路径、命令行和创建时间；不杀未知监听者。

## 工程入口

| work 下文件 | 用途 |
|---|---|
| bridge_server.py、bridge_http.py、bridge_engine.py | 本地服务、原协议、分句 TTS、PTT、模型队列 |
| bridge_settings.py、model_protocol.py、bridge_protocol.py | 脱敏配置、模型思考协议、原二进制边界 |
| windows_stt.ps1 | 本机 System.Speech zh-CN，或可选已安装 en-US |
| local_store.py | 本地编辑、角色隔离及发送许可 |
| native-settings/local-settings.js/.css、local-input.js | 原应用内页面及输入反馈；资源按内容版本化 |
| native-settings/LocalRuntime.cs、LocalWindowActions.cs | 原线程恢复、bundle 本地映射、实际状态、四角/窗口 |
| patch_window_actions.ps1 | 原 DLL 钩子与 NoOpPerformanceTracer；保留 recovery-fix-backup-20261113 |
| stage_character_bundles.py、audit_characters.py | 复制原 catalog 匹配资源、只读 UnityPy 对账 |
| verify_recovery_patch.ps1 | IL、无遥测契约、原生四角、Unity corlib 校验 |

DLL 脚本使用 Windows PowerShell 5，应用前关闭改造客户端；不使用 pwsh7 导入 System.Private.CoreLib。原安装器、work/extracted 保留不改。依赖锁定 work/bridge-requirements.txt；桥接 Python 环境依赖本机基础运行时。UnityPy 清点使用 Codex 标准 Python＋work/audit-python-lib，不是 bridge_env。

```powershell
# G:/animates/work
& ./bridge_env/Scripts/python.exe -m unittest -v test_bridge_console test_native_local test_model_media test_character_catalog
& ./bridge_env/Scripts/python.exe test_windows_stt_smoke.py
& ./bridge_env/Scripts/python.exe deploy_native_settings.py
```

不要再运行旧 sync_native_docs.py、一次性 update_native_controls.py 或旧 finalize_startup_fix.py 覆盖当前交接；本轮以 sync_recovery_docs.py 为源。停止后运行部署和补丁，再从启动器启动；临时重载桥接的恢复已有实测。

## 仍未完成

真人按住说话→本机 STT→模型→语音回复和交互动作仍需现场验收；新视图入口和四角拖动已通过，具体视图模式尚未逐个验收；字幕、口型/动作/真实打断、长时稳定性未全面验收。自动日记/记忆提取、QQ/Telegram、联网搜索、电脑控制、真实视觉及完整视频通话仍未实现。

部分厂商初始化、更新和性能遥测已关闭，但没有抓包证明所有出站均移除；本轮不能称完整离线闭环。之前启动器编码错误曾回显配置密钥，已修复脱敏异常，密钥轮换仍待用户自行完成。

证据及本轮文档包：outputs/20261113/character-recovery/；包括 inventory、staged-bundles、recovery-check、Windows STT smoke、IL检查、31项回归及哈希。没有重新发布完整安装器；2026-11-12 原重封装 EXE/ZIP 是历史基线，不含本轮改造。
'''
(root/'HANDOFF.md').write_text(handoff,encoding='utf-8')
report='''# 连接、角色、视图与本机识别复核（2026-11-13）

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
'''
(reports/'RECOVERY_REVIEW_20261113.md').write_text(report,encoding='utf-8')
change=root/'CHANGELOG.md';text=change.read_text(encoding='utf-8')
heading='## 2026-11-13 — 修复真实模型切换与连接恢复，清点8角色并接入本机识别'
record=heading+'''

- 用户确认此前窗口缩放/最大化正常；本轮再确认模型真正切换和文字回复。
- 清点 CharactersBuildConfig、catalog、bundle，确认8个Windows64角色，CAB依赖清点无缺失；9个补充bundle保真复制到副本，原件保留。新增 audit_characters.py、stage_character_bundles.py 和静态清点证据。
- 修复此前停用Sentry造成的运行回归：PerformanceTracerProvider改用原NoOpPerformanceTracer，避免场景/语音/中断抛错。实际Ani场景初始化通过，用户真正模型切换通过。
- 增加原客户端内LocalRuntime：Addressables本地映射、桥接按需启动/健康/重连、空角色目录刷新、实际场景快照；不安装全局任务。直开EXE和停止桥接后的自动恢复均实测通过；stop/reload核对原生进程归属。
- 加“角色 / 视图”入口，使用原CHARACTER_CHANGED/SET_VIEW_MODE；用户先反馈未见新选项，改为内容哈希资源URL。右键四角加亮、菜单关闭后保留8秒，沿用原缩放/保存链。最新入口与四角拖拽用户已确认正常，具体视图模式待逐项验收。
- 用户授权传统微软STT；检测到本机zh-CN识别器，新增windows_stt.ps1和配置选项，已启用，无需API。真人首次测试无反馈，已确认收音帧到达但无识别正文；新增RMS/时长/原输入窗识别结果与诊断按钮，修复EOF收尾并去前后静音，仍待真人复测。合成中文音频实际识别通过，不访问麦克风/网络；真人完整链待验收。原输入窗加入连接/识别提示。原LocalActivity钩子把打字、PTT、等待模型和音频首包接到现有参数，进入语音后清除忙碌动作；不声称新增统一thinking片段，现场表现待确认。
- 验证：31项本地回归通过，JS语法、DLL补丁/IL检查及运行证据；用户现场文字请求使用自有API，没有代理额外付费模型验收。新证据/文档包 outputs/20261113/character-recovery；无新完整安装器。
- 同步AGENTS、HANDOFF、RECOVERY_REVIEW、CHANGELOG、副本docs；下一步真人STT/视图/四角验收及未完成的连接器/视觉功能。

'''
if heading not in text:
    i=text.index('## ');text=text[:i]+record+text[i:]
change.write_text(text,encoding='utf-8')
docs=root/'work/mod_workspace/docs';docs.mkdir(exist_ok=True)
for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:shutil.copy2(root/name,docs/name)
target=docs/'reverse/00-report';target.mkdir(parents=True,exist_ok=True)
for name in ['RECOVERY_REVIEW_20261113.md','NATIVE_REBUILD_20261113.md','COMPLETENESS_REVIEW_20261112.md']:
    shutil.copy2(reports/name,target/name)
print('Recovery handoff, report, changelog, project rules and app docs synchronized.')
