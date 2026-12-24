# 官网公开下载与原客户端资源加载链路

后续已完成官方公开Windows当前包下载与解包：[Windows当前包复核](WINDOWS_LATEST_RESOURCE_AUDIT_20261115.md)。本报告保留此前调查时点，“未核对当前安装器”的缺口以新报告补充。

核查日期：2026-11-15（Asia/Ulaanbaatar）。按用户要求查官网，并沿原Windows代码追踪资源分发；未改产品代码、目录、衣服可用状态或DLL，未启动厂商账户请求。

## 官网可见入口

- [Animates官网](https://animates.ai/)主要展示客户端下载；[Animation Inc.主页](https://www.animation.inc/)明确链接iOS、Android、Mac、Windows。
- 官网Windows入口[animates.ai/win](https://animates.ai/win)由网页工具识别为application/octet-stream下载；本机Python HEAD探针为403，不能把探针403当作下载入口不存在或所有用户都无法下载。Mac入口[/mac](https://animates.ai/mac)本机HEAD返回200、application/x-apple-diskimage，Content-Length 429242735；未下载/运行安装器。
- 官网有公开Press Kit链接，浏览结果没有返回可核验文件清单；未核实其中是否有模型/服装，不能称它是Unity资源包，也不能断言只有宣传图。
- 本次公开主页/中文页及官网域名检索未找到面向用户的独立衣服、发型、角色bundle下载页。该结果只限定本次查到的公开入口，不证明官方没有其他受控渠道或新版资源。

## 原代码怎样获得配置和资源

1. WindowsAppLoop.OnAuthTokenRefreshed启动animationConfigService.Fetch(LoginService.BaseUrl, appData.authToken)。AnimationConfigService先取modelVersion=3.1.5，部分动画配置为空时兼容3.0。这里是原动画/角色配置版本，不是聊天LLM型号。
2. 原FetchVersion状态机真实IL确认请求`/api/characters?modelVersion=`，添加Bearer及标准头，再JSON反序列化。角色记录包含assetId、animation、theme等；theme.outfit含cloth/defaultCloth、hair/defaultHair、background，另可含music。这是“使用哪个资源ID”的配置层，不是衣服文件本体。本轮没有向原厂角色接口发送本地自用Token或其他账户凭据。
3. 场景内OutfitCollection保存业务衣服/头发ID和AssetReference。CharacterOutfitsController.Init调用IdToAssetStorage.Fill构建映射；LoadAndPutOn调用LoadAsset，成功拿到Outfit组件后执行原PutOn。
4. LoadAsset状态机先查已加载对象缓存，再查ID对应AssetReference。GetHandle在已有有效OperationHandle时Acquire复用，否则调用AssetReference.LoadAssetAsync<GameObject>；原循环等待并处理超时/失败，取GetComponent<Outfit>。因此仅有服装ID不够，还需要可定位引用和实际组件。
5. Unity Addressables通过catalog把AssetReference/GUID对应到资源位置及bundle依赖，由其资源提供器加载本地/缓存/远端文件。原ContentCatalogProvider.DetermineIdToLoad按远端、本地、缓存hash选择目录，并明确使用`.hash`→`.bin`转换；这条下载不通过聊天LLM API或TTS。
6. AssetBundlesUrlController可通过原生SetRemoteAssetBundlesURL回调接收新的资源基地址，并使用InternalIdTransformFunc重写bundle URL。当前可读代码确认了改写方法，未追全外部原生宿主在每个平台何时下发地址，不把猜测的新版URL写成事实。

代码入口：reverse/02-managed-source/Assembly-CSharp/WindowsAppLoop.cs:202、AnimationConfigService.cs、CharacterOutfitsController.cs、IdToAssetStorage.cs、AssetBundlesUrlController.cs；目录选择实现见Unity.Addressables/UnityEngine.AddressableAssets.ResourceProviders.ContentCatalogProvider.cs:191。部分async恢复源码只有包装方法，本轮直接只读检查实际Assembly-CSharp的MoveNext IL核对关键调用，而不是把包装壳当完整逻辑。

## 已经实取的官方目录

原StreamingAssets/aa/settings.json提供以下确定版本路径，并非猜测枚举：

- hash：`https://assets.animates.ai/20261028121557/StandaloneWindows64/catalog_20261028121557-40686432816-x64.hash`
- catalog：`https://assets.animates.ai/20261028121557/StandaloneWindows64/catalog_20261028121557-40686432816-x64.bin`

本机无认证GET两项均HTTP200；hash为32字节`0c7b96f0203bb51bab1e50d6c97d3bb7`，catalog为12,073字节。远端catalog与当前本机catalog逐字节完全一致，SHA-256均为`b3264914659a12a8907c5f8e88729f54b17b2c596b71da670029d823d703008c`，本机catalog.hash值也相同。

只保存该小目录到G盘work/download_cache/official-resource-audit/catalog-20261115-101333.bin，没有下载整包、bundle或覆盖本机目录；读取限制1MB。本轮未验证所有bundle当前HTTP可用性，目录能访问不代表每个文件均可成功获取。

这只证明**当前Windows客户端指定的这份官方在线目录与本机一致**，没有证明它是所有最新客户端的目录。未核对最新Windows安装器内部是否另有版本/目录，不能据此宣称官网所有版本都没有Nixie第二套。

## 对Nixie缺项的影响

现有服装审计及真实运行定位记录已显示Nixie第二套仅有注册项，无可加载Outfit对象/地址。此次取回完全相同的官方目录，不能直接补出额外的服装或新GUID映射；也没有找到该套的公开独立下载链接。沿这份目录反复下载不能视为已补齐。

下一步若继续查缺项，应核对官方较新Windows发行版是否使用不同catalog/依赖资源，再对对应平台和服装ID作证据比对；不猜版本目录、不把Android bundle直接装进Windows，也不伪造资源或启用尚不可加载项。

## 证据与交接

- outputs/20261115/official-resource-review/20261115-101532/review.json：公开入口、本机HEAD结果、已实取目录/hash、比较结果和相关源文件SHA-256；不含凭据或用户正文。
- work/native_runtime/official-catalog-check-20261115-101333.json：两次公开CDN请求元数据。
- work/native_runtime/inspect-resource-pipeline.ps1和resource-pipeline-il-20261115.txt：只读选定状态机的字符串/调用检查，不输出实际授权值。
- 本轮同步HANDOFF.md、CHANGELOG.md和工作副本docs。无产品/业务配置/依赖变更，未重启、换装或重新跑108项回归；纯调查不需要重新构建。既有换装增量包保持历史内容，本轮无新程序包。
