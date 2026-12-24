# 原版提示词与日记/记忆触发复核

日期：2026-11-13。当前依据是恢复的 Windows 1.1.2 C#/WebUI 代码及已导出的文本资源；Android 1.7.2 仅作旁证，不视为同版本实现。此次没有登录厂商服务、调用模型、修改运行配置或二进制。

## 结论与采用原则

用户要求各种提示词与流程优先采用原版。已写入根 AGENTS.md，适用于角色、情绪、日记、记忆等后续改造。只有找到原文、可追溯来源及实际用途，才作为原版模板接入；同时保留用户指定的本机保存和双发送许可。现有 local_store.TASK_PROMPTS 与 local_reflection.py 均为自制实现，不是恢复的原厂提示词。

目前没有找到足以直接替换这些模板的原厂模型提示词。不能把空缺补写后称为还原，也不能从 UI 文案/演示日记反推原厂提示词。没有证据证明原版每六轮生成、每日定时生成，或由聊天模型主动调用长期记忆写入工具。

## 可复核证据

| 来源 | 实际观察 | 证据限度 |
|---|---|---|
| reverse/03-webui-source/src/shared/api/diary.ts:1 | 注释写明日记由 memorizer 在 conversation flush 后写入，并经 animate-server relay.ts 提供 | 是恢复客户端中的设计说明；未取得服务器实现，不知道 flush 的触发条件、频率及生成提示词 |
| 同文件 getDiarySummary、DiarySummaryDto | 返回未读数、当前想法、相伴天数、连续天数；tz 用于按当地日历计数 | 日期统计不等于每日生成任务；summary 路由不等于客户端执行 LLM 总结 |
| renderer/diary/useDiary.ts | staleTime 为 30 秒 | 是前端查询缓存有效期，不能当生成周期或后台轮询频率 |
| renderer/onboarding-memory/App.tsx | 接收 onboarding-memory 的 summary/facts，用户编辑确认后发 ONBOARDING_MEMORY_RESULT；头部注释关联 onboarding.bio_confirm | 可以恢复引导阶段记忆卡确认流程，不能推广为全部长期记忆生成规则 |
| renderer/onboarding-memory/markers.ts | 解析 factN 标记，给事实片段着色，去标记后供编辑 | 处理服务器输出的展示格式，不是生成事实的提示词 |
| reverse/02-managed-source/Assembly-CSharp/PipecatConversationController.cs | 接收 onboarding.card；IgnoredEventTypes 包含 debug.memory | 收到事件不等于客户端具有 memorizer；忽略调试事件也不是写记忆工具实现 |
| 同目录 AccountService.cs | 读取 /api/relay/{character}/memory-count、DELETE 角色 relay 重置 | 证明客户端委托服务端读取/重置记忆，不提供生成提示词与写入触发条件 |
| apk-reverse/02-managed-source/Assembly-CSharp/AccountService.cs | 有 ResetMemory/FetchMemoryCount 方法元数据，方法体 throw null；ISIL 有恢复/定位局限 | 仅旁证接口存在，不是可运行 Android 算法，也不能用其不完整反编译反推提示词 |

## 检索范围及限制

已检索 Windows WebUI shared/renderer、Windows 会话/账户核心、Android Assembly-CSharp 与对应 ISIL 的提示词/记忆生成关键字。导出资源中，按 TextAsset 或 .json/.yaml/.yml/.txt 且小于 4 MB 筛选：Windows 2633 文件、Android 31 文件，未匹配 system prompt、memorizer、conversation flush、write_memory、save_memory、diary prompt 或 you are Ani/Yuki 这些模式。

该有界文本检索不覆盖未导出的二进制、压缩/加密数据、其他语言措辞、所有动态下载内容或服务器配置，因此结论是“在此范围未找到”，不是“原版没有提示词”。原服务端 memorizer、会话 flush 调度及提示词仓库仍缺失。下一步如获得对应服务器源码或可追溯的官方配置，先验证用途与版本，再决定替换；不凭推测改成日历调度或模型工具调用。

## 当前运行行为及本轮验收更正

- 六轮是自制自动整理的默认间隔；auto_reflection 默认 false。本轮没有改变用户当前配置，也没有新增自动请求。手动整理仍是本地替代功能，不能称原版恢复。原实现实际只取当前角色最近最多六轮已完成会话。
- 用户最新确认：原底部绿色麦克风模式有字幕且自动回复。此前“真人连续语音待确认”已经过时，本报告更正该项。识别准确性、长时稳定性及自然打断未因此通过；当前仍在角色发声期间暂停识别。
- 本轮只有调查、规则与交接文档更新，不改 DLL、资源或桥接执行逻辑，不重启客户端，不重复执行此前 48 项程序回归。此前测试仍是对应旧代码的历史证据。
- 本轮文档同步到 work/mod_workspace/docs，并提供独立文档 ZIP；不改写旧安装器及历史归档。
