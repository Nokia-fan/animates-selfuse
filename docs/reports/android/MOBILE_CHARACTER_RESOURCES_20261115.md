# 手机版八角色本地资源补齐与验收

> 2026-11-15后续自用更新：[MOBILE_USABILITY_VOICE_20261115.md](MOBILE_USABILITY_VOICE_20261115.md)记录697407/v7换装/完整存档/业务修复及独立TTS/STT配置和合成链验收；优先于下方旧时点。真实语音服务/听感、PiP/视觉通知/长期记忆日记仍未完成。

> 2026-11-15 业务复核补充：[换装与业务审查](MOBILE_WARDROBE_BUSINESS_REVIEW_20261115.md)。12服装/8独立发型对象静态存在，Nixie第二服装未找到，当前手机版换装UI/调用/保存尚未接入。新发现截断完成判定及新Intent取消问题尚未修复；原有通过项不覆盖这些分支。本轮未更改APK。

2026-11-15。当前资源/运行依据，补充并优先于MOBILE_ACCEPTANCE_20261115中“仅Yuki/Nixie有资源”的v2时点记录。本轮只补齐角色场景及依赖，不改变聊天协议、API配置、角色加载接口或桌面程序，不把资源补齐称为全部产品完成。

## 找到的资源与平台区别

工作区根bundles有九个补充包，覆盖Ani/Bot/Jareth/Mika/Raccoon/Valentine。其中所有SerializedFile目标平台为19/StandaloneWindows64，Unity6000.3.18f1；不能直接作为Android包。原手机版同版本Yuki样本平台13/Android。本轮.bundle扫描覆盖原手机解包目录、根bundles与自用工作副本，发现这批Windows补充及其副本、原Android六个本地bundle，未发现缺六角色的另一批本地Android包；不是对所有压缩包内资源的穷举。

原手机assets/aa/catalog.bin实际有15条bundle位置：6条本地＋9条远端。九条远端已写明20261027195315/Android的完整文件名及依赖，未猜测Windows文件名或替换平台标记。按这些确切公开HTTPS地址下载九个对应Android包，总计277106854字节。HTTP无厂商账号/认证字段，未调用支付、账户或模型API。每包核响应总长度、UnityFS、SHA-256、Unity6000.3.18f1和平台13；再与原六包一起核外部CAB引用闭合，缺失0。

