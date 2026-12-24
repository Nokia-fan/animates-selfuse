# Animates 自用改造交接与现状

最近更新：2026-11-12（Asia/Ulaanbaatar）。阶段：**改造副本已进入桌面；用户确认角色、文字输入框和真实回复声音可用。字幕未显示，STT/服务端打断等仍缺失，不能称全部功能完成。**

本轮当前依据：[启动与文字协议现场复核](reverse/00-report/STARTUP_VERIFICATION_20261112.md)。独立副本是 `work/mod_workspace/`；当前端口改为 **18081**，DLL 与桥接配置同步。旧 18080 桥接出现无法响应、退出后仍占用端口的状态，不能把该端口监听当作新版服务可用。

## 0. 本轮现场结论与使用入口

- 核对进程路径为 `G:\animates\work\mod_workspace\Animates.exe`；不是原安装器或 AppData 原版。用户先确认角色可见，再通过右键角色的 Ask/文字入口确认输入框可见。
- 初次冷启动很慢，约 6 分钟后才记录到会话握手；不能固定等待两秒就宣布启动成功。
- 已找到并修复文字无响应的协议问题：客户端实际发二进制 Frame field4→Message field1 中的 `send-text`、`data.content`；旧桥接只处理普通文本 `text.submit` 并忽略全部二进制。
- 用户实际发送已到桥接，日志显示 LLM 回复返回；后续 ffmpeg 转换曾超时并阻塞服务。最终移除外部 ffmpeg 转换，使用进程内 miniaudio 解码（在线程执行），增加超时与健康状态。真实 Edge-TTS→PCM 测试通过，用户随后确认“没有字幕，有声音”。声音已通，字幕与动作同步的视觉效果尚未验收。
- 本地 **5 项测试通过**：两轮客户端形状二进制文字→模拟模型/TTS→回复与音频帧，麦克风帧不误投文字模型，截断帧恢复，TTS 失败收尾，转换等待期间健康接口仍可响应。测试未调用真实付费模型，不证明真实 TTS 或动画验收。
- 根目录入口：`启动Animates自用版.cmd`；实际调用 `work/start_mod.ps1`。该脚本验证 DLL/配置端口一致、健康接口身份、精确客户端路径、启动日志及 WebSocket；不创建第二个已在运行的改造版实例。
- `work/mod_runtime/runtime-state.json`、独立桥接 stdout/stderr 与客户端日志用于核查；`/health` 不含密钥/文本，只报告服务身份、模型名、连接数和处理阶段。
- `work/mod_workspace/停止桥接服务.bat` 改为调用 `work/stop_mod.ps1`；依据已记录的路径、创建时间及桥接实例识别目标，避免旧脚本按进程名/端口直接杀进程。该停止脚本只做过语法检查，尚未做完整停启验收。
- STT、服务端完整打断、角色列表/日记/账户等本地 API 仍未实现。看见角色和输入框不证明所有功能已通。
- 当前声音配置：`zh-CN-XiaoxiaoNeural`，24,000 Hz、16-bit、单声道 PCM；不是原 Ani 音色。依赖锁定清单 `work/bridge-requirements.txt`，本轮新增 miniaudio 1.73、cffi 2.1.1、pycparser 3.12。
- 新版桥接健康接口 `http://127.0.0.1:18081/health` 返回 `diagnostics_version=2`、`audio_decoder=miniaudio`。本轮运行证据见 `outputs/20261112/startup-fix/verification.json`。

## 1. 用户目标与已确定事项

- **目标与核心路线**：自用改造，在独立副本中绕过原认证入口、由本地 Bridge 对接自有 DeepSeek；保留角色模型、播放与动作入口。完整去账户依赖和真实语音动作闭环尚未验收。
- **自有模型与接口已接入**：
  - API 网关：`https://api.example.com/v1`
  - 指定模型：`deepseek-v4.1-flash`（已实测对话通过）
  - 密钥管理：存放在本地未跟踪的 `work/bridge_config.json`，脱敏保护
  - TTS 路线：本地代码调用 Edge-TTS 在线服务，下载 MP3 后用 miniaudio 转为 24kHz PCM 再分块；目前不是边生成边播的完整流式实现，也不是本地 TTS 模型
- **改造产物位置**：`work/mod_workspace/`（包含补丁后的 DLL 与一键启动批处理 `启动Animates自用版.bat`）。原基线 `work/extracted/` 保持只读未改。

## 2. 接手时先掌握的结论

