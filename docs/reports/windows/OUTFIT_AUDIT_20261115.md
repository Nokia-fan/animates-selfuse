# Windows角色换装、发型与主题资源核查

后续实现已部署：[原设置换装与验收](WARDROBE_IMPLEMENTATION_20261115.md)。本报告保留调查时点，当前入口状态以新实现报告为准；Nixie第二套仍缺资源。

日期：2026-11-15（Asia/Ulaanbaatar）。本轮只读核查实际部署资源、原恢复代码和本机角色接口；未执行换装、调用模型或下载资源。更新功能清单以记录缺口，不修改运行逻辑或DLL。

## 结论

原Windows客户端确有换装底层，支持独立衣服、头发及发色；原设置有“万圣节主题”开关，可以通过主题关联衣服、发型、背景与音乐。没有在本次追踪到的Windows设置页找到通用自由搭配衣柜，不能把底层类存在说成所有角色均有可用衣柜。

本机8角色的OutfitCollection共注册13个衣服项、8个独立发型项（均含默认项）。15个已部署bundle中的MonoBehaviour全部成功读取，按原Outfit字段匹配到12个注册衣服ID、8个注册发型ID的实际对象。Nixie第二套衣服有注册ID/AssetReference，本机扫描未匹配到实际Outfit对象；目前不能把它视为已完整落地。资源存在和ID匹配仍不等于穿戴成功、渲染正确或可随意跨角色通用。

| 角色 | 注册衣服项 | 本机匹配衣服对象 | 独立发型项/本机匹配 |
|---|---:|---:|---:|
| Ani | 2 | 2 | 2 / 2 |
| Yuki | 2 | 2 | 2 / 2 |
| Mika | 2 | 2 | 1 / 1 |
| Valentine | 2 | 2 | 1 / 1 |
| Nixie | 2 | 1 | 1 / 1 |
| Jareth | 1 | 1 | 1 / 1 |
| Bot | 1 | 1 | 0 / 0 |
| Raccoon | 1 | 1 | 0 / 0 |

0个独立发型项不等于模型没有头部/毛发。数字包括默认服装，不是“额外服装数”。本轮没有通过渲染判断衣服款式、身体覆盖或质量，不根据01/02/13等资产编号编造套装名称。

## 原链路证据

- CharacterOutfitsController.Init将OutfitCollection.outfits/outfitsIds与hairs/hairsIds填进IdToAssetStorage；LoadAndPutOn/PutOn/TakeOff继续使用原装载、骨骼、RBF和布料等实现。CharacterOutfitData保存dressedOutfit、dressedHair、hairColor及回放时间戳；AICharacterController初始化并每帧更新该系统。
- OutfitCollection.cs区分衣服/发型AssetReference与业务ID；OutfitConfig.cs包含clothId/hairId。Outfit.GetId返回自身id，实际对象核对据此进行，不按纹理/网格文件数量推算套装数。
- 原WebUI settings/CompanionPane.tsx只有current.theme.kind为halloween才呈现HalloweenThemeRow，点击发送CHARACTER_THEME_CHANGED；WindowsUIController接收并调用CharacterThemeSettings.SetEnabled，按角色保存到原PlayerPrefs。
- AnimationConfigService.ToTheme从角色服务响应的theme.outfit取得cloth/defaultCloth、hair/defaultHair、background等，CharacterThemeLook.Update按角色启用状态调用原Dress。CharacterTheme.IsKnownKind目前只认halloween。主题开关依赖返回配置，不能只添加一个按钮就认定换装完成。
- 本机实际prefab容器发现Ani_Outfit_01/13、Ani_hair_01/13，Yuki_Outfit_01/02与Hair_01/02，Mika_outfit_01/03，Valentine_outfit_01/04，以及部分BG_Halloween背景。没有据此断言某套衣服就是特定节日款，仍需要原配置或实测确认。

## 当前改造版缺口

本机18081的/api/characters实际返回8角色，每个只有id/title/assetId，没有theme。bridge_http.local_characters的当前实现也是如此。原设置依赖theme才显示万圣节行，所以当前这条主题入口缺少配置来源；本机新“角色/视图”扩展也未提供衣服、头发或发色选择，NativeControl只支持character/view操作。

因此当前状态为“原底层和多数本地资源保留，换装选择/主题配置尚未接通”，不是角色只能有一套，也不是已经开放全部服装。直接填造主题还缺默认/主题衣服对应关系及可用资源核验；Nixie第二套需继续核对缺资源或资源版本。现有服务端隐藏主题配置未恢复，本轮没有请求厂商服务或自行下载补齐。

后续可优先沿用原设置和CharacterOutfitsController：将确认存在的衣服/发型对象做本地目录，使用原默认/主题链或原穿戴方法，按角色保存选择，并以穿戴后ID、加载状态和实际画面验收。原服装绑对应角色骨骼，不能保证跨角色混用；这些属于后续实施，未在本轮执行。

## 证据、验证与交接

- 新只读审计：work/audit_outfits.py，使用已有work/asr_benchmark_env的Python3.12.14和work/audit-python-lib的UnityPy1.25.4，无新依赖。
- 本轮证据：outputs/20261115/outfit-audit/20261115-092321/inventory.json。含注册项、实际Outfit对象ID/名称、prefab容器、每个扫描bundle SHA-256、读取错误数及本机角色接口字段核对；不含配置密钥、用户会话正文或账户数据。
- 实际执行：15个已部署bundle目录项中跳过仅MonoScript定义包，检查其余14个bundle；MonoBehaviour读取错误0。8个服装集合、13个衣服ID/8个发型ID计数和1个未匹配衣服ID有依据。另核Nixie该ID在其场景包只出现在集合注册内；不宣称已扫描所有可能外部缓存或远端资源。
- 未验收：衣服/发型切换、发色保存、主题开关实际画面、布料/口型/动作兼容及Nixie缺项恢复。未重跑与本轮无关的102项程序回归，未重建或重启客户端。
- 同步HANDOFF.md、CHANGELOG.md、本报告、work/client_features.json以及work/mod_workspace/docs。功能清单修改前有独立备份。本轮未产生新客户端包，不改历史交付ZIP和原包基线。
