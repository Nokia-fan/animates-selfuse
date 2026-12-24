# 原Windows主动接话与通知设计追踪

后续实现：本报告保留调查时点；同日已新增自用调度，当前状态见[FOLLOWUP_IMPLEMENTATION_20261114](FOLLOWUP_IMPLEMENTATION_20261114.md)。下文“尚无调度”描述调查时状态，不再作为最新实现结论。

日期：2026-11-14。仅静态追踪原Windows代码，不修改运行程序，不触发角色说话或通知，不调用模型。本报告补充并优先于PROACTIVE_NOTIFICATION_AUDIT_20261114中Windows线索不足的概述；未恢复原服务端。

## 核心结论

原Windows客户端有明确的服务端“follow-up chain（后续接话/追问链）”设计线索，不能仅描述为被动请求→回答。原源码注释说明打字开始会暂停该链、停止打字后允许重新启动；实际客户端有typing事件上报以及主动接收服务端回复的展示路径。**客户端配合该设计已有证据，服务端触发算法和原Windows实际行为尚未验收。**

不能据此声称它每天定时问候、长期无人操作会自主思考，或在程序退出后会推送Windows系统通知。客户端源码没有提供后续链的触发间隔、次数、LLM提示词、个性化规则等服务端实现。

## 分层设计与证据

| 层次 | 追踪结果 | 原始来源 |
|---|---|---|
| 用户活动感知 | 文字变化触发typing.start，停止约2秒/清空/关闭时触发typing.stop；注释明确开始暂停follow-up链、停止允许重新启动 | reverse/03-webui-source/src/renderer/shared/lib/typing-signal.ts:3、25；src/shared/msg.ts:331；src/renderer/shared/components/InputCore.tsx:453 |
| 服务端会话调度 | shared/msg.ts注释指向Turn Manager user_active/user_inactive；typing-signal注释提到服务端typing_activity.py。这里只是设计说明，未取得对应服务器文件 | src/shared/msg.ts:336；typing-signal.ts:6、28 |
| 回复接收 | Pipecat.ProcessJsonText解包server-message，再处理response.start/done、bot-tts-text、bot-transcription和effect.start。response.start路径不要求先有本地提交；会话锁定/用户正输入时有抑制/打断逻辑 | reverse/02-managed-source/Assembly-CSharp/PipecatConversationController.cs:862、1269、1305；音频帧门控:811 |
| 语音/动作呈现 | Audio帧要求有效currentResponseId且未被打断，进入OnRealtimeAudioDelta；effect.start调原SceneEffectsController；文本事件传给OnCharacterTranscriptDelta，再经WindowsUIController送原UI字幕 | PipecatConversationController.cs:811、903、1096；WindowsUIController.cs:1591；ElectronProcessManager.cs:1352 |
| 本地引导问候 | 进入OnboardingRight且未播过时PlayHello；OnboardingYukiAudioPlayer播放helloClip并走原音频动画。能在用户开口前问候，但这是本地预录片段，不证明LLM自主生成 | WindowsAppLoop.cs:105–136；OnboardingYukiAudioPlayer.cs:32；renderer/onboarding-hotkey/App.tsx:49–55 |
| 引导提示/记忆卡 | 收到onboarding.highlight/card后交UI；属于新手引导消息，不等同于通用主动聊天策略 | PipecatConversationController.cs:1023、1180附近；WindowsUIController.cs订阅OnOnboardingHighlight/Card |
| 日记新消息提示 | useDiaryUnread从原relay查询日记，CharacterHeader显示UnreadBadge及最新未读情绪，点击打开日记 | renderer/diary/useDiaryUnread.ts:30；renderer/context-menu/CharacterHeader.tsx:39、73 |
| 托盘 | SystemTrayIcon维护托盘左/右键和恢复主窗/菜单。WindowsAPI的NOTIFYICONDATA只有图标、回调、tooltip等字段；创建uFlags=7，换角色图标uFlags=2。此路径没有气球通知正文/标题字段，也没有Toast投递调用 | SystemTrayIcon.cs:8、24、49；WindowsAPI.cs:1496、1601、2569 |
| 账户后台事件 | AccountAgent socket主要同步余额、权益、使用上限；输入框LimitNudge等属于额度/锁定功能提示。不能把该WebSocket叫作角色主动消息通道 | src/shared/api/account-agent.ts:1；renderer/input/InputNudge.tsx:1 |

这些结论来自原恢复源码，有些依据是原注释，不等于服务器实现或真实行为。尤其WebUI中的“unprompted greeting”应与本地helloClip结合看，不能仅凭注释判为云端生成。

## 原设计可复用的部分

原交互方向是：客户端报告用户活动→服务端决定是否继续接话→通过同一语音WebSocket发送回复/音频/情绪→原角色和字幕呈现。若自用版后续接主动性，可沿用这条原有接收/播放路径及打字/说话抑制，不必另开突兀通知窗口。这里是基于接口的实现建议，不是已经写好的主动调度功能。

当前自用版虽已有回复、情绪和打字/等待动作适配，桥接仍只为已排队用户输入启动run_turn，没有复现原服务端follow-up调度。新日记每日任务及LLM记忆工具只负责本机整理，不自动变成主动消息。Windows Toast、免打扰、主动表达许可、触发/预算和待发去重也未在本轮新增。

## 验证范围

核查Windows托盘、Pipecat协议、字幕中继、引导音频、打字活动、日记角标及账户socket；未启动原厂账户、未调用原服务端、未测试Toast/用户空闲主动接话。没有新运行测试，调查无需重建二进制。HANDOFF、CHANGELOG和副本docs同轮同步，历史ZIP不覆盖。
