# Animates 完整性、闭环与成本复核

复核日期：2026-11-12。范围：`G:\animates\reverse`、原 Windows 安装器、解包目录和已有 9 个补充资源包。未修改原版二进制、账户、订阅或系统设置。

## 结论

现有成果是较全面的静态分析材料，以及能够保留原客户端载荷的重封装产物。**尚不是能从源码完整构建的产品，也不是脱离厂商后台即可完成所有功能的离线程序。**

原始 `Animates.exe` 含完整的已出厂 Windows 客户端载荷，不是只有一个在线下载入口。但“包含客户端载荷”与“包含整个服务系统”是两回事。服务端、账户数据库、会话服务和完整云端能力不在本交付中。

## 已完成与缺口

| 范围 | 本次核查结果 | 可以得出的结论 |
|---|---|---|
| 已有静态验收 | `verify_status.py` 23/23 通过 | 支持该脚本覆盖的文件/清单断言；部分检查读取既有 JSON，不等于重做反编译、编译或功能验收 |
| Windows 客户端载荷 | 原安装器、解包树、新重封装按每个文件 SHA-256 独立比对，结果见新 `audit.json` | 用于证明文件保真，不能证明新安装器可完成安装 |
| 原包构成 | Unity 播放器、Mono、232 个托管 DLL、WebUI、原生插件和部分 Addressables 资源 | 已具备原客户端的主体文件 |
| C# 恢复 | 21,586 个反编译文件；未发现 `.csproj` | 可供阅读和修复，不是可直接构建工程 |
| WebUI 恢复 | 来源清单记录 783 个文件；当前目录没有 `package.json` 和锁文件 | 不能复现完整前端构建 |
| Unity 工程 | 没有经过验证的可加载 Unity 项目及完整场景恢复 | 不能宣称已恢复编辑器工程 |
| 本地动画推理 | 原 `AnimationCPP.dll`、ONNX Runtime/DirectML 仍在包内；C# 有 `ACC_LoadModels` 入口 | 保留原二进制加载路径；未验证推理实际执行，未恢复可独立使用的明文模型 |
| 登录与语音会话 | 客户端请求厂商账户和会话接口 | 依赖服务端，不能仅凭客户端本地闭环 |
| 付费与额度 | 订阅由 RevenueCat 查询；会话接口处理 HTTP 402 | 重新封装不会取消付费与额度依赖 |
| 角色与场景资源 | 原目录有本地资源，且配置包含远程 catalog 地址 | 不是全部内容均已离线化 |
| 9 个补充 bundle | 独立收录在客户端归档的 `SupplementalBundles/` | 没有改 catalog/缓存映射，不能保证程序自动发现或版本兼容 |
| 系统依赖 | 此机是 Windows 11 x64，发现 WebView2 157 安装目录 | 仅说明本机存在该环境；归档没有包含 WebView2 安装包，也不保证其他电脑已具备系统运行库 |
| 实际运行 | 未执行新安装器、登录、会话、摄像头、音频或支付测试 | 功能与可安装性均未完成验收 |

## 对旧结论的修正

1. `STATUS.md` 标题使用“1.7.2”，但 Windows 包 `AnimateApp.nuspec` 的版本是 **1.1.2**。不能用安卓文件名证明 Windows 也是 1.7.2。
2. 旧报告把主要编译错误归结为旧编译器，证据不足。`BonesMapping.cs` 有 `<InterpolateYOfMissingBones>g__SaveOriginalBonePositions|11_0` 这样的非法 C# 源码名称；`AIAnimation.Runtime/AnimationGenerationCPP.cs` 保留 `<LoadModelsAsync>d__19` 和 `<>t__builder`。这些需要修正反编译/异步恢复及工程配置，不能认定只升级编译器即可解决。
3. 大括号/括号平衡不证明源码可以编译、语义正确或行为等价。两个小程序集编译成功也不证明其行为与原程序集等价。
4. 缺少 AES 指令不能证明模型一定在 ONNX Runtime 内解密。高熵数据、指令检索只能支持有限的静态观察；具体格式和解码路径仍需验证。
5. ZIP 往返与引导器字节一致不能证明可安装。新 EXE 经 Windows 签名检查为 `NotSigned`；不能当成带有效厂商签名的正式安装包。

