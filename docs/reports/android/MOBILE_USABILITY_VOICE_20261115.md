# 手机版自用流程、换装与语音API入口

> 2026-11-15系统功能后续：[MOBILE_SYSTEM_FEATURES_20261115.md](MOBILE_SYSTEM_FEATURES_20261115.md)记录v9实际PiP/本机通知/授权单帧明确发送、自有模型固定图识别和八角色重建；优先于下方旧未实现时点。真实语音/真机/完整后台及记忆日记等仍欠。

2026-11-15，1.7.2-selfuse.7 / 697407。本报告优先于此前“换装未接UI、截断/重入问题未修”的调查时点；历史记录保留。APK：work/android_mod/outputs/20261115-160308/Animates-selfuse-release.apk，619337126字节，SHA-256 `acb6f0654d450115957bd3e57e8a06c2d17da885a6c38bc25aa59bdb40d32129`。同目录配套Animates-android-selfuse-v7-support.zip。本轮沿用原8角色/场景/衣发资源与JNI推理，新增Android自用界面/业务，不冒充原厂完整界面或服务端方案。

## 实现

- 12件服装、8个独立发型对象对应16种有效组合，包含默认项；原JNI串行换装、真实成功回执后保存，切角/冷启恢复和恢复原场景默认。Nixie第二件仅有登记ID、无对应对象，明确禁用。没有修改厂商权益或支付服务。
- SSE/JSON的length等非正常结束明确保留为未完成，不自动归档成功；本机待处理区可跨进程恢复，用户点“继续生成”才追加请求，或明确保存未完成。普通启动Intent不再取消当前聊天。
- SQLite完整聊天档案，不再为显示/上下文窗口删除历史；默认显示60条可加载更多，模型上下文仍独立按轮数/UTF-8字节预算。旧SharedPreferences按角色事务导入一次且保留源文件；消息对pair_id幂等、草稿/未完成内容本机保存。旧资料原无时间戳，迁入时间不能当原聊天日期。
- 补修普通未发送草稿切角前未保存的问题，切角/私有配置重载/后台/重启先保存当前输入，两个角色隔离及新进程恢复另测。
- 每角色自用人设可编辑，实际随对应角色请求发送；空白使用通用模板。原厂服务端人设/记忆日记提示词没有恢复，不把自制提示词称原厂。
- 独立TTS/STT地址、模型、加密密钥配置；TTS音色/语速/WAV或裸PCM16/采样率，STT语言。默认关闭，两者不借用LLM或Windows语音Key。保存设置本身不发请求并停止旧播放。密钥Android Keystore AES-GCM，本机私有目录，APK/交接包不带Key。
- 兼容POST /audio/speech与POST /audio/transcriptions multipart。HTTPS（本机回环测试可HTTP），禁止重定向，有限大小/等待，错误不回显凭据。WAV限16位PCM、1–2声道、8–48kHz；归一到24kHz单声道PCM16，经原角色身体/表情推理与真实音频回调交给AudioTrack播放。当前为完整回复TTS，尚非EXE分句流式TTS。
- 自动朗读默认关闭，仅前台完整回复且开启后调用；手动朗读最近完整回复。按住录音最长30秒，STT结果填输入框，不自动聊天；后台/取消停止录音与朗读。提供原推理停止、音频焦点、迟到音频抑制和播放状态释放。
- 原场景失败/超时清理本地忙标志并阻止并发加载；显式卸载重试。新增私有:recovery进程重启角色：只杀同UID旧主进程、重新打开本应用，不清资料。

## 实际验证及范围

证据目录：work/android_mod/evidence/acceptance-20261115-160621，独立.validation包四DEX及184运行成员与正式候选一致。测试均固定虚构数据/本机合成服务，原版四split及桌面保留；正式包同签名覆盖，现有角色显示历史哈希/API字段哈希/Key遮蔽非空保持，关闭调试/run-as拒绝，验收包及探针卸载。

本轮结果（同名最新项；完整历史失败保留在回执）：

