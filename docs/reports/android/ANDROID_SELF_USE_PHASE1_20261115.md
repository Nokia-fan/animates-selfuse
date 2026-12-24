# Android 独立自用入口与 API 改造（2026-11-15）

> 2026-11-15 资源更新：当前697403/v3已补齐原Android目录对应的九个包，八角色离线两轮切换及Ani新进程冷启通过，正式更新保留配置/历史。详见[角色资源与验收](MOBILE_CHARACTER_RESOURCES_20261115.md)。下文仅两角色/另六缺资源描述保留为旧版时点；语音等缺口不因此消失。

后续实际验收与v2更新见[MOBILE_ACCEPTANCE_20261115](MOBILE_ACCEPTANCE_20261115.md)：现有自用包已升级697402；发现另六角色加载超时并加本地资源保护，配置/对话保持。下方APK哈希和阶段结果保留第一阶段历史，不代表最新包或全功能完成。

后续规划依据：[EXE成果与手机版迁移对照](MOBILE_DESKTOP_PORTABILITY_20261115.md)，补充长期存档、记忆工具链、手机服务/权限与外观接口缺口；这是调查/建议，不改变本报告的已实现范围或历史APK。

本轮用户授权 Luna 下载、配置完整 JDK/Android SDK，随后开始免厂商登录、取消本机充值门槛、接自有 API。Google SDK 许可经用户明确接受后继续安装。工具、下载、缓存、临时文件与新增工程全部在 G 盘；不改变桌面程序、原始 XAPK/四 split 或厂商账户/余额/订单。

## 工程与实现范围

独立工程 `G:\animates\work\android_mod`，原四 APK 复制到 `baseline`，构建前逐项 SHA-256 校验。新包名 `inc.animation.animate.selfuse`，与原包 `inc.animation.animate` 并存。基线 SHA 见 `baseline/manifest.json`，不是把反编译 Java/C# 当可完整编译的原工程。

使用原三份 DEX、ARM64 原生库、Unity/IL2CPP、AnimationCPP、角色资源和模型资产，合并原 density/model/native split 为单 APK。新增原生 Android 自用启动/设置/聊天入口；不是已经恢复完整原 Compose 界面、原厂会话服务器或所有产品功能。原角色运行链由新增 Java 适配调用原 `bv.u`、`ev.t`、`NativeBridge` 和 `UnityTracerBridge`，保留其 JNI、资源和生命周期契约。8 个角色配置存在，不代表 8 个完整角色资源均已离线具备。

自用 Manifest 使用自己的 Application/Activity，不注册厂商登录、PairIP 许可启动、RevenueCat 购买、厂商推送/遥测初始化入口。自用发送入口不检查厂商账户、余额、每日/每小时用量或订阅；不伪造厂商权益，不向厂商支付/账户接口写入。自有 API 的 401/402/429 等仍是真实错误；系统权限、资源和设备约束不会自动消失。

## 源码入口与安全边界

- `src/local/animates/selfuse/SelfUseApplication.java`：独立启动及本机私有配置导入。
- `ClientConfig.java`、`ConfigStore.java`：HTTPS 远端、localhost 明文测试白名单，按基础地址＋模型保存思考协议；API Key 使用 Android Keystore AES/GCM 加密，仅保留本机私有目录。导入暂存成功后删除；不把 Key 编入 APK、报告或交接包。
- `ApiClient.java`：Chat Completions SSE/JSON、正文增量、取消、失败不归档；协议源自桌面 `work/model_protocol.py`，分别处理 DeepSeek thinking、OpenAI reasoning_effort/default。禁自动重定向，避免凭据随重定向发送。UTF-8 文本字节预算保留系统和当前问题，不暗中摘要或增加模型调用。
- `SelfUseActivity.java`：本地角色/配置/文字会话；按角色保存本机历史，切角/停止取消旧请求、忽略旧响应。不自动发送启动问候或外部 Intent 文本。
- `NativeRuntime.java`：原播放器、角色加载 JSON 与原回调；只有实际 onCharacterLoaded 才报告角色载入。加载 JSON 来源为原 `gj/z.smali` 与 `fv.d/e`，不是伪造服务端权益。
- `tools/build.py`：G 盘工作目录、基线核对、资源合并、javac/D8、Apktool、zipalign/apksigner；签名私钥在 `private`，不进入发布包。
- `tools/verify_runtime.py`：模拟器合成文字/API 检查；私有 provision 经 ADB stdin 导入，不经过命令行参数或日志。仅导入已有自有网关所需 LLM 字段，不导入桌面日记、记忆、QQ/Telegram 密钥或个人提示词。

新增中文陪伴提示是自用通用提示，不能标记为恢复出的原厂服务端提示。桌面现用 TTS 为 Windows 服务，本机配置不能直接变成 Android TTS；语音/口型/麦克风、PiP、屏幕理解、通知、自动日记/记忆及完整原设置仍要分别接入、实测，不因登录/充值入口消失就标记全功能完成。

## 当前验证

