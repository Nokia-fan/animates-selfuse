# 原版手机版：记忆、日记与上下文的实际链路

> 2026-11-15后续：[MOBILE_PERSONAL_CANDIDATE_20261115.md](MOBILE_PERSONAL_CANDIDATE_20261115.md)。本机连续性已写入候选并有v10限定运行记录，修正版v11未完成设备回归，正式仍v9；不能把候选编译当全部能力通过。

2026-11-15。本轮只读追踪原APK 1.7.2的Java/必要smali、DTO和Room schema，对比当前自用源码。没有登录厂商、请求远端、读取用户数据库/密钥、调用模型或修改程序。下述“确认”是静态代码确认，不冒充原版在线行为验收。

## 可以确定的整体分工

原版手机版是厂商会话/数据服务的客户端：手机负责角色界面、输入/媒体、会话消息收发、记忆卡展示编辑、日记查询与已读；可见链没有把厂商的记忆提炼器、日记生成任务、模型上下文构造器一起交付在APK里。服务端实现、提示词、检索方式、触发间隔和历史保留规则仍是缺口。不能仅换Chat Completions地址就认为这三项已恢复。

需要纠正此前宽泛表述：原包确认有**记忆内容编辑/确认界面**，本轮具体追到的是引导流程的事实/简介确认；日记确认了读取、展示、分页和已读，未确认日记正文编辑接口。这些不等于已经获得完整原厂长期记忆和日记生成机制。

## 一、记忆：服务端事实卡，客户端高亮、编辑与确认

已追到的闭环如下：

1. 原Pipecat/RTVI服务端消息含 `onboarding.card`，payload定义 `card`、`stepId`、`facts`（列表）、`summary`（可选文本）。这是服务端下发结果，不是原厂模型系统提示，也不是已确认的滚动上下文摘要。依据：bq/e1.java、g1.java、lr/l.java。
2. mr/t0.smali把该业务事件交给sr/w解析，非空内容进入sr.j（MemoryReceived），由sr.o/sr.v管理记忆提示卡及编辑框；原会话ViewModel还保留待确认的OnboardingCard（W0）。
3. sr/w的Java方法反编译失败，本轮读实际smali确认：summary含 `<fact1>...</fact1>` 这类标记时去掉标记、提取正文并记录高亮范围；不走这条分支时，把facts用逗号空格连接、建立各片段高亮。sr/e是text＋highlights，标记可编辑。该操作是格式化服务器内容，不是手机调用模型提炼记忆。
4. 用户保存时，ap/g.smali读取并trim编辑框文本、拒绝空提交，发出sr.s（MemorySubmitted）；mr/t0.smali取待确认卡的stepId，并比较修改前后文本，未改变时传空编辑值，变化时交给会话提交链。出站DTO `onboarding.bio_confirm` 包含 `stepId`、`edited`、`facts`，通过 `client-message` 包装；依据bq/a0.java、b0.java、d0.java、w.java及jb/e.smali的提交转发。具体服务器如何保存/使用这次确认不在该客户端实现内。
5. sr/n.java中的15000ms延时最终关闭提示卡；它是UI显示计时，不能据此宣称“原版每15秒整理记忆”。

原设置和日记菜单也有Reset memory入口，文案提示删除对话与记忆；本轮未在线执行，不把警告文案当服务端实际删除、数据范围或保留期限的证明。没有定位到完整的长期记忆列表/向量库/自动提炼/检索注入算法，不能将引导facts编辑扩大成“所有长期记忆都在手机可管理”。

尚不能回答：原版是否由聊天LLM工具触发整理、是否按轮/Token/时间触发、如何更新冲突事实、是否向量检索、哪些记忆放进每次请求、各账户/角色的数据究竟怎样隔离。角色ID与页面路由是客户端线索，不足以证明服务器全部隔离策略。

## 二、日记：按角色从远端查询成品

原dq/k.java的反编译指令注释给出请求路径与参数：

| 客户端接口 | 已确认用途 |
|---|---|
| GET `/api/relay/{角色路径参数}/diary/v2` | 查询日记，支持 `before`、`limit` 分页 |
| GET `/api/relay/{角色路径参数}/diary/summary?tz=...` | 查询未读数、当前想法、相伴天数、连续天数等；tz为客户端提交的时区参数 |
| POST `/api/relay/{角色路径参数}/diary/read` | 以ids列表标记已读 |

HTTP GET/POST枚举同时用gx/t.java核对；不记录厂商认证字段、真实账户ID或token。上述接口未实际请求。

返回结构：

