# STATUS — Animates 1.7.2 静态逆向

最后更新：2026-11-12
状态：**静态逆向部分已完成并验收通过**；三个子项如实未完成（见 §5）。

本文档只记录**经复验的断言**。每条断言都标注了支撑文件，可直接重跑验证。

---

## 1. 一句话结论

`G:\animates\Animates.exe` 已完成分层解构：552 条目安装包 / 232 个托管程序集反编译为
21,586 个 C# 文件 / 783 个 WebUI 原始 TypeScript / 2,923 个 Unity 资源导出 /
15 个原生镜像的 2,037 个导出表；并能**重打包成可安装的 exe 且往返校验 0 差异**。

---

## 2. 目标构成（已测量）

| 层 | 对象 | 事实 |
|---|---|---|
| 安装器壳 | `Animates.exe` @ `0x0` | Squirrel 引导 PE32，2,867,712 B，6 节 |
| 载荷 | `Animates.exe` @ `0x2BC200` | ZIP/OPC，552 条目，662.4 MB 解压后 |
| 游戏运行时 | `lib/app/Animates.exe` | Unity **6000.3.18f1** Mono 播放器，681,112 B |
| 托管代码 | `Animates_Data/Managed/` | 232 个 Mono 程序集 |
| WebUI | `lib/app/WebUI/` | Vite/React/TS，241 文件 |
| 原生插件 | `Plugins/x86_64/` | 13 个 DLL |
| 资源 | `Animates_Data/`、`StreamingAssets/aa/` | Addressables + 序列化资源 |

非 IL2CPP、非加壳、非 Electron 外壳。

---

## 3. 验收结果（每一项都复验过，非记忆）

| 项目 | 断言 | 支撑文件 |
|---|---|---|
| 目录完整性 | 9/9 目录存在 | `reverse/` |
| 托管反编译 | **OK=232，失败=0**（日志共 232 行） | `evidence/managed_decompile.log` |
| 反编译结构 | 21,586 文件；**失衡大括号 0 / 失衡括号 0 / 无类型声明 0 / 解码失败 0** | `evidence/decompile_structure.json` |
| WebUI 还原 | **783 个源文件**，来自 63 个 sourcemap | `03-webui-source/_PROVENANCE.json` |
| 资源导出 | 清单 2,981 行 → 磁盘 **2,923 文件**，合并 58，**无法解释缺失 0** | `04-unity-assets/_manifest_reconciliation.json` |
| 原生层 | **15 镜像 / 2,037 导出 / 插件覆盖 13 of 13** | `05-native/_native_inventory.json` |
| `.rsrc` 解包 | 12 块，164,807,835 B | `05-native/rcdata/_manifest.json` |
| Unity 资源 | 16 个序列化文件，66 种类型 | `04-unity-assets/_inventory.json` |
| **重打包往返** | 552 条目；`testzip` 无损坏；`Assembly-CSharp.dll` 回到 1,493,144 B；**stub 前 2,867,712 B 字节一致** | `06-rebuild/Animates_rebuilt.exe` |
| 全树规模 | 25,418 文件 / 1,154,876,701 B | `00-report/manifest.json` |

重打包产物 SHA-256：`dbda6cc703e3b8709147104de07ad752b018d6beab37559d78f5b6abee0310e5`

---

## 4. 核心发现（可直接用于二次开发）

1. **52 个 P/Invoke ↔ 52 个导出完全对应**。引擎 API 分四组：
   `ANI_*`（同步推理）、`ASR_*`（重采样）、`ACC_*`（33 个，异步批量扩散，
   含 `denoiseSteps`/`style`/`seed` 与混合风格变体）、`ABP_*`（流式音频批）。
   声明文件：`02-managed-source/AIAnimation.Runtime/AnimationPluginFunctions.cs`

2. **渲染层↔Unity 协议完整可读**：`03-webui-source/src/shared/msg.ts`，约 64 个
   消息码，双向都带载荷契约；注释直接点明对端是
   `unity/Assets/Scripts/UI/ElectronPipeProtocol.cs`。

3. **Unity 依赖栈可精确还原**（来自 `PerformanceTestRunInfo` TextAsset）：
   addressables 2.9.1、burst 1.8.29、cinemachine 3.1.6、collections 2.6.6、
   mathematics 1.3.3、splines 2.8.4、timeline 1.8.12、ugui 2.0.0、URP 17.3.0、
   sentry 4.2.0、MagicaCloth、ulipsync。

4. **`AnimationCPP.dll` 结构反常且已解释**：165 MB 文件里 `.text` 只有 227 KB，
   其余全是 `.rsrc` 容器（12 块）。其载荷为 10 组神经网络权重 + 2 个辅助块。

---

## 5. 未完成项（如实记录，含原因与续做入口）

### 5.1 神经网络权重未解成 `.onnx`

- **现状**：12 块已定位、切出、哈希、熵分析。全域 Shannon 8.00，无可复用密钥流
  （同族块 XOR 熵 6.76–7.99），`.text` 中 38,207 条指令零 `aes*`/`xgetbv`/`rdrand`。
- **结论**：解密不在本模块，发生在 ORT 加载器内部。
- **续做方式**：动态分析 —— 在 `ACC_LoadModels` 处下断，抓传出的明文缓冲。
- **证据**：`05-native/rcdata/_manifest.json`、`_analysis.json`

