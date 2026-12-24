# Windows 收起残留标题栏与被动输入修正

2026-11-19，UTC+8。范围为 `work/mod_workspace` 的Windows自用副本。用户确认“显示不正确”主要指收起后桌面留有最小化/最大化/关闭按钮的小长方形，并补充桌宠可能影响正在玩的游戏手柄输入。本轮没有将这一描述扩大为所有图形渲染故障均已修复。

## 复现和原因

实际原Unity进程中，重放原 `ShowWindow(hwnd,6)` 最小化调用得到：`tool_window=true`、`iconic=true`、`visible=true`、外框276×45、客户区0×0。这与用户描述的工具窗口最小化标题条机制吻合。原UIController默认 `SetHiddenFromTaskbar(main,true)` 将角色设置为工具窗口；此前新增设置的收起调用 `WindowsAPI.MinimizeWindow`，仍使用普通最小化。旧11-19启动前的状态快照也记录276×45，但该旧文件本身不当作新运行证据。

当前透明角色窗口未被computer-use窗口清单枚举；没有截图或真实鼠标操作验收。本轮复现与后续检查均由已在原进程运行的白名单诊断取得Win32状态/几何，不拿静态代码或窗口文件存在冒充可视验收。

原焦点逻辑另有风险：`WindowsAPI.ActivateWindow` 在普通SetForegroundWindow失败后附加输入队列，再模拟Alt按键；`OnSystemForegroundChanged` 在外部全屏应用获得焦点时反复为桌宠重新置顶。这些是代码观察，不能据此认定已找到具体游戏手柄不工作的全部原因。

来源：`reverse/02-managed-source/Assembly-CSharp/WindowsAPI.cs` 的MinimizeWindow、ShowMainWindow、ActivateWindow、SetHiddenFromTaskbar；`WindowsUIController.cs` 的ApplyTaskbarVisibility/OnSystemForegroundChanged；原SystemTrayIcon.HandleTrayActivation仍调用ShowMainWindow。

## 当前行为

1. 设置收起角色改为隐藏至原托盘，不再产生普通最小化小标题栏；原生/系统最小化进入IsIconic时，也由本机Tick隐藏其可见窗口。被动输入、提示、记忆气泡和加载窗一起隐藏，恢复时只重新显示此前确实可见且仍存活的面板。显式设置、日记和托盘菜单仍可操作，不混同于角色的被动附属窗口。
2. 原托盘点击及设置恢复沿同一ShowMainWindow链路，使用不激活的正常窗口恢复，不压缩正常矩形、不强制切前台。保留原角色模式、资源、缩放和PlayerPrefs。
3. 桌面/背景/画中画/全息角色窗口和折叠麦克风增加NOACTIVATE；输入展开即时移除由本轮添加的该标志。明确文字/设置操作仍可请求一次焦点，去掉强制附加输入队列和模拟Alt升级。
4. 外部全屏/覆盖显示器的应用优先，桌宠暂时让出置顶；回到普通桌面时只恢复曾由本轮暂停的置顶。此判断按窗口覆盖范围，并不识别游戏进程或修改游戏设置。
5. 桌面/后台禁用Unity EventSystem的UI导航事件，保留鼠标交互；前台完整应用模式恢复原导航值。实际当前EventSystem的sendNavigationEvents=false。该措施减少手柄/方向导航误触桌宠控件，不移除、禁用或独占手柄设备，不修改驱动/系统权限。

未启用麦克风、发送模型消息、改LLM配置或更换DeepSeek；没有本轮网关恢复证据。Android、语音缓冲、记忆日记和外部连接器业务均未改。

## 修改与构建

新增 `work/native-settings/LocalDesktop.cs`；修改LocalWindowActions/LocalRuntime和 `work/compile_runtime_depth.ps1`，新增白名单desktop诊断操作。原普通最小化重放最多4秒自动退出，测试正常结束立即还原；不接受任意代码。