- **去登录改造点已精确定位**（静态代码分析）：
  1. `LoginService.HasStoredAuth` & `IsOnboardingComplete`：强制返回 `true`，阻止唤起 Electron 登录窗，启动直接进入 `Compact` 桌宠模式。
  2. `WindowsUIController.Start()`：绕过无 Token 时的 `uiMode = Hidden`，常驻桌面悬浮态。
  3. `PipecatSessionService.cs` 401 拦截处理：移除踢回登录界面的逻辑，改为本地重试或日志报错。
  4. `BuildConfig.ApiUrl`（`Config.Runtime.dll`）：将原 `https://api.animates.ai` 重定向至本地/用户自定义 API 服务端（支持外置配置文件）。
- 新包为原版客户端文件重封装基线，修改前严格保留基线副本。

完整性相关的当前依据是 [复核报告](reverse/00-report/COMPLETENESS_REVIEW_20261112.md)。旧 `STATUS.md` 和 `REPORT.md` 保留为历史材料，其过强结论不能沿用。

## 3. 文件与产物地图

项目根目录：`G:\animates`。

| 位置 | 内容与用途 |
|---|---|
| `Animates.exe` | 原 Windows 安装器，427,939,400 字节，保留不改 |
| `Animates_1.7.2_APKPure.xapk` | Android 独立目标；此次改造未分析其功能 |
| `bundles/` | 9 个补充角色/场景 bundle；未做离线 catalog 注册 |
| `work/extracted/` | 原安装器载荷解包基线，552 文件 |
| `work/extracted/lib/app/` | 实际 Windows 客户端文件；nuspec 指定入口 `AnimateLauncher.exe` |
| `reverse/00-report/` | 历史分析报告、状态及新的完整性复核 |
| `reverse/01-decomposed-inventory/` | 安装包条目清单 |
| `reverse/02-managed-source/` | 21,586 个反编译 C# 文件；不是完整可编译工程 |
| `reverse/03-webui-source/` | 来源清单记录 783 个恢复的前端文件；缺 package.json/锁文件 |
| `reverse/04-unity-assets/` | 原客户端资源导出、场景层级和对账 |
| `reverse/05-native/` | 原生导入/导出清单、AnimationCPP 的 12 块资源载荷 |
| `reverse/06-rebuild/` | 重封装脚本、校验脚本及新旧 EXE |
| `reverse/tools/` | 反编译、资源导出、统计等历史工具 |
| `reverse/evidence/` | 历史日志、清单及静态验收结果 |
| `outputs/20261112/` | 新客户端归档、独立哈希清单、Ani 音频清点和配套交接文档包 |
| `rea/` | 独立逆向工具仓库，不是被改造产品；有自己的 AGENTS.md |

**版本不要混用**：Windows `AnimateApp.nuspec` 是 **1.1.2**；安卓文件名是 **1.7.2**；Unity 播放器标识是 **6000.3.18f1**。三者不是同一个版本号。

## 4. 结构与后续改造入口

当前客户端链路（静态代码观察）：

`WebUI/输入 → Unity 会话控制 → 厂商创建语音会话 → 返回 token/wsUrl → 文字/音频/状态消息 → 音频播放与角色动画`

| 文件（相对 `reverse/`） | 作用 |
|---|---|
| `02-managed-source/Config.Runtime/BuildConfig.cs` | 生产 API 主机 `api.animates.ai`；文件含认证相关字段，避免整段转录 |
| `02-managed-source/Assembly-CSharp/LoginService.cs` | 登录、认证头及账户状态 |
| `02-managed-source/Assembly-CSharp/PipecatSessionService.cs` | `POST /api/voice/session`；需要 Bearer，返回 token/wsUrl，处理 401/402 |
| `02-managed-source/Assembly-CSharp/PipecatConversationController.cs` | 会话连接、音频/字幕/事件、说话状态及打断 |
| `02-managed-source/Assembly-CSharp/PipecatFrames.cs` | 消息/音频的二进制帧序列化，包含采样率和声道字段 |
| `02-managed-source/Assembly-CSharp/AnimationConversationController.cs` | 流式音频交给动画调度；`Interrupt(bool)` 入口 |
| `02-managed-source/AIAnimation.Runtime/AnimationPluginFunctions.cs` | `AnimationCPP` P/Invoke：音频编码、身体/面部生成等 |
| `02-managed-source/Assembly-CSharp/AIEmotionType.cs` | 16 类情绪枚举 |
| `02-managed-source/Assembly-CSharp/EmotionEffect.cs` | 情绪特效激活/停用组件 |
| `02-managed-source/Assembly-CSharp/EchoCanceller.cs` | 本地回声消除模型路径和启动逻辑 |
| `03-webui-source/src/shared/msg.ts` | WebUI 与宿主消息约定 |
| `03-webui-source/src/shared/api/client.ts` | 前端 API 中继 |
| `03-webui-source/src/shared/api/account-agent.ts` | 后台推送的余额、权益和额度 |
| `03-webui-source/src/shared/api/revenuecat.ts` | 订阅服务客户端 |