| 检查 | 结果 |
|---|---|
| installed_release_and_original_fidelity | 通过，40.93秒 |
| fresh_launch_without_vendor_login | 通过，35.28秒 |
| unicode_sse | 通过，7.17秒 |
| complete_turn_context_window | 通过，25.08秒 |
| four_reasoning_profiles | 通过，25.88秒 |
| nonstream_json | 通过，5.28秒 |
| http_errors_no_purchase_route | 通过，28.66秒 |
| broken_streams_no_archive | 通过，14.39秒 |
| redirect_not_followed | 通过，7.32秒 |
| byte_budget_before_network | 通过，14.52秒 |
| cancel_late_reply_then_next_turn | 通过，23.36秒 |
| switch_role_cancels_and_isolates | 通过，33.63秒 |
| settings_and_encryption | 通过，9.43秒 |
| request_survives_new_launcher_intent | 通过，33.25秒 |
| truncated_pending_persists_until_explicit_save | 通过，24.06秒 |
| truncated_reply_explicit_continuation | 通过，10.99秒 |
| per_character_persona_ui_and_payload | 通过，45.33秒 |
| instrumentation_drafts | 通过，27.09秒 |
| instrumentation_draftpersist | 通过，21.73秒 |
| instrumentation_archive | 通过，14.19秒 |
| instrumentation_wardrobe | 通过，87.98秒 |
| instrumentation_restore | 通过，26.31秒 |
| instrumentation_recovery | 通过，17.28秒 |
| activity_background_and_recreation | 通过，11.98秒 |
| cold_restart_config_history | 通过，13.7秒 |
| real_gateway_and_short_context | 通过，28.94秒 |

另外，speech-api-results.json记录7项真实Android客户端+本机假服务协议检查，非真实语音供应商。voice-acceptance.json记录独立TTS/STT密钥加密/新进程解密、UI模型编辑/密码遮蔽/保存、关闭/保存不调用、两次明确朗读、原推理回调、AudioTrack实际播放头前进/完成和停止释放。测试服务返回本机Windows预先合成的固定WAV，仅作为测试响应；生产不依赖Windows语音。没有真人听感、真实TTS供应商或真人麦克风识别验收。

instrumentation-wardrobe.json有16组合、实际原生ID/保存回执及切角恢复；restore检查新进程恢复及默认重置。外观图以v4已看多组合/v6 Ani实际看图为补充，本轮v7未逐张人工审所有角度、下腿与布料细节。archive有40轮80条不裁库、60条窗口、幂等与一次迁移。recovery是合成故障注入加实际卸载重载，不等于真实死锁均可暖恢复。private-restart.json另实测新PID、角色就绪与历史/配置/草稿保留。

v6首次语音探针未等待无障碍弹窗且未启用控件ID上报，密码控件断言失败，后来修测试同步后通过，旧回执保留。重启探针首次过渡期空UI树提前ParseError，实际新PID已有原生载入；等待函数改为在上限内容忍临时空树后完成资料保留核对。v7本轮26项均通过，语音与协议/重启专门回执另列，不隐藏这些中间失败。

v4/v5中间失败保留：UI树空响应ParseError；测试helper曾硬读Yuki历史/忽略独立角色偏好，后来修正；Nixie有20–25秒窗口超时，v5一次最终57秒原生载入，另一次暖重试超时后冷启恢复。此版不宣称彻底解决加载性能/所有暖恢复。已将测试等待范围与产品60秒超时对齐，保留旧失败，不以增加测试等待冒充性能修复。中途改源导致143022构建失效和Windows ZIP斜杠检查失败产物未交付。

## 运行、构建与后续

雷电里打开“Animates 自用预览”，外观编辑衣发及人设，API设置配聊天，语音设置分别填写自有服务。更新仅同签名覆盖，不卸载/清数据。真实语音服务地址/模型/Key尚空，需用户本机填写；不索要聊天明文密钥。录音需要系统麦克风授权，STT识别文字需自己确认发送。

构建：G盘工具链Use-AndroidToolchain.ps1，G盘Python运行tools/build.py --release；验证包build_validation.py --protected-release 指向当前正式包build.json。源码src/，衣发清单assets/selfuse/wardrobe.json，测试tests/UsabilityInstrumentation.java，协议/界面验收工具在tools/。baseline原四split、本机签名private、G盘SDK/JDK、character-resources.json记录的Android bundle及patched catalog为构建依赖，不在配套源码文档ZIP里；全部新增下载/缓存/临时文件在G盘。

仍缺：真实TTS/STT供应商与真人麦克风/听感、分句低延迟语音及自然全双工；PiP、授权屏幕/视觉/通知；长期记忆、日记、LLM工具调用与受控后台任务；原厂服务端提示词/业务与完整原界面；真机和长时性能。SQLite聊天存档不是长期记忆或日记。后续按手机规格和桌面迁移对照继续，系统权限与本机资料发送许可保留，不因门控移除而将这些缺口写成已完成。