`work/patch_desktop_windows.ps1` 仅改原Assembly-CSharp四个方法：WindowsAPI.MinimizeWindow、ShowMainWindow、ActivateWindow、WindowsUIController.OnSystemForegroundChanged，将其转接到本机辅助DLL。辅助DLL和原程序集须配套。`verify_desktop_il.ps1` 对修改前后5473个方法体逐指令文本比较，恰好四项变化；四项IL栈检查通过。未重新运行旧全量DLL补丁，不覆盖其他角色、背景、登录或NoOpPerformanceTracer修正。

修改前备份：`work/desktop-window-backup-20261119-183807/`，指针 `work/native_runtime/desktop-window-backup-path.txt`；包括原两DLL及受影响源/构建脚本。构建用Windows PowerShell 5运行compile_runtime_depth.ps1，再运行patch_desktop_windows.ps1（已修补可用-InspectOnly核查）。启动仍为 `work/start_mod.ps1`，停止为 `work/stop_mod.ps1`。

当前Assembly-CSharp SHA-256：`592ca0d4dc88586c4bb05ba0c60088214f7051997c91c516d0fef43854f59bd0`。

当前Animates.LocalWindows SHA-256：`2c2d3df368883f725d76d7f04696d002d78b70fa11377a3cd11de02e2f169308`。

上轮18bb1e2b/645f6c6a为历史配套，不是当前DLL校验值。无下载或新依赖，工具/输出均G盘。最终启动日志 `work/mod_runtime/client-20261119-184639.log`，最后观察client25892、bridge2028、18081，boot与本地WebSocket连接已确认；不等于模型或游戏输入端到端验收。

## 验证结果和边界

- `work/verify_desktop_windows.py`：当前原Unity进程12项通过，证据由 `work/native_runtime/desktop-window-check-path.txt` 指向。三轮收起/原托盘方法恢复均无可见角色残留、不是iconic标题条，正常900×1200尺寸/客户区一致；被动输入一起隐藏和恢复。收起后已是外部前台，配对恢复后仍是外部前台；外部原生最小化也自动隐藏。当前EventSystem导航已关闭。
- 首次最终构建复核 `work/desktop-window-check-20261119-184753/results.json` 的焦点断言失败保留：测试错误要求启动时一定不是本应用前台，实测初始为本应用，而三个hide/shown对均是外部前台。修正为每轮收起后的外部前台作为前置条件，再验证配对恢复未取焦点；不是改宽产品时限，也不是宣称修复了另一个产品根因。
- 原日记隐藏/最大化/还原、麦克风缩放/移动锚点、连续状态无手机兜底共12项原生/合成状态检查再次通过，最新 `voice-ui-live-path.txt` 指向本轮结果。
- `verify_desktop_contract.ps1` 六项独立托管模拟检查通过，验证全屏让位置顶、恢复、重复处理、自己窗口/完整应用模式避让和零句柄焦点失败不注入；这是模拟WindowsAPI契约，不能当真实游戏/手柄测试。
- 15项动作契约、3项取消契约、16项DOM契约通过；PS5编译通过。Python桥接业务未改，不重复声称重跑此前125项全量回归。

真实游戏及手柄、Steam输入层、独占全屏、远程桌面、多显示器/DPI和休眠恢复未实际验收；不能称所有输入设备问题已修复。没有改动游戏或测试用户手柄按键。窗口工具未能取得透明窗口截图，真人可视效果仍待确认。若手柄仍受影响，需要按具体游戏/控制器类型继续定位。

## 恢复和交付

回滚：stop_mod.ps1后，从上述备份同步还原Assembly-CSharp.dll、Animates.LocalWindows.dll、LocalRuntime.cs、LocalWindowActions.cs和compile_runtime_depth.ps1，再start_mod.ps1；不要混配新旧DLL。新增源码/检查工具可以保留但旧编译脚本不引用LocalDesktop。

同步AGENTS.md、HANDOFF.md、CHANGELOG.md、client_features.json与副本docs。新 `work/package_desktop_windows.py` 在 `outputs/20261119/desktop-windows/<时间戳>/` 生成带配套文档/验证和使用说明的增量包；仍依赖现有匹配原资源、Python桥接、WebView2，非完整安装器。包内记录两个新DLL哈希、逐文件清单、自排除manifest、ZIP哈希与文档源/副本/包内一致性。排除配置/Key/DB、用户转写/录音和原始日志；原安装器、解包基线及历史交付保留。
