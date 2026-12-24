# APK/XAPK 逆向状态（当前依据）

> 2026-11-15后续：[MOBILE_PERSONAL_CANDIDATE_20261115.md](MOBILE_PERSONAL_CANDIDATE_20261115.md)。本机连续性已写入候选并有v10限定运行记录，修正版v11未完成设备回归，正式仍v9；不能把候选编译当全部能力通过。

> 2026-11-15系统功能后续：[MOBILE_SYSTEM_FEATURES_20261115.md](MOBILE_SYSTEM_FEATURES_20261115.md)记录v9实际PiP/本机通知/授权单帧明确发送、自有模型固定图识别和八角色重建；优先于下方旧未实现时点。真实语音/真机/完整后台及记忆日记等仍欠。

> 2026-11-15后续自用更新：[MOBILE_USABILITY_VOICE_20261115.md](MOBILE_USABILITY_VOICE_20261115.md)记录697407/v7换装/完整存档/业务修复及独立TTS/STT配置和合成链验收；优先于下方旧时点。真实语音服务/听感、PiP/视觉通知/长期记忆日记仍未完成。

> 2026-11-15 业务复核补充：[换装与业务审查](MOBILE_WARDROBE_BUSINESS_REVIEW_20261115.md)。12服装/8独立发型对象静态存在，Nixie第二服装未找到，当前手机版换装UI/调用/保存尚未接入。新发现截断完成判定及新Intent取消问题尚未修复；原有通过项不覆盖这些分支。本轮未更改APK。

> 2026-11-15 资源更新：当前697403/v3已补齐原Android目录对应的九个包，八角色离线两轮切换及Ani新进程冷启通过，正式更新保留配置/历史。详见[角色资源与验收](MOBILE_CHARACTER_RESOURCES_20261115.md)。下文仅两角色/另六缺资源描述保留为旧版时点；语音等缺口不因此消失。

2026-11-15运行验收最新依据：[MOBILE_ACCEPTANCE](MOBILE_ACCEPTANCE_20261115.md)。v2/697402已覆盖自用包，配置/对话保持；Yuki/Nixie通过，另六原选择加载超时，现按随包资源说明并阻止卡住。修正版19项通过＋首次50秒启动窗口未过的性能观察；清数据再启动、两轮真实API/短上下文、生命周期等有实际回执。验收UID已卸载，原四split哈希不变。语音/PiP/屏幕/通知/记忆日记仍未完成；下方旧未运行/第一阶段措辞按其历史时点读。

2026-11-15记忆专题：[原手机版记忆/日记/上下文](MOBILE_MEMORY_DIARY_CONTEXT_20261115.md)已追到引导facts/summary编辑确认、远端日记分页/统计/已读与会话当前输入契约。原厂长期记忆提炼/检索、日记生成和上下文压缩规则未恢复；纠正把日记正文编辑和记忆页面当完整后端的宽泛说法。仅静态调查，预览APK未变。

2026-11-15迁移调查：[EXE与手机能力对照](MOBILE_DESKTOP_PORTABILITY_20261115.md)已复核桌面语音/状态/记忆日记/接话/外观成果与手机对应入口。当前手机30轮存档上限、未接tool_calls、未注册PiP/录音/投影/通知能力和发色桥接缺口已记录；“可做”不是“已实现”。无产品改动，实际预览状态仍以下方第一阶段为准。

2026-11-15自用实施最新依据：[Android自用第一阶段](ANDROID_SELF_USE_PHASE1_20261115.md)。完整JDK21、SDK36平台/命令行23/BuildTools36.1均在G盘；独立work/android_mod已编译、签名、与原包并存。免厂商登录/本地充值判断，Yuki/Nixie回调渲染/角色历史隔离、自有API真实文字收发、关闭调试/设置保存/冷重启恢复通过。语音/小窗/屏幕/通知、完整原界面及另六角色未完成/验收，API曾503。下方缺工具/未改APK为历史时点；原包许可和登录阻塞仍是原基线实测，不修改原包。