已建立 `客户端 ↔ 本地适配服务 ↔ 自有 LLM/TTS` 原型，STT 未实现。真实声音、动画和打断继续按最小验收推进；不能假定只改 Base URL 就可工作。

## 5. 模型与声音现状

| 能力 | 已确认内容 | 未确认或缺少的部分 |
|---|---|---|
| LLM | 改造副本通过本地桥接调用自有 deepseek-v4.1-flash；用户文字输入已触发真实回复 | 无多模型切换界面；原客户端后台具体模型未知 |
| STT | 客户端上传语音并接收转写事件 | 未找到可独立本地识别的模型 |
| TTS | 改造桥接使用 Edge-TTS 在线音色与 miniaudio 解码；用户确认有回复声音 | 未找到原角色 TTS 权重，字幕未显示，流式首包和多轮时延尚未系统验收 |
| 动画生成 | 原 AnimationCPP、ONNX Runtime、DirectML；接口含 HuBERT/BEATs 命名 | 具体模型版本、12 块资源的准确模型对应、明文权重及本地推理均未验收；不能把 12 块直接当作 12 个模型 |
| 回声消除 | `localvqe-v1.2-t3-fp32.onnx`，5,965,760 字节；EchoCanceller 使用 | 实时回声消除效果未测 |
| 预录声音 | `reverse/04-unity-assets/extracted/audio/` 下 `yuki_hello.wav`、`yuki_nice_to_hear.wav` | 两段录音不是可朗读任意文本的 TTS 音色 |
| Ani 声音 | 补查 `ani_assets_all_*.bundle` 与 `ani_scenes_all_*.bundle`，两者 AudioClip 均为 0 | 未获得 Ani 预录语音、原版 TTS 模型或音色 ID；不据此断言厂商其他未取得资源绝无音频 |

Ani 补查证据：[inventory.json](outputs/20261112/ani-audio/inventory.json)。脚本：`work/inspect_ani_audio.py`。补查范围仅为本地已有两个 Ani bundle。场景中的 AudioSource/AudioMixer 是播放组件，不是录音。

## 6. 情绪、心态和打断

- `AIEmotionType` 定义 16 类：中性、悲伤/强烈悲伤、快乐/强烈快乐、害羞、爱/强烈爱、惊讶、挫败、焦虑、愤怒、兴奋、同情、好奇、惊叹。
- 有表情混合、情绪特效、音频驱动身体/面部动画代码；**不证明当前 Windows 产品已把全部情绪接通，也不证明会自动理解“反对”并摇头**。
- `PersonalityEnvironmentSwitcher` 已查看的实现主要切换灯光和材质，不是持续心理状态或人格推理系统的证据。
- 语气主要由生成音频决定；需 TTS 支持与情绪/表达对应的控制，仅给普通 TTS 一段文字不保证语气符合预期。
- 连续模式处理 `user-started-speaking` 时调用 `MakeSureCharacterInterrupted()`，中断动画/播放，发送 `character.speech.stop` 和已播放进度；动画控制器还有中断调度入口。这是**代码观察**，不是现场打断测试。
- 主动抢话、犹豫、改口、持续心态、关系状态和完整长期记忆，本地均未确认有独立可用实现。

改造需要协调：回复文本、情绪/表达决策、TTS 韵律、动作选择和时间同步；中断需同时处理模型生成、TTS、播放队列、动画和对话历史。状态表示与协议待设计，尚未选型。

## 7. 工具与环境

已观察：Windows 11 x64、WebView2 157 安装目录、GTX 950 设备条目（2 GB 显存）；这些不证明当前 GPU 推理可用或性能达标。

