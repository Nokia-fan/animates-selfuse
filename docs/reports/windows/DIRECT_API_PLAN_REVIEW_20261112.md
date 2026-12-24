# 去登录与自有 API 路线复核（2026-11-12）

范围：核对用户粘贴方案与当前反编译源码、交接文档。本轮未修改 DLL、启动客户端、调用模型或 TTS，也未改变账户、订阅与厂商服务。结论属于静态观察及本机端口核查。

## 判定

保留原客户端运行时、通过独立副本补丁连接自有后台，是可继续验证的工程路线；当前不能判定已经可用。之前记录明确只完成定位和文档，不能把“已定位”写成“已实现”。本轮未验证 DLL 修改工具链可产出兼容且可运行的程序集。

## 必须修正的方案表述

1. **固定 HasStoredAuth/IsOnboardingComplete 不等于停止初始化 Electron。** `WindowsUIController.Start` 在认证分支之后以 `if (true)` 调用 `EnsureElectronUI`（约 80–94 行）。后者还承担状态同步、输入等功能，并发送认证状态。应审查实际前端认证路由与显示条件，移除登录流程，同时保留需要的 UI；不能直接把整个 Electron 初始化删除。
2. **固定认证判定也不保证会话可连接。** UI 仍调用 `LoginService.LoadAuth` 填充 authToken；`WindowsAppLoop.EnsurePipecatConnected`（约 321 行）以及 `PipecatConversationController.Connect`（约 346 行）都检查 token 非空。应建立显式本地运行配置，区分本地会话凭据与上游 API 密钥；不能把虚拟厂商身份当成真实认证，也不能把上游密钥塞进客户端状态同步。
3. **401 处理是跨层回调链。** `PipecatSessionService.CreateSession` 只调用 onUnauthorized；`PipecatConversationController.ConnectCoroutine` 再触发 OnAuthInvalidated；`WindowsUIController` 订阅 HandleAuthInvalidated。不能声称只改 SessionService 就已清除所有登录回退。自有 API 的 401 应作为配置/凭据错误明确显示，不应无限自动重试；临时网络错误另做有界退避和手动重试。
4. **Bridge 是协议适配，不是普通模型 API 的同义词。** 保留原 `/api/voice/session` 和 Pipecat WebSocket 时，客户端直连的是本地适配服务，上游模型调用由适配服务完成。需明确 session/token/wsUrl、连接就绪、文本事件、响应 ID、音频开始/结束、打断与错误事件。`PipecatFrames` 有自定义字段序列化；必须按客户端实际协议验证，不能假定安装通用 Pipecat 包即可互通。
5. **握手成功不等于音频与动画闭环。** `OnWebSocketMessage` 的 Audio 分支只有 currentResponseId 非空且未被中断时才处理 PCM，再交给 OnRealtimeAudioDelta。应先用固定测试音频验证消息顺序、响应 ID、PCM 格式/采样率/声道、收尾与队列，再接真实 TTS。动作与情绪的实际输入合同仍需追踪，不宜笼统宣称 Bridge 已能驱动全部表情。
6. **默认 8000 与现有项目冲突。** 本轮 Get-NetTCPConnection 实测 127.0.0.1:8000 已由 PID 15692 监听（Psyche 当前服务）。Bridge 应使用明确独立、可配置且启动时检测可用的端口，不应回落到不相关服务。未配置或配置非法应明确提示，避免静默连接错误后台。
7. **修改 BuildConfig.ApiUrl 影响不限于语音会话。** LoginService.BaseUrl 直接返回该值，其他账户和配置接口也使用它。需列清仍会请求哪些路径，决定本地替代、关闭入口或保留本地默认值；避免只实现一个 session 路由后，后台其余依赖持续失败。

## 建议实施与验收顺序

| 阶段 | 交付 | 实际验收出口 |
|---|---|---|
| 1 | 独立修改副本、原件备份和哈希、可复跑补丁脚本 | 原基线未变；补丁可重复生成；失败可恢复 |
| 2 | 本地模式与配置，前后端登录入口调整 | 干净应用配置下启动桌宠、不弹登录；设置/退出/重启正常；不能仅用已有登录缓存验证 |
| 3 | 独立端口 session/WebSocket 测试服务 | 客户端真实发起握手并进入 ready；断线/401/配置错误可观察；无不受控重连 |
| 4 | 固定文本＋固定 PCM 测试流 | 听到音频、角色动画实际运行、结束后回到待机；连续两轮正常 |
| 5 | 自有 LLM＋TTS；如需语音输入再接 STT | 真实输入产生真实输出，错误不伪造成功；凭据留在本地服务配置 |
| 6 | 打断与故障恢复 | 旧生成/TTS/音频/动画均停止、旧帧不能续播；下一轮正常，历史反映实际播放 |
| 7 | 自用发布包及配套文档 | 冷启动、重启、配置迁移、日志脱敏、哈希与回滚均验证；逐项标注仍需外网的依赖 |

先做以上最小链路，不能用返回 JSON 的测试桩证明真实模型、TTS、动画或完整免登录能力已经通过。未选模型/TTS 不妨碍固定音频与协议测试，但真实链路验收需要实际配置。

## 关于粘贴日志中的 503

日志明确显示实施工具调用模型时多次收到 `No capacity available for model gemini-3.8-flash-medium`。它说明这些模型请求没有成功，不是客户端自身抛出的错误，也不能证明网络、API 密钥或补丁有问题。本轮未查询该模型服务的当前容量。应从最后一个已验证步骤继续，不把重试日志当成实施进度。