- 完整 Temurin JDK 21.0.13 已下载到 `work/android_toolchain/jdk`，官方哈希一致，`javac -version` 实际通过。
- 修正 `apktool.ps1` PowerShell 高级参数将 `-o` 误认 OutVariable/OutBuffer 的转发问题，原包装脚本备份在 `work/android_toolchain/backups/20261115-wrapper-forwarding`；原无效 apktool.jar 仍保留。
- 原 base/density 实际解码成功；合并密度资源 ID、model assets 与 ARM64 libs 后，Apktool 3.0.3 资源完整构建实际通过，临时 `build/resource-check.apk` 为 368,276,076 字节。该包尚无新增 Java DEX、未签名/安装，不是交付产品。
- API36 平台已安装，`sdk/platforms/android-36/android.jar` 27,768,026 字节；平台 ZIP 官方 SHA1 一致。首个 Java/D8/资源/签名流程使用完整 JDK21、平台36、已有 BuildTools35，通过真正编译。Luna已补齐cmdline-tools23.0与BuildTools36.1.0，官方SHA1一致；新增36.1的实际class转DEX、最终APK验签和对齐检查通过。新CLI23首次管理器引导未完成，unknown不算版本通过；可直接构建，不依赖新管理器。
- 首个调试 APK `outputs/20261115-111050/Animates-selfuse-debug.apk`，368,337,104 字节，SHA-256 `f67f64644f20467c84a0ff7a6cb98490a5adc29bf42a7e11829149bbe5e917c1`。apksigner v3 验签、zipalign 4/16K 检查通过；173 个原 DEX/资产/原生库成员 CRC＋长度一致，31 个原不压缩成员保留存储方式。CRC/长度是成员构建保真检查，完整 APK 另记录 SHA-256。
- 雷电安装先尝试 incremental 被系统拒绝，ADB 自动回退 streamed 后 Success；后续明确使用 `--no-incremental`。新包与原 6974/1.7.2 并存，未覆盖原包或应用数据。
- 原 Unity6000.3.18f1/IL2CPP/ARM64 在自用包启动，AnimationCPP 报 `models loaded and warmed up successfully`；Yuki 取得真实 onCharacterLoaded 并显示，之后 Nixie→Yuki 切换、回调与截图通过。切角后本机对话隔离，返回 Yuki 历史恢复。另六角色未运行验收，不把下拉选项当全部可用。
- 合成 API 的 5 项真实 UI/HTTP 检查通过：SSE 正文与 DeepSeek disabled 参数；本机 Key 加密/导入暂存删除；401/402 错误保留在自用客户端且不归档失败轮；停止后迟到数据不归档。模拟服务不代替真实网关。
- 使用现有自有网关及 `deepseek-v4.1-flash` 真正完成手机文字请求，收到 14 字符的合成测试答复；不上传桌面日记、记忆或私人历史。第一次手机请求 HTTP503，测试等待超时；随后桌面同协议对照 HTTP200，手机重试收到完整回复。不能据一次重试成功声称长期可用。
- 首轮工具脚本遇到 GBK 输出编码和 apksigner 从同一密码文件读第二遍 EOF，均已修正；首个 UI 测试把尚不存在的历史文件当 XML，测试脚本修正后五项通过。没有把这些失败记成产品通过。

证据位于 `work/android_mod/evidence`：`runtime-20261115-111102/install.txt`、`runtime-20261115-111218/results.json`、`runtime-20261115-111545/results.json`、`characters-20261115-111704/results.json` 及相邻截图；失败和修正另存failure-notes.json，不擦除历史失败。

## 最终预览包与重启检查

`G:\animates\work\android_mod\outputs\20261115-111915\Animates-selfuse-release.apk`，368,337,104字节；SHA-256 `93d2cb71b070ecf080db7612981009abe2eec0ff1b0859b95b5f8d3e0c94d505`。debuggable=false，原包共存；本轮改造Key未嵌入DEX或原始APK，包内无私有provision/签名文件。需要Android11+和可用ARM64原生环境；当前实际设备为雷电14/API34+Houdini，非真机验收。

release-20261115-112014/install.txt保留streamed更新Success；首轮设置自动化发生UiAutomationService already registered冲突，顺序重跑并加唯一临时UI文件后恢复。release-20261115-112420/results.json确认设置界面Key遮蔽、本机保存、冷重启配置/对话保持、Yuki重新加载、关闭调试和无Key嵌入；该次故意不再调用API，real_gateway_release_reply为null，不能当该JSON已测网络。另一次发布API检查确有HTTP失败但未记录具体状态码，不能推断成401或503。最终单次release-api-20261115-112548/results.json确认关闭调试包真正收到RELEASE_API_OK完整回复。工具实测在toolchain-20261115-112616。

同目录配套 `Animates-android-selfuse-phase1-support.zip` 含docs/AGENTS、HANDOFF、CHANGELOG及必要专题/使用说明、可维护新增源码/脚本与安全验证摘要；不含真实Key、bridge_config、Android配置/历史、签名私钥或原始日志。SHA256SUMS排除自身，ZIP内部文件哈希和源文档一致性实际核对。该包为第一阶段可运行预览，语音及其余手机功能仍按上文缺口推进。

## 构建和使用

在项目 PowerShell 中先 `. .\work\android_toolchain\Use-AndroidToolchain.ps1`。SDK 完成后使用已有 G 盘 Python：`work\bridge_env\Scripts\python.exe work\android_mod\tools\build.py`。默认可调试验证包；`--release` 生成不可 run-as 的发布构建。APK 更新使用同一自用签名，原包保持不变。不要删除 `private` 签名/密码或 Android 应用数据，否则更新/加密配置恢复受影响。

默认不随包附任何真实 API Key；在应用“API 设置”填写或由授权本机私有 provision 设置。后者仅用于开发验证，不暴露可任意自动调用 API 的外部组件。实际交付位置、哈希、验证和未验证事项以下方后续实测记录为准。
