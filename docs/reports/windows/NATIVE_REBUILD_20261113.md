# 原应用改造与问题复核（2026-11-13）

## 原方案与本轮处理

| 问题 | 原方案/发现 | 本轮处理 | 验收边界 |
|---|---|---|---|
| 讲话无响应 | 原 PTT 发 ptt.start、PCM、ptt.stop；旧桥接只接文字 | 配置 STT 和 WAV multipart /audio/transcriptions 适配；未配置解释性提示 | 用户暂无服务；本地 mock 通过，真实 STT 未验证 |
| 回复慢/空回复 | 默认预算 256，未传思考参数；DeepSeek 可能默认思考；旧错误仅开发面板可读 | 模型专属思考档案、Token 预算上限配置、空正文/长度提示；当前 DeepSeek 关闭思考 | 网关是否支持需真实交互验证，不能认定此即刚才无响应的唯一原因 |
| 人物不能缩放 | FrostedGlassBackgroundView.UpdateResize 在 Compact 要 contextMenuOpen；原 OnResizeEnd 保存分辨率/PlayerPrefs | 保留原方式，设置页加入 +/- 调用同一回调 | DLL 编译、部署、启动通过，实际按钮待用户验收 |
| 设置不能最小化/最大化 | App.tsx 只传 onClose；WindowControls 最大化禁用，最小化无动作 | 原 HandleChannel 增加仅 settings 页的本地通道；收起、当前显示器工作区最大化和还原 | 没改成新浏览器；收起可从右键设置恢复，窗口效果待验收 |
| 配置界面突兀 | 曾实现独立浏览器控制台，用户不接受 | 改用原 settings WebView、原宿主 API 中继、原色彩和底部选项卡 | 用户已确认底部选项卡、配置读取正常 |

## 协议与实现依据

- PipecatFrames：外层 4→内层 1 为 JSON Message；2→3/4/5 为 PCM/采样率/声道；5/6→3/4 为屏幕/相机图像及 MIME。FlushTailAndSendPttStop 的实际 IL 字符串已核对为 ptt.stop。
- 当前没有向模型声明 tools/functions，因此没有证据将无响应归因为工具调用函数反解错误。
- 当前模型 SSE 文本只消费 content；不会把 reasoning_content 读给角色。空正文或 Token 用尽记录可检查错误，不伪造模型答案。
- DeepSeek 档案使用 thinking.type enabled/disabled 和 low/high/max；OpenAI 兼容档案使用 reasoning_effort 和 max_completion_tokens，省略温度；默认兼容档案不传思考字段。档案按 endpoint+model 保存。各模型/网关可能只支持部分档位，不宣称普遍兼容。
- 官方依据：[DeepSeek thinking](https://api-docs.deepseek.com/guides/thinking_mode/)、[OpenAI Chat Completions](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create)。第三方网关与官方不一定一致。

## 已执行验证

25 项本地回归通过：原形状二进制文字、多轮参数、首段音频先于模型结束、取消/TTS 失败收尾、真实 localhost SSE/nonstream、配置/密钥、角色隔离、日记 CRUD/快照、实际请求双许可过滤、自有 TTS 模拟音频、视觉默认关闭/仅一轮附图、STT 真实 multipart 本地桩、思考协议隔离及空正文提示。所有本轮模型验证均使用 mock，没有新增付费调用。

Windows PowerShell 5 编译窗口 helper 并部署 DLL，重新启动精确改造路径，通过 boot＋本地 WebSocket。自动化工具未列出 Animates 透明窗口，未用浏览器或自建 UI 自动化绕行；实际窗口按钮请按用户反馈验收。原始日志不打包，脱敏摘要和二进制哈希见交付目录 verification.json。

## 更深改造进度与缺口

- 提示词、手工日记/记忆、双许可、本地版本快照已实施；原厂隐藏提示词未知。默认仅本机；不是自动记忆系统。
- 本地角色 catalog 仅提供现存 Yuki/Nixie；未验证切换，额外 Ani 等资源未接入。
- 视觉/STT 配置和适配已准备，默认关闭；每来源一帧/下一轮，音频 PTT 内存最多30秒。连续 VAD、完整视频通话、QQ/Telegram、搜索和电脑控制未实现。
- 原更新回调改本地完成、特性轮询/部分遥测初始化已停用；第三方登录残留与远程资源仍需迁移，没有完成全面厂商出站验收。
- 字幕此前未显示，错误转录事件也可能受原 UI 显示逻辑影响，须现场验收。/api/local/status 可查看阶段和输入帧计数，不包含正文/密钥。
- 本轮启动配置编码错误曾回显密钥；修复采用 UTF-8 和脱敏异常，建议轮换。文档/打包不收录凭据。
- 单独重载桥接后，原客户端出现未自动恢复连接；精确重启后 WebSocket 恢复。API 页增加调用原 RECONNECT_NOW 的“重连角色”，实际点击效果尚未验收。

## 后续顺序

先验收窗口缩放/收起和文字响应，再填入用户未来提供的 STT/视觉服务做视频最小验证；随后逐项迁移角色资源、连接器和网络交互。每项以实际测试为完成依据。
