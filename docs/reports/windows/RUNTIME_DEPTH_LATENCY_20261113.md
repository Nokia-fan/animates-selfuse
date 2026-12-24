# 2026-11-13 延迟、原生情绪与运行修正

本报告是 SPEECH_LATENCY_FEATURES_20261113 的后续增量。构建来源为既有 mod_workspace；原安装器与 extracted 未动。本轮没有完成全部原版功能，也未产出独立安装器。

## 延迟的实际答案

此前成功的三次用户对话：模型首个正文约 4.2–4.9 秒，首音频约 8.1–11.3 秒。首响同时包含等待模型、凑齐短句、在线 TTS；不能将全部耗时归因于一个模型。旧模型读完计时受播放反压影响，上一轮已分离队列。全部音频发送时间包含朗读长度，不是纯生成速度。

本轮真实网关请求在建立连接前失败，没有收到模型 HTTP 响应，故不能测到当前模型推理速度或 TPS。直连、显式本机代理、保留 TLS 校验的真实 IP 路由均未成功。系统 DNS 的 198.18.* 是 Clash Fake-IP 正常机制的一部分，本身不是故障证据；未改全局代理或 Clash 配置。早期云端识别域名可返回 401，最后复测两个域名均连接超时，说明链路存在波动，尚未隔离到服务商或本机代理的唯一根因。

新增本机 System.Speech 语音常驻工作进程，音频只经内存管道。固定中文短句生成 2590ms PCM：独立测试冷启动 534ms，热合成 11/9ms；另一次冷启动936ms。无需下载模型、无需云端密钥，使用现有 Microsoft Huihui Desktop，音色更传统，不是 Edge 或 Ani 原音色。

完整隔离桥接测试（模拟模型固定延迟200ms，真实 Windows TTS，原二进制音频）：冷首音频1300ms、热216ms，TTS本身1091/12ms。此测试证明本地链路开销，不是线上模型或扬声器听感验收。音频发送仍按播放长度节流。在线 Edge/OpenAI 模式仍按句收齐编码音频再解码，未实现网络 TTS 字节级播放。

原应用 API/语音页新增本机语音选项和在线失败回退开关，当前配置切到 windows 以减少首响和在线依赖，原 Edge 音色字段保留，用户可随时切回。在线连接超时缩至3秒，失败后60秒内走本机，避免每句话重复连接等待；修改来源/地址/音色/密钥会立即重新尝试。总超时仍保留；模型连接超时8秒。运行状态显示实际 TTS 来源。模型网络失败现在显示连接阶段提示，不再只有泛化的处理失败。

## 恢复原语义情绪通道

原 PipecatConversationController.ProcessJsonText 的 effect.start 会调用 SceneEffectsController.PlayEffect；继续沿用原特效播放器、粒子、时间轴及原音频动画推理。新增角色特效白名单来自原 EffectsData 资源清点：Ani7、Bot9、Mika6、Valentine5、Yuki4；Jareth/Nixie/Raccoon 在本次目录中无此类语义特效，不能伪造同样能力。

同一次聊天请求允许模型输出内部 `<emotion:ID>`，不再额外请求情绪分类模型。流式解析支持任意分块、剥除非法/其他角色标记，最多3个情绪标记；按对应语音段发送原 effect.start。标记不进入字幕、朗读或后续聊天历史；日记整理不注入此协议。普通交流保持 neutral，无随机/关键词轮播。

角色/视图页新增原生特效预览；本机接口验证当前连接角色白名单。新增仅记录特效ID的原生快照（native-effects.json），200ms检查、变化时写入，保留原清理逻辑。

真实运行 Ani：love、angry、sad 在203/101/152ms进入实际 Unity active_other；之后列表已清空。证据为 native-expression-smoke.json。这证明原通道实际执行，不等于已验收所有角色的视觉效果；真实 LLM 是否稳定选择合适情绪仍受上游连接阻塞，不能宣称“全情绪完全等价”。

## 验证与恢复

- 57项 Python 回归通过；新增任意分块情绪解析、跨角色拒绝、无二次LLM调用、语音段对应、回退熔断和配置改变重试检查。
- Node语法检查通过；原生 helper 使用 Windows PowerShell5 编译，11项IL/运行契约检查通过，Unity兼容corlib与NoOp追踪器保持。
- 测试发现 WebSocket 与 app shutdown 并发清理会重复取消识别进程回收；Session.close改为共享清理任务，子进程退出后排空管道。最终57项记录无资源泄漏警告；这不是长时运行证明。
- 已核对客户端/桥接身份停止并重启，实际 Ani 场景和WebSocket连接恢复。新版页面源与部署资源按内容哈希更新。
- 最终重启捕获诊断版本升级后的启动器不匹配：bridge_runtime.ps1仍要求5，误报健康的6版服务启动失败。备份后同步为6，重新运行启动器实测通过，未以进程存在冒充重启成功。
- 恢复目录：work/runtime-depth-backup-20261113-162744。保留旧 helper、旧部署页面和主要源码；compile_runtime_depth.ps1 可只编译helper而不重复改动原Assembly-CSharp。
- 新文件及缓存均在 G 盘项目；未下载任何新模型/依赖。配置密钥、数据库、原始用户日志不进入交接包。

## 待完成工作及依赖

1. 恢复自有模型网关的可用连接后，以新指标复测真实首字/首句/首音频，不能用模拟数据替代。当前尚未确定是网关还是网络/代理故障，不自动换用未知模型或转发密钥。
2. 用户稍后在应用内填云端ASR密钥后，比较真人准确率、松开后耗时与持续语音；当前Windows识别准确性问题仍在，云端不会因配置入口存在而自动通过。
3. 检查真实对话情绪选择、各角色视觉表现、所有视图、长时稳定性和自然打断。当前连续语音仍半双工。
4. 视频/视觉接口已准备，但缺视觉服务，完整视频通话未完成；QQ/Telegram、联网搜索、电脑控制尚未实现。日记/记忆有自有替代流程，原memorizer未恢复。继续沿用原窗口与资源，不另做突兀独立控制台。

本轮具体源码：bridge_engine/http/settings.py、expression_stream.py、character_effects.json、windows_tts.py/.ps1、windows_live_stt.py、native-settings/LocalRuntime.cs和local-settings.js、compile_runtime_depth.ps1、test_expression_latency.py与更新的test_bridge_console.py、benchmark_local_response.py。本报告与根HANDOFF/CHANGELOG同步，并随独立文档证据包交付。