2026-11-15当前依据：[雷电与原APK实测](LDPLAYER14_RUNTIME_VALIDATION_20261115.md)、[改造工具清单](MOBILE_TOOLCHAIN_READINESS_20261115.md)。雷电14.0.36.0已装G:\LDPlayer14，Android14/API34/ADB通过，原四split安装并进入Unity/IL2CPP和登录页；Google Play许可服务缺失与厂商登录阻断后续，角色/语音仍未验收。旧apktool.jar损坏，独立补入已验证3.0.3；完整JDK/SDK平台仍需补。以下安装中/静态门控记录保留历史，不替代这些实际结果。

2026-11-14运行推进：[雷电14安装与安卓运行核查](LDPLAYER14_RUNTIME_20261114.md)。官方在线安装器已下载验签，用户已通过管理员许可；隐藏单实例及管理员工具权限阻断安装界面操作，正请求手动完成该步骤。尚未完成模拟器安装/启动、APK安装、角色或语音验收，原静态门控不替代这些结果。

最近更新：2026-11-15（Asia/Ulaanbaatar；雷电/原包启动与工具复核，原反编译基线为11-13）
目标：`G:\animates\Animates_1.7.2_APKPure.xapk`
工作目录：`G:\animates\apk-reverse\`（与桌面端 `reverse/`、`work/` 完全隔离）

验收门：`python tools/verify_apk.py .` → 20/20 PASS。2026-11-14用随包`toolchain/pyenv/Scripts/python.exe`实际重跑通过；文件计数/部分ZIP检查会实查，许多断言读取既有JSON/日志，不会重做全部分析，不能声称本文件每个数字全部重算。

## 2026-11-14 手机版规格（当前方向依据）

见[MOBILE_SELF_USE_SPEC_20261114.md](MOBILE_SELF_USE_SPEC_20261114.md)。用户确认取消厂商登录、饥饿/充值及订阅功能门槛，使用自有API，保留应用内交流、人物小窗、看屏幕和通知。现有小窗为2:3系统画中画；屏幕为MediaProjection/ImageReader截图上行；通知分会话、屏幕状态和厂商角色推送。余额/每日每小时用量/权益已定位，未在Java/英文文案发现独立饥饿养成机制。代码入口不等于手机功能验收。索引和关键31文件哈希在05-evidence/mobile_feature_index_20261114.json、mobile_feature_review_20261114.json；本轮未改APK、安装、调用API或发通知。

## 2026-11-14 初查补充（当前解释优先）

见 `SELF_USE_ASSESSMENT_20261114.md` 和 `05-evidence/self_use_review_20261114.json`。本轮另行实际验签4个signed split均退出0，重算已签XAPK哈希与下表一致；安装/运行仍未验证。Android为Java/JNI+IL2CPP，不可照搬Windows Mono补丁，部分Pipecat协议有静态对应但无整链互通证明。配置8角色与随包6 bundle不同，角色bundle仅见Yuki/Nixie，其他角色资源/依赖尚未核全。失败清单字体项实际4个，旧表3个有误；下表已改计数，但旧原因未逐对象重验。历史“7项全部解释”不是本轮原因复验结论。

## 1. 包结构与产物

| split | 大小 | 内容 |
|---|---|---|
| `inc.animation.animate.apk` | 167,314,151 | base：3 个 dex、resources.arsc、AndroidManifest、84 个 `assets/bin/Data` 文件（另有 8 个 `.split` 分片与 Managed 元数据）、6 个 Addressables bundle（126 MB 主资源） |
| `config.arm64_v8a.apk` | 36,386,776 | 21 个 `.so`，其中 `libil2cpp.so` 85,324,072 B |
| `config.mdpi.apk` | 312,526 | mdpi 资源 |
| `models.apk` | 164,291,985 | 15 个模型载荷（13 个实质文件，全部为密文） |

- 包名 `inc.animation.animate`，versionCode 6974 / versionName 1.7.2，minSdk 30，targetSdk 36，compileSdk 36。
- Unity **6000.3.18f1**（`globalgamemanagers` + `boot.config` 读出），IL2CPP，ARM64。
- 运行时：`libil2cpp.so` + `global-metadata.dat`（9,933,464 B，**metadata 版本 39**）。
- 原生库清单（`05-evidence/native_crypto_scan.json`）：`libunity.so`、`libil2cpp.so`、`libLiteRt.so`（LiteRT/TFLite 运行时）、`libAnimationCPP.so`（自研推理桥）、`libaudioengine.so`（本地 VQE）、`lib_burst_generated.so`、`libcrashlytics*`、`libsentry*`、`libswappywrapper.so`、`liboboe.so`、`libvkquality.so` 等。

## 2. 已完成（有可复现证据）

### 2.1 托管代码（C# / IL2CPP）

- Cpp2IL `2022.1.0-pre-release.21` 直接识别 metadata v39，`dll_il_recovery` 输出 **104 个程序集**，0 失败。
- dnSpy worker 逐类型反编译：**9,607 个 .cs**，命名空间为文件名（`Namespace.Type.cs`），**104 个程序集全部成功，0 个 SKIP / ERRTYPE**。
- 覆盖度按“类型清单”双向核对（`tools/02_check_managed_coverage.py`）：枚举出 **14,488 个类型**（其中 4,738 嵌套、143 编译器生成），期望文件集 9,607 = 磁盘 9,607，**missing 0 / extra 0**。
- 程序集名单：`Assembly-CSharp`、`AIAnimation.Runtime`、`AnimationMath.Runtime`、`AnimatorStates`、`AnimeShader.Runtime`、`Config.Runtime`、`MagicaClothV2`、`Unity.Animation.Rigging`、`Unity.Addressables`、`Unity.Cinemachine`、`Unity.RenderPipelines.*`、`PipecatReplyPlayedTime.Runtime`、`endel.nativewebsocket`、`io.sentry.unity.runtime`、`Google.Api.*`、`Grpc.*`、`NAudio.*` 等。
- **方法级反汇编**：`01-il2cpp-bin/out_isil/` 有 **10,433 个 .txt**、**87,050 个方法**的 ARM64 反汇编 + Cpp2IL 复原的 ISIL（含 `Call <目标方法>`、`JumpIfEqual` 等），这是本包 il2cpp 可复现的方法级事实来源。

### 2.2 Java / dex

- jadx 1.5.3：**13,454 个 .java**（`03-java-source/with-res/`，含反编译后的 `AndroidManifest.xml`、`res/`、`resources.arsc` 等）。
- baksmali 2.5.2：**13,988 个 .smali**（classes 12,661 + classes2 39 + classes3 1,288 个类）。
- **dex 往返已验证**：smali 重新汇编成 dex 后，三个 dex 的**类描述符集合完全一致、每类方法/字段计数完全一致**（missing 0 / extra 0 / per-class 差异 0，`05-evidence/dex_roundtrip.json`）。
  唯一差异是 classes.dex 少 4 条、classes3.dex 少 1 条字符串，全部是 `~~R8{"backend":...,"compilation-mode":...}` 这类 **R8 构建元数据**，smali 不建模，不是程序字符串。
- 应用自有包：`inc.animation.animate.*`（`MainActivity`、`AnimateApplication`、`sdk.internal.AnimationModelBridge`、`sdk.internal.unity.NativeBridge`、`datasource.pipecat.proto.*`、`features.conversation.runtime.ConversationService`、`foundation.audioengine.internal.AudioEngineNative`、`foundation.mediaprojection.ScreenCaptureService` 等）。
- 第三方保护：`com.pairip.application.Application` / `com.pairip.licensecheck.*`（classes2.dex，39 个类）——**PairIP 授权校验壳**，随包存在，`libpairipcore.so` 未随本次 split 提供。

### 2.3 Unity 资源

- 84 个 `assets/bin/Data` 文件 + 6 个 Addressables bundle 全量导出（`globalgamemanagers.assets` 由 8 个 `.split` 合并），**13,871 个对象**成功，**7 个失败且全部定向解释**（见 §4）。
- 覆盖度**不靠导出脚本自己的计数**：`tools/check_export_reconciliation.py` 独立枚举 93 个容器的 `env.objects`，断言 **枚举 13,878 = 写入 13,871 + 失败 7**，`unreconciled_files = 0`（`05-evidence/export_reconciliation.json`）。
- 关键突破：IL2CPP 的 bundle **不带 MonoBehaviour 的 TypeTree**，UnityPy 默认读不了（首轮 2,017 个失败）。用 Cpp2IL 复原的程序集喂 `TypeTreeGenerator` 后，**1,774 个 MonoBehaviour 解析成带字段名的 JSON（每个对象一个文件：同名组件用 path_id 消歧，避免 55 个覆盖丢失）**（`CharactersBuildConfig`、`AnimeBloomVolume`、`AnimeCharRenderingVolume` 等）。
- 另有 2 处结构性障碍已解决：`globalgamemanagers.assets` 被切成 `.split0..7`（UnityPy 按未切分名解析 → 合并后 660 个 MonoBehaviour 恢复）；`m_StreamData` 指向 `CAB-*.resS` 的流式贴图（`KeyError: 'raw'`）→ 按 offset/size 从内嵌 `.resS` 挖出并按格式 62=RG16 解码。
- 产物：252 PNG（贴图/Sprite）、71 OBJ（网格）、1,774 个 MonoBehaviour JSON、28 个 TextAsset、526 Shader、192 Material、42 AnimationClip。

### 2.4 重打包与签名（可再次打包复用）

- `tools/06_repack_v2.py fidelity`：全员用原始字节重建，**4 个 split 全部 missing=0 / extra=0 / differing=0**，`resources.arsc` 与 `.so` 的 STORED 属性与 4 字节对齐经 `zipalign -f -p 4` 保持，**PASS**。
- `tools/06_repack_v2.py modified`：classes*.dex 换成 smali 重新汇编的 dex，其余取原字节，**PASS**（唯一差异就是 3 个 dex）。
- `tools/07_sign.py`：本地 RSA-2048 密钥（`07-rebuild/keys/`，CN=Animates Repack）签名，**4 个 split 全部 `apksigner verify` = true**，XAPK 内 4 个 split 与已签副本逐字节一致，`manifest.json` 原样保留 → `07-rebuild/Animates_1.7.2_signed.xapk`（371,179,002 B）。

## 3. 明确未完成 / 限制

1. **方法体没有 C# 实现**。Cpp2IL 对 ARM64 无法翻译回 IL（本版本无 ARM64→IL 后端），`dll_il_recovery` 的 60,530 个方法体中 **60,483 个是 `throw null;`**（`05-evidence/body_recovery.json`），只有 47 个由属性注入产生真实体。**声明、签名、属性、字段偏移、Token、RVA 完整**；**逻辑体以 ISIL/反汇编形式存在**（87,050 个方法）。要得到可编译的真实方法体，需要按 `Address`→ISIL 逐方法人工/半自动重建，工作量按方法计。
2. **模型载荷仍未解密**（详见 §5）。这是本包唯一“拿到字节但读不出内容”的部分。
3. **没有在真机/模拟器上安装运行**。本机无 adb / 无 Android SDK 平台镜像。因此“重打包可安装、可启动、功能等价”**未经运行验证**，只证明了：成员集合与内容逐字节等价、dex 类级往返等价、apksigner 验签通过、zipalign 对齐符合平台要求。
4. **厂商签名不可继承**（Play App Signing），重打包必然换成自有密钥，与原包不能覆盖安装。
5. `AndroidManifest.xml` / `resources.arsc` 是二进制的；jadx 给出可读 XML，但**未做 apktool 全量反编译**（本次 apktool jar 反复下载损坏，改用 jadx+资源目录 + aapt2 校验，未影响 dex/资源保真）。若需要可回编译的 `res/` 与 `AndroidManifest.xml` 源，应补 apktool 2.12.1。

## 4. 7 个资源失败的定向解释

| 失败 | 数量 | 原因 |
|---|---|---|
| `Font Texture` 的 `PermissionError` | 4 | 2026-11-14按失败JSON重数为4（含unity default resources）；旧阶段归因为零尺寸/空StreamData的内建占位，本轮未逐对象复验全部4项原因 |
| `MonoBehaviour_2476` `EOFError` | 1 | `globalgamemanagers.assets` 内一个残缺对象，TypeTree 读出越界 |
| `MonoBehaviour_11000` `AssertionError` | 1 | `unity default resources` 内建对象，无脚本类型可解析 |
| `PlayerSettings` 长度差 4 字节 | 1 | Unity 6000.3 的 PlayerSettings 结构与 UnityPy 1.25.4 内置树差 4 字节；对象在手，字段未全解 |
| `Texture2D raw`（首轮遗留） | 0 | 已通过 `carve_stream` 解决 |

## 5. 模型载荷（`models.apk`）：已证明是全局密钥流加密，并已解出一部分

15 个文件、13 个实质载荷（`06-models/encrypted/`）。测量全在
`05-evidence/model_crypto.json`、`model_payload_pairs.json`、`mtp_prediction.json`、
`mtp_coverage.json`。

### 已证实的加密结构

- **熵 8.000**、零字节率 **0.39%**（= 1/256），无任何 `TFL3`/flatbuffer 结构。真实 TFLite 模型零字节率通常 10–30%。
- **10 个 `.model` 的前 12 字节完全相同**（`3a2f9c29a2dad3c65125926c`）。10 个大小、张量都不同的网络不可能偶然共享 12 字节明文，所以这 12 字节就是密钥流 → **全局按位置生成、非每文件随机盐**。$v3_1\_codebooks_*.bin$ 是另一个固定前缀；两份 codebook 密文 97.2% 相同（同一张表的两半）。
- **c2/c5 的 XOR 在头部大面积为 0**：前 4,900 字节 60.9% 为 0（最长连续 1,833 字节），接着 45 KB 内 93.0% 为 0，而全长 19.9 MB 只有 5.6% 为 0。同密钥流 + 同一 flatbuffer schema 头部 = 逐字节相同的明文。
- **周期性检验**（lag 16…131072）全部≈1/256，不存在重复 XOR 密钥。

### 多时间垫（MTP）已通过验证，不是推测

用 c2 与 c5 密文相同的位置播种密钥流（不同网络在那些位置逐字节相同 ⇒ 明文相同 ⇒ 那些密文字节就是密钥流，**完全不参考被检验的文件**），再对其它 8 个载荷做**预测检验**：

| 检验 | 结果 |
|---|---|
| 对齐后解密得 0x00 的命中率 | **2.3%–22.5%**（中位 14.4%） |
| 随机基线 1/256 | 0.39% |
| 密钥流整体平移 1–8 字节的对照 | 最高 0.57% |
| 对齐版本胜过全部平移对照的目标数 | **32 / 32** |
| 4 组不同播种文件对 | 全部同样通过 |

因此“10 个模型共用一条全局位置密钥流、明文是 TFLite flatbuffer”是**被独立预测检验证实的结论**，不是熵分析推测。

### 已解出的部分

`06-models/partial-plaintext/*.partial`（未知位置填 0）：密钥流窗口 19,948,044 字节中已知 **1,122,286 字节（5.63%）**，各文件可解比例 3.88%–25.33%。

没有循环论证的部分是：**除 c2/c5 之外的 8 个文件**在解出位置上以 0 为主（`audio_enc` 13.6%、`face_denoiser` 21.6%、`body_dec` 21.2%、`body_enc` 21.5%、`body_denoiser` 21.6%），这正是 TFLite flatbuffer 的零填充形态（对照随机应≈0.4%）。c2/c5 自身解出 100% 为 0 是**定义性的**（它们被用来播种密钥流），不能当作证据，故单列说明。

### 剩余缺口与具体入口

剩余 94.4% 的密钥流需要生成器本身。定位到的调用链（`libAnimationCPP.so`）：
`ANI_LoadModels`(0x36274) → 0x3bf94 → `0x5cec0`（模型名解析，跳表，3 个调用点 `0x3bff0`/`0x482d4`/`0x5d9e0`）→ `0x5f1c8`（`AAssetManager_open`+`AAsset_read` 到 0x100 B 对象）→ 0x488b4 → `LiteRtCreateModelFromBuffer`。LiteRT 要求首 4 字节为 0 且 `TFL3` 魔数，磁盘上不是，**解码必在 `AAsset_read` 与 `CreateModelFromBuffer` 之间**。

原生侧没有标准分组密码：capstone 扫描全部 21 个 `.so`，只有 `libunity.so` 含 AES/SHA/PMULL 与 `mbedtls`（UnityWebRequest/TLS 自带）；`libAnimationCPP.so` 121,818 条指令里只有 123 条 `eor`、0 条 AES/SHA —— 与“位置索引 keystream”一致（不是分组密码）。

下一步：Ghidra 打开 `libAnimationCPP.so`，从 `0x5cec0`/`0x5d94c`（对象构造，含 `0x6db7`、`0x8965` 等常量与 `0x5d858` 日志）向下追到 `0x488b4` 的实参生成处，重点 `0x5f260` 之后的循环。`tools/xref_model_names.py` 可枚举全部 45 处模型名交叉引用并打印上下文；密钥流一旦得到，用 `tools/03e_mtp_coverage_v2.py` 同一套 MTP 校验即可扩展到 100%。

## 6. 与桌面端源码的关系（防止两份源码混淆）

- 本目录**不复制、不改写** `../reverse` 与 `../work`。
- `tools/09_cross_reference_desktop.py` 只读比对（`05-evidence/desktop_cross_reference.json`）：APK 9,607 个类型中 **8,122 个在桌面端也存在**，其中 **5,741 个在桌面端已有真实方法体**（桌面是 Mono，可完整反编译）。APK 独有类型 1,444 个，去掉 `Cpp2ILInjected.*` 辅助类型后剩 **220 个**（如 `ActivityAndroidBridge`、`AndroidActivityDetector`、`ActivityAndroidBootstrap`、`NullAudioCaptureSource` 等 Android 专属代码）。
- 因此：**APK 侧是“声明 + IL 结构 + 反汇编”完整，桌面侧是“方法体”完整**，同一产品两条线互补。两棵树保持物理隔离，交叉引用只以报告形式存在。

一个可验证的交叉证据：APK 侧 `PipecatConversationController.ApplyEventLoggingOverride` 的 `Cpp2ILInjected.CallAnalysis.Calls` 列出的目标（`Environment.GetEnvironmentVariable`、`string.IsNullOrEmpty`、`string.op_Inequality`、`Debug.Log`）与桌面侧同方法的真实方法体**逐项对应**。这说明 APK 的 CallAnalysis 属性可以当作方法体的“调用契约”使用，也是后续按 ISIL 重建方法体时的对照基准。系统性比对（全部 5,741 个共有类型）尚未做，列为下一步。

## 7. 目录

见 `README.md`。一键验收：`python tools/verify_apk.py .`（当前 20/20 PASS）。

产物哈希（SHA-256）：

| 文件 | 字节 | SHA-256 |
|---|---|---|
| `07-rebuild/Animates_1.7.2_fidelity.xapk` | 371,081,932 | `73f94b7c4a86b9570778884e968cd21103ea75bb2513eb7e6b32c3dfb10198db` |
| `07-rebuild/Animates_1.7.2_modified.xapk` | 371,101,004 | `55e3adf307630d3eadd89bb146405279802d31a76ec5b5b9c8ebf56bc4dd061b` |
| `07-rebuild/Animates_1.7.2_signed.xapk` | 371,179,002 | `7482effb914386da2160a233ac9b75a04364cd56634bc1f2ea7e4a9f3ec38685` |

## 8. 磁盘占用

`00-extract` 368 MB（含 4 个 split 解包）、`01-il2cpp-bin` 497 MB（含 ISIL 290 MB）、`02-managed-source` 86 MB、`03-java-source` 336 MB（41,494 文件）、`04-unity-assets` 350 MB（12,516 文件）、`06-models` 159 MB（密文）+ 部分明文、`07-rebuild` 1,784 MB（含 3 个 XAPK 变体与已签 split）、`05-evidence` 6 MB、`toolchain` 约 1.2 GB。
