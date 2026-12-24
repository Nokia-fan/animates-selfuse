# Windows 麦克风小图标位置修正

2026-11-16 UTC+8。本报告接续并更正 `CONTINUOUS_VOICE_UI_20261116.md` 的图标位置实现与当前辅助DLL哈希，其余验证保留为历史。

用户报告折叠麦克风在屏幕中间不能移动，后续允许采用角色旁边的原式入口。原小图标只有点击展开，未连接原window-drag；辅助DLL每帧保持既有锚点，会把外部移动拉回，属于本轮修复的问题。

## 修改行为和原方案来源

默认未自选位置时，小图标贴在角色原生窗口右侧下方，右侧空间不够改左侧，再按显示器工作区限制；随角色窗口移动，不再固定屏幕中间。图标保持64×64逻辑窗口，展开和转写折叠行为保留。

左键按住移动超过5物理像素进入拖动，复用原 `window-drag` → `WebUIWindow.BeginDrag` → `WVH_BeginWindowDrag`；辅助Tick在鼠标按住时暂停钉住窗口，释放后采纳实际位置。原管理器TrackInputDrag继续保存原输入位置；新增独立PlayerPrefs `Local_CompactVoiceCenterX` / `Local_CompactVoiceBottomY` 保存麦克风锚点，避免展开宽窗口的边缘限制改变图标自选位置。自选之后固定在该位置，不再自动跟随角色；重开进程从该本机位置恢复并限制在可用显示器工作区。

来源为 `reverse/02-managed-source/Assembly-CSharp/UI.WebUI.WebUIWindowManager.cs` 的window-drag分支、TrackInputDrag及ShowInputWindow；`UI.WebUI.WebUIWindow.cs` 的BeginDrag。沿用原宿主事件，不启动独立窗口/浏览器。拖动不触发展开；普通单击仍展开，右键不触发拖动。

## 实际验证与限制

- Windows PowerShell 5重新编译辅助DLL成功；JS语法检查、16项合成DOM契约（含5px阈值、拖动后不误展开、下一次正常点击、右键拒绝）通过。15项动作契约和3项主动接话取消契约再次通过。
- 真正Unity主线程/窗口探针12项通过，`work/voice-ui-live-20261116-154256/results.json`。保留原9项窗口/状态检查，新增原生完成位移被接受、等待后不回弹、展开再折叠位置不变三项。当前DPI2：图标128×128物理像素，初始1783,1400，测试移到1663,1320，等待及展开折叠后保持1663,1320；最后恢复初始位置，测试不写自选位置偏好、不移动真实鼠标、不调用模型或麦克风。
- 这是实际原生几何加合成鼠标事件契约，不是已经人工拖动验收；跨不同DPI显示器、真人操作手感及拖动后重启恢复仍待实际确认。窗口位置会按最近显示器工作区限制，未承诺任意多屏布局完全一致。旧报告96×96是当时DPI1.5记录，不是本机固定物理尺寸。
- 本轮没有重新调用上游模型，没有网关恢复的新证据。保持用户选定DeepSeek，不改任何API配置/Key/系统代理，也不把本机连接成功称推理恢复。

## 文件、部署与恢复

修改 `work/native-settings/local-input.js`、`LocalWindowActions.cs`、`LocalRuntime.cs`（增加两个限定原生测试操作）、`work/test_voice_ui.cjs`、`verify_voice_ui_runtime.py`、原input HTML缓存引用及对应部署脚本；其余C#随同构建，非新增业务。`input-test-move/restore`只模拟完成位移并恢复，不保存测试偏好。

备份 `work/mic-drag-backup-20261116-153706`，指针 `work/native_runtime/mic-drag-backup-path.txt`。恢复时先 `work/stop_mod.ps1`，还原对应源、辅助DLL、input HTML及部署JS后再 `work/start_mod.ps1`；备份中的local-input.js需同时复制回原部署local-settings目录。不要只还原JS而保留新旧不匹配的辅助DLL。

辅助DLL SHA-256：`645f6c6ae294aa2c998948ba9a8e2096d07926ac77398a6a7f02e96ab00032a7`。

输入JS SHA-256：`3bbced169baa637df67df11842abe11009b71f0ae809dfdf3d8b9c1a987dbd5b`，缓存版本3bbced169baa，源与部署一致。Assembly-CSharp不变18bb1e2b…，未改原安装器/解包基线、资源、依赖、Android或日记记忆。

重新启动已确认原客户端boot与本地WebSocket连接；日志 `work/mod_runtime/client-20261116-154201.log`，最后记录client3568、bridge10456、18081。测试最后关闭测试输入窗，不自动开启用户麦克风。

## 文档和增量交付

本轮同步AGENTS/HANDOFF/CHANGELOG、功能清单及副本docs；`work/package_mic_drag_update.py`生成 `outputs/20261116/mic-drag/<时间戳>/` 增量源码/辅助DLL/原页面/验证/文档包，非完整安装器。包不含配置、Key、用户DB、对话录音或原始日志；文档源/副本/ZIP一致，清单排除自身并逐项核对ZIP哈希。本轮无下载，无新依赖，全部新文件均G盘。
