# 客户端功能总表与继续实施结果

日期：2026-11-13，Windows1.1.2自用改造副本。依据是原窗口/设置/协议、当前代码、用户反馈与本轮真实原生执行。不是Android1.7.2全功能清单，不包含原厂服务端源码。下列26项为功能分组，不是源码覆盖率。

## 本轮实际做成的内容

- 对8个角色逐一调用原角色回调，确认实际已初始化场景；对5种视图等待原PiPController过渡结束（Steady）与已应用模式，再检查真实窗口几何。已恢复测试前Ani/透明模式。画中画300×450、放大1920×1008；未据此称所有角色动画、主题、多屏或DPI视觉完全验收。
- 角色/视图设置改为原生执行回执；修正模式值先变化、淡入淡出尚未完成就误报成功的问题。回执仅允许8角与5视图，不接任意脚本。过期/取消的未消费指令会清理。
- 原设置新增“连接器”“功能核对”，导航可横向滚动。清单来自client_features.json，随版本交接；配置不回显Token。
- Telegram实现自有Bot私聊文字：getMe验证、getUpdates轮询、消息分片、独立私聊上下文、白名单、错误反馈、偏移持久化，首接跳过积压。原managed-bots/status和init接本机状态/深链，未连接不再返回空成功。已有Webhook/其他轮询产生409时明确报告，不自动删除Webhook。
- QQ实现OneBot v11 HTTP私聊文字：HMAC-SHA1事件签名、私聊白名单、5分钟事件时效、持久去重、独立上下文、自有模型及send_private_msg回执。消息用text段发送，防止回复被当作CQ操作。队列有界，不处理群聊/多媒体，不安装或登录QQ。
- Telegram与QQ默认关闭，没有复用其他项目身份或密钥；真实账号未接入，因此仅完成代码和mock契约验收。外部聊天不读取桌面会话、日记、记忆，仅使用配置角色的已启用persona/style/emotion模板。回复会调用自有模型，开启后的平台通信由用户配置驱动。
- 发现原“重置记忆”之前落到空响应，补原memory-count和DELETE relay到本地记忆软删除/版本快照、角色会话与待整理任务清理；保留日记与角色提示词。保持原确认弹窗。本轮只用临时fixture验证，未删除用户真实数据。
- 未实现接口改为明确501，避免空JSON被当成功。65项回归通过，JS语法及11项原生IL契约通过，原NoOp追踪器与Unity兼容程序集保留。

## 真实模型与延迟复测

最终网关恢复，模型列表HTTP200（3个模型），用两条明确标注为测试的短消息，实际调用当前deepseek-v4.1-flash，使用本机TTS向连接的Unity客户端推送音频。首次首字6069ms、首音频7071ms（TTS首段989ms）；第二次首字1628ms、首音频1654ms（TTS首段25ms）。两次朗读长度6180/4634ms，全部发送12808/5885ms，后者含朗读时长，不能拿来算模型TPS。早先连接失败与恢复共同表明链路波动，不能从两次样本保证稳定速度。

第二条开心测试由模型选择excitement，原Unity活动特效列表在09:49:28Z记录excitement，随后清空。证明真实模型→情绪标记→对应语音段→原特效的链条通过一次，不等于所有情绪选择和角色表现验收。固定测试正文、真实用户正文、密钥不进入证据包；只保存分段计时和特效ID。增加原API页读取已保存网关模型列表入口。实测首条TTS启动约989ms后，已将本机TTS工作进程移到桥接启动阶段预热；新隔离200ms模型测试首音频345/211ms，不额外调用网络模型。此处有两次正常自有模型请求，不是购买服务，实际调用费用未核算。

## 客户端功能清单