## 外部依赖证据

- `02-managed-source/Config.Runtime/BuildConfig.cs`：生产 API 主机为 `api.animates.ai`。本报告不转录其中的认证字段。
- `02-managed-source/Assembly-CSharp/LoginService.cs`：认证、账户、角色选择等客户端接口。
- `02-managed-source/Assembly-CSharp/PipecatSessionService.cs`：`POST /api/voice/session`，需要 Bearer；依赖返回的 `token` 和 `wsUrl`；处理 401/402。
- `03-webui-source/src/shared/api/account-agent.ts`：由服务端 AccountAgent 推送余额、额度和权益。
- `03-webui-source/src/shared/api/diary.ts`：日记接口客户端；本地没有对应服务端实现。
- `03-webui-source/src/shared/api/revenuecat.ts`、`src/renderer/subscription/data.ts`：订阅及价格来自远端产品数据。
- 解包树 `Animates_Data/StreamingAssets/aa/settings.json`：启用启动时 catalog 更新，远端主机 `assets.animates.ai`。
- `02-managed-source/Assembly-CSharp/UI.WebUI.WebUIManager.cs`：明确检测 WebView2 Runtime，缺少时 UI 初始化失败。

## 成本

**此次本地核查与压缩没有购买软件、订阅或调用付费模型。** 这不代表当前对话服务、电脑电费、原程序订阅或未来云端调用免费。

原产品是免费下载、订阅扩展功能的服务。[美国 App Store 官方产品页](https://apps.apple.com/us/app/animates-life-companions/id6758621319) 在本次查询中列出 Whisper 7.99/63.99 美元、Heartbeat 19.99/159.99 美元、Presence 39.99/319.99 美元。列表未在每个金额旁标明周期，因此这里不把较低/较高金额直接认定为 Windows 月费/年费。Windows 实付、税费、币种、额度和周期以其结账页为准；没有登录账户查询或购买。

[官方条款的订阅与 Tokens 说明](https://animates.ai/terms) 说明功能可能需要订阅和额度，消耗随功能及用量变化。客户端文件不能用于核算厂商真实推理成本，也不能证明某个固定金额能无限使用。

若目标是自己的完整系统，成本至少包括：对话模型输入/输出、语音识别分钟数、语音合成用量、服务托管和状态存储、网络及资源分发、本地渲染/推理用电，以及代码修复、后端实现与维护。目前没有选定模型/供应商、日用量、并发和账单，**无法给出可靠的每月金额或人日预算**。

## 此次产物与验证边界

- 新重封装安装器：`G:\animates\reverse\06-rebuild\Animates_repacked_20261112.exe`。原客户端文件重封装；不是从反编译源码重新编译。未验证安装。
- 客户端文件归档：`G:\animates\outputs\20261112\Animates_client_files_20261112.zip`。`App/` 保留客户端文件，`SupplementalBundles/` 保存已有补充 bundle，附使用范围说明。不是已验收的免安装版或离线完整版。
- 独立校验摘要：`G:\animates\outputs\20261112\audit.json`。
- 逐文件清单：`G:\animates\outputs\20261112\payload-sha256.json`。
- 复验脚本：`G:\animates\reverse\06-rebuild\audit_delivery.py`。输出归档使用独占创建，已有结果时不会覆盖。

本次完成的是完整性调查和重封装。全功能闭环仍需恢复可构建工程、明确并实现缺失的后台能力、补齐资源映射与运行依赖，最后进行安装、冷启动、断网和各功能的实际验收。没有依据把这些未完成工作标为已通过，也不以打包完成替代它们。