### 5.2 `Assembly-CSharp` 未编译成 DLL

- **现状**：本机只有 .NET Framework 4.8 自带 `csc`（**C# 5**）。
  `AnimationMath.Runtime`、`AnimatorStates` **零错误编译通过**；
  `Assembly-CSharp` 报 665 错。
- **归因**：661 错命中现代语法错误码；余 4 个手工核对为同类（`in` 参数、接口内嵌类型）。
  改掉 `in` 后解析器立即跳到下一个新语法 —— 是编译器版本墙，非产物损坏。
- **阻塞点**：nuget.org / globalcdn.nuget.org / pkgs.dev.azure.com 及全部国内
  NuGet 镜像均不可达，无 SDK。
- **续做方式**：任一可用 Roslyn（.NET SDK 或 `Microsoft.Net.Compilers.Toolset`）。
- **证据**：`evidence/recompile_results.json`、`recompile_error_taxonomy.json`

### 5.3 Unity 工程未反序列化回可加载形态

- **现状**：资源已导出、场景层级已生成，但未产出可被 Unity 打开的
  `.prefab`/`.unity`。
- **原因**：需要对 943 个 `Assembly-CSharp` 类型做 MonoBehaviour typetree 映射。
  工作机械但量大，未做。
- **入口**：`04-unity-assets/scenes/*.hierarchy.json` + `02-managed-source/Assembly-CSharp/*`

### 5.4 范围外（非遗漏）

- `AnimateLauncher.exe`（164 MB）已入册未反编译 —— 它是安装/更新器与 WebView 宿主。
- 服务端不在产物内 —— 只有客户端契约（`src/shared/api/`，`animate-server`、Bearer）。
- `Animates_1.7.2_APKPure.xapk`（368 MB）已识别未逆向 —— 独立 Android 目标。

---

## 6. 复现全部结果

```bash
cd /g/animates
python reverse/06-rebuild/repack.py extract --out work/extracted
python reverse/tools/decompile_managed_v2.py     # -> 02-managed-source (232 程序集)
python reverse/tools/validate_structure.py       # 结构校验
python reverse/tools/reconstruct_webui.py        # -> 03-webui-source (783 文件)
python reverse/tools/extract_unity_assets.py     # -> 04-unity-assets 清册
python reverse/tools/dump_asset_dump.py          # 资源导出
python reverse/tools/recover_failed_assets.py    # 8 个首轮失败
python reverse/tools/reconcile_manifest.py       # 逐项对账（须 unexplained=0）
python reverse/tools/dump_scenes.py              # 场景层级（须 unexplained=0）
python reverse/tools/carve_rcdata.py             # -> 05-native/rcdata (12 块)
python reverse/tools/native_inventory.py         # 导出/导入表 (15 镜像)
python reverse/tools/analyse_rcdata.py           # 熵/差分分析
python reverse/06-rebuild/repack.py build --payload work/extracted --out out.exe --verify
python reverse/06-rebuild/verify_roundtrip.py    # 必须打印 ROUNDTRIP_OK
python reverse/tools/recompile_check.py          # 重编译检查
python reverse/tools/classify_compile_errors.py  # 错误归因
python reverse/tools/final_manifest.py           # 重新生成清单
python reverse/tools/verify_status.py            # 校验 STATUS.md 全部 23 条断言
```

`verify_status.py` 是本交付的**唯一验收闸门**：它逐条读取磁盘上的实体，
比对 STATUS.md 里的每一个数字，任何不符即返回非零。当前结果：**23/23 通过**
（`evidence/status_verification.json`）。

验收判据（全部必须成立）：

```
managed_decompile.log           OK 行 == 232，SKIP/ERRTYPE == 0
decompile_structure.json        unbalanced_* == 0, no_type == 0
_manifest_reconciliation.json   unexplained_missing == 0
verify_roundtrip.py             ROUNDTRIP_OK
native_inventory.json           插件覆盖 13/13
```

---

## 7. 目录索引

```
G:\animates\reverse\
  00-report\REPORT.md                    完整技术报告
  00-report\manifest.json                全树统计
  00-report\key_artifacts.sha256.json    15 项关键产物哈希
  00-report\STATUS.md                    ← 本文件（23 条断言由 verify_status.py 校验）
  01-decomposed-inventory\               552 条目清单
  02-managed-source\                     21,586 个 C#（218 程序集目录）
  03-webui-source\                       783 个原始 TS/TSX
  04-unity-assets\                       资源 + 场景 + 对账
  05-native\                             导出表 + 12 块 .rsrc
  06-rebuild\                            exe + repack.py + 校验
  tools\                                 17 个脚本 + dnspy-worker
  evidence\                              日志与校验结果
```

工作目录 `G:\animates\work\extracted`（634 MB）是解包树，可删除后用
`repack.py extract` 重建。`G:\animates\rea`（834 MB）是交叉验证工具链，独立于本交付。

---

## 8. 本文件的已知修正记录

逆向过程中我报告过两个错误数字，均已修正，在此留痕：

- **原生镜像数**：先说 14，实际 13 个插件 DLL；漏了 `crashpad_wer.dll` 与
  `onnxruntime_providers_shared.dll`。现已补入，覆盖 13/13，总计 15 镜像。
- **资源导出数**：先说 2,919，未提首轮 8 个失败。现为 2,923（5 个已恢复，
  3 个证明无数据），并对账至 `unexplained_missing = 0`。