| 功能 | 当前状态 | 限制与实际范围 |
|---|---|---|
| 8个角色选择与资源 | 8角实际初始化通过 | Yuki、Ani、Mika、Nixie、Bot、Raccoon、Jareth、Valentine已逐一加载，原生快照确认实际场景；未逐角验收全部动画和主题。 |
| 透明、背景、画中画、全屏、全息 | 5种原生过渡与实际窗口实测通过 | 等待原PiPController的Steady状态和已应用模式；实际画中画300×450、放大1920×1008。多屏/DPI和视觉质量仍待验收。 |
| 缩放、四角拖动、设置最大化 | 用户已确认 | 沿用原缩放回调和保存机制；人物收起/恢复入口仍待逐项验收。 |
| 文字聊天、上下文、字幕 | 本轮真实模型→语音→客户端通过 | 网关恢复后两条真实测试首字6069/1628ms、首音频7071/1654ms；网络/排队仍有波动，不保证固定时延。原配置页可读取已保存网关模型列表。 |
| 按住说话、连续麦克风 | 用户已确认基本链 | 有临时字幕和自动回复；当前本机识别不够准确，连续模式半双工。 |
| 云端语音识别 | 已接适配；待凭据与真人验收 | SenseVoice预填、OpenAI兼容与Azure短音频，用户稍后填写密钥；云端最终识别当前非真正流式。 |
| 本机/在线语音合成 | 已实现并有合成实测 | 本机微软语音用于低延迟；Edge、自有语音API及失败兜底可选。原厂角色音源未恢复。 |
| 说话口型与身体动画 | 原推理路径保留 | 原音频驱动推理继续使用；全部角色视觉效果和与原版等价程度未全面验收。 |
| 监听、打字、等待动作 | 用户已确认 | 复用已有角色状态；这类动作和语义情绪分开处理。 |
| 语义情绪、气泡、粒子 | 真实模型选择→Ani原生特效一次通过 | 本轮开心测试由模型选择excitement，Unity活动列表确认并自行清空；全部角色/复杂语义质量仍未全面验收。 |
| 自然打断/双向同时讲话 | 未完成 | 目前有手动取消与原打断路径，连续模式发声时暂停识别，不能称全双工。 |
| 麦克风/扬声器/摄像头选择、音量 | 原UI与宿主保留；待全面实测 | 未擅改设备。需要逐设备验证选择、试听和重连后的保存。 |
| 快捷键、展示区域快捷键 | 原UI与宿主保留 | PTT已使用；其他自定义组合键、冲突及持久化尚未全部验收。 |
| 语言、主题、角色音乐、外观 | 原UI与资源保留 | 未逐一验证所有语言、节日主题和角色配套资源。 |
| 直播隐私、开机启动 | 原UI与宿主保留 | 本轮不为测试改系统启动项；直播窗口隐藏/捕获行为需实际场景验收。 |
| 相机视觉/原视频通话 | 未完成端到端 | 图片帧与视觉API适配已准备，缺视觉模型配置和完整通话验收。原入口并不等于视频理解可用。 |
| 展示区域/屏幕理解 | 未完成端到端 | 原选区入口保留，缺真实视觉服务与截图理解实测；未自动抓取或发送屏幕。 |
| 提示词编辑 | 自有扩展已实现 | 全局、角色、风格、情绪与整理任务模板可编辑；原厂服务端隐藏提示词未恢复。 |
| 日记、记忆编辑与整理 | 本地替代已实现 | 本地CRUD、已读和手动/可选自动整理；双许可发送，原memorizer、长期检索和日记配图未恢复。 原生重置按钮已接本地记忆计数、软删除与会话清理，保留日记和角色模板。 |
| Telegram | 本机私聊文字适配已接；待账号验收 | 自有Bot Token、私聊白名单、独立上下文、原菜单状态桥接；未配置默认关闭。语音/图片/群聊未接。 |
| QQ（用户扩展） | OneBot私聊适配已接；待真实桥接验收 | 签名HTTP事件→白名单私聊→独立上下文→自有模型→OneBot发送回执，重放/重复防护；默认关闭，不安装或登录QQ。群聊/多媒体未接。 |
| 联网搜索（用户扩展） | 未实现 | 普通模型回答不等于联网；尚无搜索工具调用与结果来源链。 |
| 电脑控制（用户扩展） | 未实现 | 原窗口操作不等于通用电脑控制；尚无应用操作工具链与回执。 |
| 连接恢复与诊断 | 本机恢复实测通过 | 本地恢复钩子、分段计时、识别与连接错误提示；长时稳定性仍需验收。 |
| 厂商账户/订阅/支付/云更新 | 自用版不复刻厂商服务 | 自用API不需要厂商账户；不修改厂商账户、额度或支付系统，原包不自动套用厂商更新覆盖本机改造。 |
| 独立安装和跨电脑迁移 | 未完成 | 当前仍依赖相邻Python环境、基础运行时、WebView2及本机语音组件，尚非验证完整的独立安装器。 |

