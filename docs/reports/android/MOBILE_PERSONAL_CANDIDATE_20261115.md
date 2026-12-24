# 手机版记忆日记候选：逻辑验证与未完成回归

2026-11-15。**正式手机仍697409/v9；697411/v11是已构建、未完成设备回归、未部署的候选**。当前阶段记录优先于旧未实现/旧候选时点，不能把v10回执标成v11通过。

## 本轮实现与来源

在原自用应用手机功能菜单增加分角色本机记忆/日记、未读、滚动摘要预览与版本许可、条目编辑/修订/删除、自动策略、任务与重试、自用模板入口。PersonalPolicy/Store/Dialogs/Tasks/JobService与MemoryConversation，接入ChatStore/ClientConfig/ApiClient/SelfUseActivity；build.py加入受BIND_JOB_SERVICE保护的系统应用任务及接收启动所需许可。没有全局Windows任务或开机看屏幕。

沿用EXE自用memory_tool.py、conversation_archive.py、local_store.py/local_reflection.py和MEMORY_DIARY_VISION_POLICY_20261114的已证实分工，模板不是原厂隐藏提示词。原手机服务端生成/检索/调度仍未知，不能以此声称恢复。

自动整理/日记/分享默认全关。后台生成启用时明确会向确认的API地址＋模型发送未整理的完整归档聊天和先前滚动摘要，换目标须重新确认；不读取/导入桌面私人资料。普通聊天引用仍须总许可＋逐条许可，摘要须批准当前版本；修改、追加、摘要更新撤销旧批准，陈旧编辑不能覆盖新版。条目/提示词/任务按角色隔离。字节预算仍是UTF-8文本字节，不是计费Token，不暗中增加摘要调用。

一个已知空参记忆工具，一次续答，保留reasoning_content；工具仅回执归档后排队。最终完整回复存档时同事务写入记忆目标，不由正文、固定轮数、截断或失败触发。后台独立生成summary/memories和diary，最多12轮/约10000原文字节一批，每worker最多4项，每项最多3次后等待手动重试。按UTC+8完整自然日，默认02:00，系统最小15分钟条件调度/前台补做，不承诺准点、强停或长期常驻。旧legacy_迁入时间不冒充原聊天日。日记同日追加，旧许可撤销，已删日期不自动重建。

ChatStore升schema2，保留messages/meta/personas/scratch，新增7张personal表。升级前在应用私有files/schema-backups/v1保存DB及存在的sidecar，所有复制完成后写标记；备份失败阻止升级，不删历史。只保证该首次快照，不冒充任意后续状态回滚。清角色聊天同时清其摘要/进度/请求/任务，明确建立的条目保留。

## 实际验证，严格分版本

v10候选 SHA 686a15468645c3139a10fe977aae7887c9ff783bd530f2ea2b6c6036f00cc0c7，未部署正式应用。证据work/android_mod/evidence/acceptance-20261115-181252：

- 真实v9 schema1虚构库→v10 schema2：7项断言通过；旧聊天/人设/草稿保持，私有备份可打开、版本1、原轮次存在、integrity_check=ok，新7表存在。
- 存储/许可37项，工具协议38项/24合成请求，Android后台worker6项/2合成请求，实际Activity聊天按钮→工具→归档→后台记忆3项/4合成请求通过。总计30合成请求；未知工具/参数、第二次工具、截断、503、坏JSON、预算、取消均不假排队；续答实际保留reasoning并明确pending。
- 策略UI实际可访问；最初截图无buffer失败保留，后续截图成功且实际看图，默认三个开关均关、目标/许可/调度说明可见。未因用户不方便还原窗口而索求额外操作。
- 自有API只发送固定虚构人物资料，记忆工具和一次续答成功，独立日记生成并提交；记忆模型返回JSON对象summary空字符串/memories空列表，本机非空摘要校验拒绝，整项未通过。结构诊断确认空字符串长度0/记忆数0；没有发正式应用历史，没有把API Key或完整模型正文写入报告。

v11修正上述真实失败：空摘要＋空记忆可作为“没有可靠新资料”成功检查，保留已有摘要并完成进度，不编造条目；非空记忆仍须摘要。新增保留旧摘要/非法非空记忆校验，以及真实模型任务的检查回执，**尚未在v11设备运行，不把代码/编译当回归通过**。桌面现有conversation_archive.py也有非空摘要校验（静态观察），本轮没有擅自改桌面或声称桌面复现。

## 当前产物、阻塞和复现

候选v11 APK：work/android_mod/outputs/20261115-184439/Animates-selfuse-release.apk，619431334字节，SHA-256 `738bfd2bf20b47f6b9214684ee10305843f59b1bca17ae750985885c0f11f22c`。JDK21/API36/BuildTools36.1/Apktool编译、v3签名、16K对齐、原170成员与新增Android资源保真通过。独立验收clone `work/android_mod/evidence/acceptance-20261115-184516` 四DEX/184运行成员与候选一致，protected正式包仍v9；clone已构建，未完成安装/回归。

模拟器曾系统服务超时/进程未附着，重启后v10上述测试成功。随后在v11主机大构建同时降级安装619MB测试APK时断联，安装返回1，不能当成功；只清了独立validation UID的虚构数据及临时凭据，未清正式/原版数据。检查发现虚拟机进程退出，原因未确认，不能把关联推测成I/O/内存根因。之后构建/安装串行，重启本实例后仍启动慢/ADB缺失，未改Windows安全/虚拟化设置。用户当前不方便手动还原窗口，允许先继续逻辑验证；桌面自动化激活两次超时后停止输入。等待环境可用再验，正式包不冒险覆盖。

下一步：检查实际QA安装版本，必要时只重装QA v9、memoryseed建立schema1；同签名安装v11，跑verify_personal.py的memorymigration/personalstore/memoryprotocol/personalworker/personalchat/personalui，再verify_personal_live.py（仅虚构资料）和适当基础回归。通过后才运行finalize_acceptance并deliver_personal生成正式v11源码文档配套ZIP。任一未过不得把该候选当已验收。构建入口tools/build.py --release；构建依赖现有G盘baseline四split、private本地签名、完整Android资源与patched catalog及工具链，不随源码文档ZIP分发，不能声称完整Unity工程已恢复。

备份backups/verified-v9-20261115-1735、candidate-v10-20261115-1841；v9 APK与支持包outputs/20261115-165317保留。TTS/STT按用户最新选择已在正式v9补独立配置入口/密钥加密/模拟协议和实际JNI音频链；真实语音服务尚未提供，真人麦克风/听感未验。真机/Android15+、长期省电、独立视觉设置、连续屏幕/相机/自然双工/主动接话仍未完成，不因本轮而称全功能复原。所有新增工具/缓存/临时G盘。

平台依据：[Android JobInfo.Builder](https://developer.android.com/reference/android/app/job/JobInfo.Builder)、[SQLiteOpenHelper](https://developer.android.com/reference/android/database/sqlite/SQLiteOpenHelper)。
