# 原客户端设置换装、发型与发色接入

日期：2026-11-15（Asia/Ulaanbaatar）。本报告是当前换装实现依据，补充并优先于OUTFIT_AUDIT_20261115中的“入口尚未接通”。原安装器/解包基线和Android不改。

## 使用方式

角色右键→设置→底部“服装 / 发型”，选择当前角色的服装、发型，点“应用并保存”。发色使用颜色选择器，勾选“同时应用发色”后保存；染色效果随原头发贴图变化。角色/视图页也有“服装、发型与发色”按钮。窄窗口底部导航沿用原横向滚动布局，原窗口最小化/最大化和人物缩放入口保留。

选择按角色写入原PlayerPrefs的独立AnimatesLocal_Wardrobe_前缀；切换角色、退出重启后自动恢复。“恢复角色默认”用原默认服装/发型及颜色配置，移除本扩展保存的选择。默认值在每次原角色场景初始化后、恢复保存选择前捕获，不用自制默认ID代替原启动配置。

当前可选12个衣服项、8个发型项，均包括默认项：Ani/Yuki各2衣服2发型；Mika/Valentine各2衣服1发型；Nixie当前1衣服1发型；Jareth1衣服1发型；Bot/Raccoon各1衣服、无独立发型项。6个有独立头发的角色均完成染色读回测试。Bot/Raccoon禁用发型/发色控件，0个独立发型不表示角色没有毛发。

## 沿用原版的部分及扩展边界

- 原设置仍使用现有Unity/WebView宿主和nativeApiFetch中继；新增/api/local/wardrobe GET/POST，没有独立浏览器控制台。设置JS在原底部导航加入换装页和角色页入口。
- LocalRuntime现有Unity UpdateData钩子调用LocalWardrobe.Tick；主线程反射调用原CharacterOutfitsController.LoadAndPutOn和ChangeHairColor，继续由原代码处理穿脱、骨骼、RBF、布料、时间戳及材质。不在后台线程调用Unity，也没有另做一套角色网格替换系统。
- 原AssetStorage缓存复用场景中已加载的默认Outfit源对象，解决部分角色默认资源未在Addressables定位表中单独注册的问题；不伪造缺失服装，缓存随原场景寿命结束。
- Mika等已有原调色组件时直接复用。Ani/Yuki等未序列化绑定该组件的头发，在材质名属于hair且所有材质声明_BaseColor的渲染器上，按需创建原OutfitColorController，随后仍调用原ChangeHairColor。该绑定属于自用适配，不标为恢复的原厂设置功能。混合非头发材质或不支持_BaseColor的渲染器不会纳入此补接；染色会受原贴图影响，不保证RGB选择与最终发丝颜色完全一致。
- 恢复默认会移除扩展染色控制器对应的已穿发型实例，并经原加载/穿戴链重新生成原发型，从源材质恢复，避免用统一白色覆盖原材质的不同默认颜色。
- 原主题开关需要厂商theme配置；本轮没有编造万圣节主题映射，也没有自动替换背景或音乐。新衣柜直接调用原穿戴链，和恢复原服务端主题配置是不同工作。

## 完成回执与错误处理

Python按角色和本地审计目录验证ID；其他角色ID、Nixie未确认项、非法颜色、未知字段及含糊恢复请求在派发前拒绝。命令和结果有独立随机ID，NativeControl共用锁与角色/视图切换串行；状态超过4秒或角色加载/改变时拒绝陈旧操作。原生场景改变立即发布未就绪状态。

原生任务依次加载服装、发型、改色，等实际穿戴ID、衣服渲染器和原调色插值状态符合目标后才保存并发成功回执；界面按钮等待回执，不凭提交成功显示已完成。发生异常时尝试恢复先前衣服/发型/颜色，回退结果写在失败回执中，失败不保存新选择；跨场景不会给新角色保存旧请求。API等待超时发按ID取消请求，原任务在返回后检查并尝试回退；原加载方法没有可传入的取消令牌，因此超时不能等同于已瞬间停止，须刷新实际状态。

本地状态/命令位于work/mod_runtime/wardrobe-*，不进交接包。服装目录work/wardrobe_catalog.json来自本轮前的实际bundle审计，缺项保留说明且disabled。没有通过客户端修改厂商账户、权益或资源服务。

## Nixie第二套的复核

原集合注册第二个衣服ID 1bdf048f-b8c6-4738-b23e-1b48ba732f8f及AssetReference，但实际扫描未找到匹配Outfit对象。已部署Nixie场景bundle与原解包文件SHA-256一致，未因本次改造裁掉资源；bundles补充目录无Nixie专用补包。原运行时Addressables定位器对该引用也未返回资源位置。

默认Nixie衣服引用同样未在独立Addressables表中定位，但随场景已经加载，已缓存其原源对象并实测穿戴/还原；第二套没有这个已加载对象可以复用。现阶段不能确定这是原集合遗留项还是尚缺对应Windows资源/catalog映射，不能仅通过删门控生成服装。设置中“服装2（资源缺失）”不可选，服务端也拒绝，不会显示空成功。未调用厂商接口、下载其他平台资源或用别人的服装冒充。

