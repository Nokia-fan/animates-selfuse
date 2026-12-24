# Animates 自用改造交接与现状

最近更新：2026-11-13（Asia/Ulaanbaatar）。当前依据：[原应用改造与问题复核](reverse/00-report/NATIVE_REBUILD_20261113.md)。旧交接已留存为 `reverse/00-report/HANDOFF_HISTORY_20261112.md`；旧“全部实际可用”不作为验收结论。

## 当前结论

当前是原 Windows 客户端的独立改造副本＋本地 Python Bridge；不是完整恢复的 Unity 源工程或完整离线产品。原安装器、work/extracted 保留；修改位于 work/mod_workspace 和新增源文件。

- 用户已实际确认原角色、右键文字输入、此前真实回复声音，以及原设置底部选项卡和 API 配置读取正常。此前字幕未显示。
- 本轮已应用窗口操作补丁、模型思考配置、视觉/STT 接口准备；重新启动精确路径的改造版并验证启动与 WebSocket。窗口按钮效果、新版真实对话仍待现场确认。
- 当前 25 项本地测试通过，全部使用本地模拟服务，没有新增付费模型验收。模拟测试不能证明真实相机、STT、视频或动作同步通过。
- 用户报告“说话无响应”：用户暂无 STT API；此前桥接忽略麦克风输入。现已准备按住说话识别链路，未配置时发送解释性转录事件并记录状态；不代表语音输入已经可用。
- 此前一轮运行记录模型首字 4420ms、首段音频发送 11869ms、总发送完成 27098ms。它不能解释刚才那次输入，也不等同扬声器发声时间。

## 使用方式

1. 根目录 `启动Animates自用版.cmd` 调用 work/start_mod.ps1；客户端入口为 work/mod_workspace/Animates.exe，不启动原更新器。重复启动会复用核对过身份的改造进程。
2. 右键角色→设置。底部为“原生设置、API / 语音、提示词、日记、记忆”，请求走原 animateHost.nativeApiFetch；不另开浏览器。
3. 原设置标题区增加“人物 − / 人物 ＋、收起人物、恢复人物”。缩放复用原 OnResizeEnd，保留 Screen 分辨率与 PlayerPrefs 写入；只在桌宠/PiP 模式支持。原版也支持打开右键菜单后拖四角。
4. 设置最小化收起窗口，右键角色→设置可重新打开；最大化填满当前显示器工作区，再点还原，不是独占全屏。人物收起使用原 WindowsAPI.MinimizeWindow；设置的恢复按钮可恢复，原托盘恢复机制本轮未验收。
5. 配置在 work/bridge_config.json，密钥不回显，留空保留；下轮生效。不要将配置、本地备份或数据库装包。桥接重载后原客户端可能不自动重连；本轮观察到此情况，已重启恢复连接。API 页另加“重连角色”，调用原 RECONNECT_NOW；该按钮待现场验收。
6. 当前使用自有网关 https://api.example.com/v1、deepseek-v4.1-flash；当前独立思考档案设为关闭，可在设置改回。其他模型默认不传思考参数，不继承 DeepSeek 档案。
7. 当前 TTS 仍是 Edge-TTS zh-CN-XiaoxiaoNeural，24kHz/16-bit/单声道，不是 Ani。自有 TTS 可选择兼容 /audio/speech；未切换前仍使用微软在线服务。
8. 视觉/STT 地址、密钥、模型、开关已准备，默认空且关闭。视觉使用兼容 /chat/completions 的 image_url；STT 使用 /audio/transcriptions，按住说话结束后识别，连续 VAD 未接通。

## 数据与权限

- work/local_data/animates.sqlite3 保存角色范围内提示词、手工日记/记忆与修改快照。软删除保留本机历史，revision 拒绝冲突覆盖。
- 日记/记忆必须总开关 include_local_context 和单条 send_to_api 同时开启才随对话发送。默认均关闭。启用的自有提示词会随请求发送。
- 只编辑自有后台持有的全局/角色/风格/情绪模板；未恢复厂商服务器隐藏提示词。当前不是自动记忆提取或自动写日记。
- Bridge 图像仅保留每来源最新一帧，启用后随下一轮发出，不进入后续图像历史；PTT 音频限 30 秒，只在内存暂存。原客户端自身录音器/日志未完整审计，不承诺整个应用绝无媒体落盘。
- /health、/api/local/status 不含密钥/正文，含阶段、时延及输入帧计数。旧 /console/events 是本机开发接口，含内存对话事件，不应交接其原始输出。