Unity平台限制依据：[官方AssetBundle平台说明](https://docs.unity.com/en-us/engine/6000.0/manual/assets-and-media/assets-managing-runtime/assetbundles-section/platforms)。原始Windows补充包、XAPK/四split、原安装和桌面均保留不改。

## 实际改造

- 新inspect_mobile_catalog.py按已恢复BinaryStorageBuffer的长度前缀、动态字符串链读取目录；prepare_character_resources.py下载和审查，缓存均work/download_cache/android-characters-20261115。
- 九个资源写进独立自用副本assets/aa/Android。目录仅将九条远端bundle字符串链的nextId改为原六条正在使用的RuntimePath/Android前缀；目录长度/角色GUID/业务键/依赖/CRC/版本映射保持。每处前后字节在resources.json可核。
- catalog.hash重算，自用settings仅将m_DisableCatalogUpdateOnStart设为true，避免启动远端目录覆盖本地引用。CharacterCatalog原有本地清单自动识别新增六场景，八角色可选；不增加厂商权益条件。
- build.py升级697403/1.7.2-selfuse.3；验证原未改运行成员170个、原存储契约29个。catalog.bin/catalog.hash/settings.json三成员是明确记录的改动，不再称所有173成员完全不变；九新bundle在最终APK逐一SHA匹配。签名和16K/4字节对齐实际通过。

修改前备份work/android_mod/backups/characters-20261115-132526，旧v2 APK/源码文档ZIP与原四split继续保留。下载有断流/一次URLError，保留完整及分段数据后续传；初次UnityPy文件读句柄造成WinError32改名失败，改为内存读取后完成。构建脚本初次语法检查发现多余括号，修正后才构建。验收包签名后记录阶段发生参数变量被循环变量覆盖的AttributeError，修正并重新验签、逐一比DEX/运行成员/实际二进制Manifest，再补写记录；没有将记录失败冒充测试通过。不隐去这些工具失败或称一次全过。配套包首次整理在创建ZIP前发生资源清单变量名错误，修正后重新打包，未改变APK。

## 运行验证：角色资源无需联网

独立固定包inc.animation.animate.selfuse.validation，全新UID，没有用户历史/Key。四DEX逐字节相同，native/assets等183运行成员的CRC/长度/压缩方式与待发正式包一致；包名、资源命名空间、名称、debuggable及移除INTERNET权限是明确差异。运行时dumpsys确认无INTERNET权限，未改模拟器网络/系统设置，也未依靠厂商登录或联网缓存补资源。正式自用包保留网络权限供自有API。

| 角色 | 首轮加载 | 首轮切换含截图秒 | 第二轮 |
|---|---|---:|---|
| Yuki | 通过 | 7.19 | 通过 |
| Nixie | 通过 | 9.67 | 通过 |
| Bot | 通过 | 12.11 | 通过 |
| Raccoon | 通过 | 10.21 | 通过 |
| Jareth | 通过 | 11.92 | 通过 |
| Ani | 通过 | 11.97 | 通过 |
| Mika | 通过 | 11.94 | 通过 |
| Valentine | 通过 | 10.27 | 通过 |

首次启动到Yuki就绪（含新鲜UI查询）21.78秒。八角色首轮同进程逐个原生onCharacterLoaded回调、截图，第二轮连续切换全部通过；逐张检查首轮截图可见对应角色且无整模粉色/空白（只代表默认视角/服装，不保证所有细节）。Ani强制停止后换PID离线冷启动13.18秒，新进程原生回调与截图通过。筛选日志无CRC mismatch、错误平台、bundle加载失败或FATAL EXCEPTION；不等于长期性能/所有图形效果已验。

正式包同签名覆盖现有自用版，更新前后API地址/模型哈希、Key遮蔽与非空、同角色显示历史哈希一致。debuggable=false、run-as拒绝、APK无Key嵌入、安装APK哈希及原版四split哈希实际复核；未把用户原历史发送给模型。验收包最终卸载，未携带真实API Key，reverse清理；桌面与原版程序不改。本轮无模型调用；API功能沿用v2既有合成/真实调用结论，不冒充本轮重测。

## 产物、证据与构建

APK：work/android_mod/outputs/20261115-133601/Animates-selfuse-release.apk，619271516字节，SHA-256 bf391c23e448eb9d9c9e6684b49c8a91cfa92b435b0e46e55be8a8bb3fdad5eb。同目录Animates-android-selfuse-v3-support.zip、README.md、delivery.json和自排除SHA256SUMS.txt；ZIP含根三文档、当前报告、Java/下载/构建/验收源码及安全回执、测试截图，无私钥/配置/用户聊天/原始日志/调试APK。

资源与平台清单：work/android_mod/evidence/character-resources-20261115-133326/resources.json。运行回执：work/android_mod/evidence/acceptance-20261115-133640/bundled-characters.json；正式更新/数据保留：同目录final-release.json；截图bundled-*.png及本机筛选日志保留。之前未完成的character-resources-时间戳目录不删除，下载最终清单为当前依据。

构建：先运行G盘Python环境下prepare_character_resources.py（使用现有apk-reverse/toolchain/pyenv以提供UnityPy，下载/临时/缓存仍G盘），生成build/character-resources.json指针及已审查资源；点源work/android_toolchain/Use-AndroidToolchain.ps1后用work/bridge_env/Scripts/python.exe运行tools/build.py --release。资源准备会复用已完成且哈希匹配的本机回执。构建仍依赖原四包baseline、G盘工具链和本机private签名，不是从反编译C#完整重建Unity工程。

## 未验证与下一步

只实测雷电14.0.36/Android14/API34/ARM64经Houdini。真机、所有衣服/头发/背景/镜头组合、长时间切换与内存占用未验证。v2首次50秒启动窗口失败仍作为历史性能观察保留，本轮用时不能推翻其发生。语音/口型音频、真人麦克风/打断、PiP/后台、屏幕/相机/通知、长期记忆日记及完整原界面仍未完成；离线仅指角色资源。下一步仍按手机语音/原推理播放停止链推进。

回退不卸载用户包、不清数据：旧v2版本码较低，不承诺直接覆盖；如需保留配置回退，应以同签名和更高版本码重建旧源码并核资源。此回退流程未实际测试。