## 原版依据与边界

来源：reverse/03-webui-source/src/renderer 下context-menu/App、BottomActionButtons、CharacterHeader，settings/PreferencesPane、CompanionPane、ResetMemoryRow，input、plus-menu、view-mode-popup、diary、onboarding-memory、agent-bridge；renderer/shared/bridges/CharacterControllerBridge与api/character-controller-agent；reverse/02-managed-source/Assembly-CSharp下WindowsUIController、PiPController、FrostedGlassBackgroundView、TelegramStatusService、TelegramLinkService、AccountService和PipecatConversationController。

agent-bridge是云端角色状态/额度桥接，不等于通用电脑控制。原加号菜单注释中的“Send file/Send image”是扩展示例，不能据此算出厂已启用附件功能。原角色/语音资源保留不代表全部服务器功能已经搬到本地。厂商账户、订阅、支付和云更新不在自用等价实现范围；不更改厂商权益。

协议依据：[Telegram Bot API](https://core.telegram.org/bots/api#getupdates)、[OneBot HTTP事件上报与签名](https://github.com/botuniverse/onebot-11/blob/master/communication/http-post.md)、[OneBot发送私聊API](https://github.com/botuniverse/onebot-11/blob/master/api/public.md)。均只用了本机模拟服务验证，无真实外发消息。

## 运行、配置与未解决项

根启动器启动mod_workspace，原设置底部进入连接器。Telegram需自己的BotFather Token与允许的私聊chat_id。QQ需现成OneBot HTTP服务、允许回复的QQ号及事件签名secret，上报到http://127.0.0.1:18081/api/integrations/onebot/events；两边secret相同。Access Token和secret只填本机配置，不发到聊天。先支持私聊文字，不承诺群聊、语音/图片或厂商托管机器人OAuth完全等价。

两种连接器为避免断线歧义造成重复外发，都在处理前记录消费/去重信息，发送失败不自动重试。因此崩溃窗口或发送失败可能丢失该条回复，界面会记录错误；不是可靠消息队列或严格exactly-once交付。聊天历史仅内存。持久元数据在mod_runtime/telegram-offset.json和qq-receipts.json，不随交接包发布。

待完成：真实云端识别准确率/流式识别；真实视觉与视频通话/屏幕理解；自然打断/全双工；原角色音源和全部角色动作主题的逐一体验；日记配图、成熟长期记忆检索；QQ/Telegram真实平台及群聊多媒体；联网搜索与通用电脑控制；跨电脑独立安装。早先自有网关连接失败，最终模型列表和两次真实聊天已恢复；仍有6秒与1.6秒首字波动，不保证长期稳定。新的设置和接口不改变这些未通过结论。

## 产物和恢复

代码：work/native_control.py、telegram_connector.py、onebot_connector.py、client_features.json、bridge_engine/http/settings.py、local_store.py、native-settings/LocalRuntime.cs、LocalWindowActions.cs、local-settings.js/.css，测试test_feature_closure、test_onebot_connector、verify_native_features。恢复目录work/feature-closure-backup-20261113-171904与此前runtime-depth-backup；原安装器和extracted保留。

helper仍以Windows PowerShell5运行compile_runtime_depth.ps1编译，11项IL检查通过。启动器核对具体客户端/桥接身份后重启，不杀未知监听器、不加全局任务。全部新增源码、证据和缓存位于G盘，无新模型或依赖下载。本轮新文档/证据包不包含bridge_config、数据库、原始用户日志或真实平台身份；不是完整安装器。