## 修改入口

| 文件（work 下） | 作用 |
|---|---|
| bridge_server.py、bridge_http.py | HTTP/WebSocket、本地设置、原日记路由 |
| bridge_engine.py、bridge_protocol.py | 模型流、分句 TTS、媒体协议、PTT |
| bridge_settings.py、model_protocol.py | 原子配置、脱敏、按模型分离思考协议 |
| local_store.py | SQLite、角色隔离、发送许可、快照 |
| native-settings/local-settings.js、local-settings.css | 原设置内的选项卡与表单 |
| native-settings/LocalWindowActions.cs | 原宿主线程窗口操作和缩放回调 |
| deploy_native_settings.py | WebUI 扩展、关闭选定厂商初始化 |
| patch_native_mode.ps1、patch_window_actions.ps1 | dnlib 补丁；后者编译 Animates.LocalWindows.dll |
| start_mod.ps1、bridge_runtime.ps1、stop_mod.ps1 | 按路径、PID、创建时间、实例核对的启停 |
| test_bridge_console.py、test_native_local.py、test_model_media.py | 当前 25 项回归 |

DLL 补丁必须使用 Windows PowerShell 5，不能用 pwsh7 导入 System.Private.CoreLib；修改前关闭改造客户端，脚本保留恢复副本。原包与解包基线不改。

```powershell
# 在 G:/animates/work 运行
& ./bridge_env/Scripts/python.exe -m unittest -v test_bridge_console test_native_local test_model_media
& ./bridge_env/Scripts/python.exe deploy_native_settings.py
. ./bridge_runtime.ps1
Ensure-AnimatesBridge -WorkDir 'G:/animates/work' -Port 18081 -Reload
```

依赖锁定见 work/bridge-requirements.txt，音频使用 miniaudio，不依赖外部 ffmpeg。不要再运行一次性 update_native_controls.py；最终源已写回。旧 test_bridge_protocol.py 的历史 5 项由当前回归替代。旧 finalize_startup_fix.py 固定旧版输出和诊断，不能用于本版。

## 缺口与下一步

- 窗口缩放/收起/最大化现场验收、新版网关思考参数实际支持、字幕/错误提示可见性、首声时延和真实打断。
- 当前不发送 tools/functions；“函数解错”尚无证据。空正文、Token 用尽已有明确状态，工具执行协议仍待实现。
- 原角色目录仅提供本地 Yuki/Nixie 资源入口，Nixie 实际切换未验证；补充 Ani 等 9 个 bundle 未注册，不能称全部角色开放。
- 视频只有适配接口和模拟测试，没有真实视觉/STT 服务，完整视频通话、连续语音未完成。QQ/Telegram、搜索、电脑控制未接通。
- 更新器、选定 PostHog/Sentry 初始化已关闭，主要 API 指向本地；没有抓包证明所有厂商交互已移除。远程资源和第三方登录残留待清理，不能称纯自有 API 完整闭环。
- 启动器曾因 UTF-8 无 BOM 被旧 PowerShell 误读而报错，诊断输出曾回显包含密钥的配置。已显式 UTF-8 并隐藏异常配置正文；建议用户轮换网关密钥，文档不保存密钥。

## 证据与交付

当前测试日志 work/native_runtime/tests-20261113.log；本机运行记录 work/mod_runtime/runtime-state.json。原始日志、配置、SQLite、备份均不入交接包。

本轮报告、脱敏运行/哈希摘要、文档包：outputs/20261113/native-rebuild/。本轮没有发布完整安装器；2026-11-12 的原 EXE/客户端 ZIP 是历史基线，不含本轮原生改造。Windows 版本 1.1.2，不与 Android 文件名 1.7.2 混用。完整性仍以 COMPLETENESS_REVIEW_20261112.md 为准。

后续每次更新同步三份根文档、副本 docs 和新交付包；区分现场、静态、模拟和计划。