## 实际测试与证据

| 检查 | 本轮结果及范围 |
|---|---|
| Python回归 | 108项通过，168.771秒，work/native_runtime/tests-wardrobe-20261115.log；含6项新增目录/角色隔离、缺项/颜色/字段校验、陈旧状态、匹配回执、失败与超时ID检查，其余为既有回归；不是108项真人操作 |
| 原生8角色 | 最终wardrobe-live-20261115-095657.json：8角色26项通过，包括12个可用衣服、8发型、6角色颜色；每角色恢复默认通过。ID和渲染器数量来自真正原客户端，不是mock。色彩检查含原控制器当前值与材质_BaseColor读回；未用截图逐项判断衣服外观/布料穿插 |
| 第一轮与修正 | 早期原资源加载测试8角色通过，但只有原绑定调色的角色可染色；之后补接原调色控制器并做上述最终26项。初次PS5编译因旧C#不允许catch内await失败，改为catch记录错误、外部异步回退后实际编译通过；不把编译失败记为通过 |
| 保存/恢复 | wardrobe-persistence-20261115-095955.json：Ani衣服2/发型2/#96B8D9保存，切到Mika再切回、彻底停止/重启真正程序后均恢复目标ID和材质颜色；最终恢复角色默认，保存标记false。不是仅重读配置文件 |
| 设置表单 | JS语法通过，6项DOM/宿主契约检查通过：导航、实际提交字段、缺项禁用、恢复请求、无发型控件及错误不报成功。测试宿主为mock，不把它称作原窗口截图验收 |
| 原窗口 | 一次性本机请求调用原OpenSettingsFromUser，原日志确认settings reused-shown；Windows自动化仍未返回原透明/设置窗口。未伪造窗口句柄、未对其他窗口点击，可视布局/手工点击与全部穿搭视觉质量仍待真人核验 |
| 既有原生契约 | 新辅助DLL的3项主动语音取消隔离契约通过；背景复用补丁InspectOnly通过，Assembly-CSharp哈希未改。不是重复验收全部语音/情绪/视图功能 |
| 最终运行 | client-20261115-100055.log，18081/诊断6、1个Ani连接，默认服装/头发、保存标记false。最终日志所查ArgumentOutOfRange/NullReference/IndexOutOfRange/MissingMethod/TypeLoad异常计数0；不据此保证长时无错 |

辅助DLL SHA-256：a94ede3772bf814639ea5d096e3bf3f493f2d3924ad0761d52db25270e2a1ef7。

Assembly-CSharp SHA-256仍为18bb1e2b48b1a1f51ba50871f0c03a264ea4beb322f72ea28bd2bb81574f08e5，原已有主线程/活动钩子与背景修复继续保留；不改NoOpPerformanceTracer。JS缓存版本3821f59b8ca0。

## 入口、依赖、交付及回退

新增work/wardrobe.py、wardrobe_catalog.json、native-settings/LocalWardrobe.cs、test_wardrobe.py、test_wardrobe_ui.cjs、verify_wardrobe_runtime.py、verify_wardrobe_persistence.py；修改bridge_http.py、LocalRuntime.cs、原local-settings.js、compile_runtime_depth.ps1、client_features.json；部署辅助DLL、WebUI JS及settings/index.html。

构建：身份核对停止work/stop_mod.ps1；Windows PowerShell5执行work/compile_runtime_depth.ps1（TEMP/TMP放G盘work/download_tmp）；按JS内容哈希刷新原settings HTML查询版本，再work/start_mod.ps1。无新模型/依赖下载，沿用已有Python环境、原Unity组件与WebView2。

备份work/wardrobe-backup-20261115-094116，含修改前辅助DLL、Assembly-CSharp（本轮未改）、HTTP/设置/构建源码和部署资源。回退先停止，恢复该目录对应配套文件，移除仅本轮新增的wardrobe.py/目录依赖时同步恢复旧HTTP，最后启动；不要只换回旧DLL而留下新调用。用户新保存的独立PlayerPrefs前缀可保留，原程序不会读取；本轮没有执行回退。

新打包脚本work/package_wardrobe_update.py使用显式文件白名单、时间戳输出、包内文档/副本逐字节校验和本机已配置密钥的内存比对，验证时不回显密钥。

本轮更新HANDOFF/CHANGELOG、专题及旧核查当前指针、功能清单，工作副本docs同步。outputs/20261115/wardrobe提供新时间戳增量更新ZIP，带docs/AGENTS、HANDOFF、CHANGELOG、使用/验证说明、安全摘要和自排除SHA清单；ZIP另记SHA-256。增量包需现有上述Assembly-CSharp版本和原资源/运行环境，不是完整独立安装器；无密钥、bridge_config、用户数据库/正文或原始日志，历史ZIP不覆盖。