- Python：`C:\Users\<USER>\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe`。
- Node：同一运行时 `dependencies\node\bin\node.exe`；Git：`G:\tools\git\cmd\git.exe`。
- UnityPy 为本次 Ani 补查安装在 `G:\animates\work\audit-python-lib`；脚本通过 `sys.path` 加载，不是产品依赖，版本未锁定。
- 反编译工作器：`G:\animates\reverse\tools\dnspy-worker\dnSpy.Mcp.Worker.exe`；同目录有 dnlib 等组件。不等于已安装完整交互式调试环境。
- .NET SDK 未在 PATH 和 `C:\Program Files\dotnet\dotnet.exe` 找到；Unity Hub 未在默认路径找到。只是有限路径检查，不能认定整机绝无其他安装。
- 旧源码编译结果只证明部分小程序集通过；主程序集未编译。除了旧编译器，反编译源码还有非法生成名称且缺 `.csproj`。前端缺 package.json/锁文件；Unity 工程也未完整恢复。

## 8. 交付文件与验证

| 产物 | 字节数 | SHA-256 |
|---|---:|---|
| 原 `Animates.exe` | 427939400 | `cc5dae6fb76a86305f2c7e38e6447b925ef158d0405c0694ca4c218e5df1f753` |
| `reverse/06-rebuild/Animates_repacked_20261112.exe` | 426704402 | `264941e08f316f8f7d7eba0e74961fc22267bb759b1bd07832c665771afd54e7` |
| `outputs/20261112/Animates_client_files_20261112.zip` | 696991466 | `4c7940e2e7d3a780164253cc8e7a112cedacad392ed1753f87a7913e8e0718fa` |

EXE 签名状态：`NotSigned`。ZIP 的 `App/` 有 548 个原客户端文件，`SupplementalBundles/` 有 9 个补充 bundle。补充文件未注册为离线 Addressables 资源。

证据：[audit.json](outputs/20261112/audit.json)、[逐文件 SHA-256](outputs/20261112/payload-sha256.json)、[SHA256SUMS.txt](outputs/20261112/SHA256SUMS.txt)。独立文件比对是本轮实际执行通过的验证。

`reverse/tools/verify_status.py` 本轮运行 23/23 通过，但部分检查读取既有 JSON。不要当作重新编译、重新分析全部资源或功能验收。

重封装命令参考（先选新版本输出名，避免覆盖历史产物）：

```powershell
$py = 'C:\Users\<USER>\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
& $py 'G:\animates\reverse\06-rebuild\repack.py' build --payload 'G:\animates\work\extracted' --out 'G:\animates\reverse\06-rebuild\Animates_repacked_NEW.exe' --verify
```

注意：`repack.py` 的 build 分支没有传播内部 verify 的失败返回码；不能仅凭进程退出 0 判定通过，必须检查 `ok/missing/mismatched/extra` 并独立比对。`audit_delivery.py` 还会生成固定名称归档，已有输出时独占创建会失败；不要盲目重跑覆盖或删除旧输出。旧 `verify_roundtrip.py` 也主要打印结果而非可靠失败退出码。

## 9. 成本与限制

未购买订阅。用户本次通过客户端发送的消息已触发自有模型 API；代理的回归测试使用模拟模型，没有额外发起付费模型测试。真实 TTS 烟雾测试调用了 Edge-TTS 在线服务。模型成本需以自有网关账单和实际用量核算；目前没有可靠月费数字。旧复核报告的厂商订阅报价不能当作自建成本。

## 10. 下一步建议与最小验收

以下均为待办，不是完成记录：

1. 已有独立副本、补丁脚本、模型及音色配置；继续保持凭据仅在本地，不放进日志和发布包。
2. 已观察到文字→自有模型→TTS→回复声音；补查字幕未显示，并验证动作/口型是否与实际声音同步。
3. 验证多轮、首段音频延迟、句末收尾、错误提示和连接失败恢复；记录真实结果，不以模拟测试代替。
4. 完整测试新启动/停止脚本与干净配置冷启动；本机曾冷启动超过 120 秒，启动器默认等待已改为最多 360 秒并持续输出阶段。
5. 增加语音输入和打断：说话中插话后旧声音/动画停止，旧流不再续播，下一轮正常，历史准确记录已播放内容。
6. 再设计多模型设置、情绪/心态、记忆和动作映射。情绪与动画是否能实际控制需逐项测试。
7. 新版本打包时带本版文档，验证安装/启动/基础功能，并如实标出仍需外网的项目。

本轮变更见 [CHANGELOG.md](CHANGELOG.md)。当前配套文档 ZIP：`outputs/20261112/startup-fix/Animates_handoff_docs.zip`。旧 `Animates_handoff_docs_20261112.zip` 与旧客户端归档是历史基线，没有被覆盖；副本 Config.Runtime.dll 已为端口迁移改变，当前哈希见本轮 verification.json。