- `DiaryEntryDto`：id、title、body、emoji、image_url、read、created_at（gq/d.java）。
- `DiaryResponse`：persona_id、entries、has_more、next_before（gq/g.java）。
- `DiarySummaryResponse`：persona_id、unread_count、current_thought、days_together、streak（gq/j.java）。
- current_thought另有id、title、emoji、created_at（gq/a.java）；已读请求含ids（gq/m.java）。

因此手机会从服务端拿到已经写好的日记正文和元数据，负责翻页、展示和已读状态。`Chat more today to reveal a new diary entry`只是界面引导，不能推算具体对话阈值、每天几点生成或生成模型。summary接口的tz也不证明手机有定时写日记任务。配图URL不证明图像由手机生成。

本轮未找到这条功能链中的本地LLM写日记任务、每日触发器、原厂写作提示词或失败重试实现。不能把EXE自用版的每日02:00、每批12轮、重试策略说成原版手机版算法；它们是我们自己的实现。

## 三、上下文：手机发送当前输入，会话服务组织模型请求

确认的客户端契约：

1. 协商请求含characterId、可选sessionId、posthogSessionId、pushRefId（zp/j.java）。其中posthogSessionId是独立分析字段，不能与会话上下文ID混同。
2. 协商响应给出wsUrl、token、可选sessionId，并兼容ws_url/session_id字段名（zp/n.java）。手机随后经连接工厂/会话运行时和Pipecat服务交互（zp/a、kr/i、kr/z0等）。这里都是字段/代码，没有读取或输出任何真实令牌。
3. 文字提交是RTVI `send-text`，包含id、data、可选label；data明确只有content（bq/f0.java、h0.java）。音频/相机/屏幕走另外的帧与控制消息，不是客户端每次自己组一个完整OpenAI messages数组。

据此可判断：**已追到的原版会话链把模型上下文组织交给远端会话服务**。客户端没有在这些请求结构里传出我们自用版那种system＋最近N轮messages，也未在这条链中找到本地上下文裁剪/长期摘要注入的完整实现。

仍然未知：服务器放几轮原文、Token预算是多少、是否滚动总结、是否把日记作为上下文、如何搜索长期记忆、断线/换设备后的恢复范围和历史保存期限。可选sessionId支持会话关联这一观察，不证明全部历史在重连后自动恢复；onboarding.card.summary也不等于全局聊天滚动摘要。

本轮检查的 `AppDatabase_Impl` 和 `vp/a.java` 的Room业务表仅有telegram_bots（另有Room元数据表），没有日记/对话/记忆表。它支持“该Room schema不是完整聊天记忆库”，不能扩大为手机绝无其他缓存、偏好存储或内存历史，也不能据此单独证明所有数据均长期保存在云端。

## 四、我们当前预览与EXE自用版的区别

| 项目 | 当前手机自用预览 | EXE自用经验，可作为后续方案 |
|---|---|---|
| 短期上下文 | ApiClient在手机组system＋最近轮次＋当前问题；默认6轮/24000 UTF-8文本字节，超限移除最旧完整轮 | 同样按协议/轮次/字节预算构造，预算不是计费Token |
| 本机存档 | 每角色最多60条正常成对消息，即30轮；SharedPreferences存储，超过删除旧轮 | 有完整会话存档、成功轮ID和恢复/整理进度 |
| 长期记忆 | 尚无tool_calls/工具回执/提炼任务/检索注入 | 聊天LLM主动request_memory_summary，成功轮保存后排队，后台生成记忆/滚动摘要；是自用算法 |
| 日记 | 尚无生成、存储和页面接入 | 每日时点处理此前完整自然日和积压、持久队列/幂等/限次重试；是自用算法 |
| 记忆与日记外发 | 尚未实现相应资料管理与发送链，不自动复制Windows资料 | 生成调用与聊天引用分开许可；产物默认本机，摘要按版本批准 |

手机预览的通用系统提示是我们新增的自用文本，不是从原厂服务端恢复；原包没有通过换API就自动变成这套机制。后续可以保留原页面和消息形态，用自己的本地存档/模型工具/后台日记服务提供结果，代替缺失的厂商后端。是否采用相同触发策略、何时开启自动调用仍应按用户确认范围实施，本轮不启用。

## 证据与交接

关键源路径前缀为 `G:\animates\apk-reverse\03-java-source\with-res\sources`，smali位于同级 `smali/classes`。本轮对Java失败方法补读了sr/w、mr/t0、ap/g、jb/e的smali；仍未恢复厂商服务端算法，不用反编译成功代替功能验收。

源文件哈希、DTO字段/接口观察与产品未改检查位于 `work/android_mod/evidence/memory-diary-context-20261115/review.json`。同步HANDOFF/CHANGELOG、手机规格、迁移报告/STATUS/README与副本docs；后续时间戳文档包在outputs/20261115/mobile-memory-context，保留此前APK和文档ZIP，不重建/覆盖。
