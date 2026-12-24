# 手机版换装资源及业务流程复核

> 2026-11-15后续自用更新：[MOBILE_USABILITY_VOICE_20261115.md](MOBILE_USABILITY_VOICE_20261115.md)记录697407/v7换装/完整存档/业务修复及独立TTS/STT配置和合成链验收；优先于下方旧时点。真实语音服务/听感、PiP/视觉通知/长期记忆日记仍未完成。

2026-11-15。用户询问“换装又都有吗，业务逻辑目前有没有问题”。本轮对697403/1.7.2-selfuse.3做静态资源/代码审查，并对已安装APK的真实ApiClient做四个合成本机响应探测。没有修改产品Java、资源、配置或APK，没有升级/清除用户应用、操作用户聊天、调用真实模型/厂商账户。本轮只新增调查脚本/报告，不宣称问题已修复。

## 换装的准确现状

上一轮“八角色补齐”指八个默认角色场景加载通过，不等于换装界面/操作/持久化也已完成。当前SelfUseActivity只有选角、API设置、聊天/发送/停止/清空；NativeRuntime未调用changeCloth/changeHair，也没有处理onOutfitChanged/onOutfitLoadingFailed，没有按角色保存/恢复外观。当前手机版用户不能在自用界面直接换装。

原Android JNI确有changeCloth(String,boolean)、changeHair(String)、changeOutfitBackground(String)，并有服装变更/失败回调；接口存在不是当前预览已接通。不能直接搬Windows辅助DLL或以Windows染色读回代替Android验收。

本轮联合读取最终APK所用原六个＋新增九个Android bundle，使用同版Cpp2IL恢复程序集生成TypeTree，实际解出8个OutfitCollection、20个Outfit对象，相关对象解析失败0。按集合中的服装/头发业务ID对照对象，结果如下；数字均包含默认项，不是额外增加数量。

| 角色 | 登记服装 | 找到服装对象 | 独立发型对象 | 当前自用界面换装 |
|---|---:|---:|---:|---|
| Ani | 2 | 2 | 2 | 尚未接入 |
| Bot | 1 | 1 | 0 | 尚未接入 |
| Jareth | 1 | 1 | 1 | 尚未接入 |
| Mika | 2 | 2 | 1 | 尚未接入 |
| Nixie | 2 | 1 | 1 | 尚未接入 |
| Raccoon | 1 | 1 | 0 | 尚未接入 |
| Valentine | 2 | 2 | 1 | 尚未接入 |
| Yuki | 2 | 2 | 2 | 尚未接入 |

合计登记13件服装，找到12件服装对象＋8个独立发型对象。Nixie第二件业务ID 1bdf048f-b8c6-4738-b23e-1b48ba732f8f 有集合登记，但15包中没有同ID的Outfit对象；其余登记项找到对应对象。Bot/Raccoon没有独立发型项，不表示角色没有毛发。

“对象存在”只证明静态资源包含该项；本轮未逐项穿戴、验证GUID→Addressables加载/默认恢复、布料/骨骼效果或手机切角/重启外观恢复。仍不能把20对象称为20项手机换装验收通过，也不能保证所有换装资源齐全。Nixie第二套与Windows调查一致，但这里是重新读取Android包得到的独立结果。

## 基础业务已验证的边界

沿用MOBILE_ACCEPTANCE_20261115中v2真实网关/短期上下文与合成错误/取消/切角隔离、配置加密/恢复记录；v3四DEX与v2逐字节相同。上一轮v3八角色两轮离线/冷启通过及配置/显示历史哈希保留，仍有效。此前测试不覆盖本轮发现的finish_reason=length或请求中收到新启动Intent，不能据此概括业务逻辑无问题。

## 本轮发现的业务问题

| 编号 | 问题和影响 | 证据级别 | 当前状态 |
|---|---|---|---|
| B1 | 模型明确结束于输出上限，仍返回complete；界面随后显示“文字回复完成”并按普通完整轮保存，用户看不到截断原因 | 实际执行已安装APK真实ApiClient，SSE/JSON均复现；界面保存行为由源码确认，本轮未操作用户界面复现入库 | 未修复 |
| B2 | singleTask Activity收到onNewIntent后无条件cancel(false)，会断开正在回复的请求、清空partial；已提交问题此前已从输入框清除，该取消路径不恢复问题 | SelfUseActivity.onNewIntent/submit/cancel静态确认；普通任务恢复与收到新Intent不同，未把所有后台返回都判作必然中断；该界面场景未实测 | 未修复 |
| R1 | onSceneLoadingFailed分支仅改状态文本，不清loading/unloading，也未见本地加载超时/显式重试。若收到此失败且没有后续能复位的角色回调，后续选择可能被loadWanted的状态门阻挡 | NativeRuntime与原NativeBridge失败回调静态观察；底层是否同时派发其他回调及实际故障恢复未验证 | 待故障注入验证，不称已复现 |

B1位置：ApiClient.content丢弃非流finish_reason；流分支把任何非null finish_reason记为finished，最终只要正文非空就complete。SelfUseActivity.complete不接收结束原因，直接加入user/assistant并显示完成。正确处理应保留停止原因，对length明确显示截断并提供后续处理；是否保存部分文本需明确标记，不能静默冒充完整。不能把此前“未收到结束标志的断流会报错”当成覆盖length：length是明确结束原因，当前恰好被当正常完成。

B2应区分普通唤起与明确配置/角色更新；只有显式更新、切角或用户停止等需要取消。不能为修它而关闭已有切角隔离/迟到回复保护。R1需按真实原生生命周期设计复位/重试，不直接清所有标志导致两个加载并发。

## B1实际探测方法

从pm path取得当前已安装release路径，sha256sum与v3记录一致。只将一个独立Java探针DEX放入模拟器/data/local/tmp，用Android app_process通过CLASSPATH读取该已签APK的实际ApiClient/ClientConfig；探针不装进用户应用、不读取其私有文件、不创建Activity/Unity、不写历史或配置。Android本机127.0.0.1通过临时ADB reverse连接主机仅本机监听的合成HTTP服务。服务只有SSE/JSON各stop和length四个固定输入，完全不带Key、用户资料或真实模型请求。四项均调用complete，length两项携带SYNTHETIC_CUTOFF，确认当前解析器不区分截断。

探针运行在Android shell进程，不是Activity UI验收；“界面会普通归档”的结论来自同APK对应SelfUseActivity源码。结束后移除本轮reverse端口及临时探针DEX；未操作模拟器全局网络/系统设置。对B2/R1没有伪造已执行通过。

## 产品缺口与后续顺序

- 当前提示词是ApiClient.payload中的通用中文陪伴助手模板＋角色名；未恢复原厂角色专属模型提示词。原角色模型/服装存在不代表性格、人设、语气和记忆业务已经还原。
- 本机每角色仅保留最多60消息/正常30轮，默认请求上下文6轮/24000 UTF-8文本字节；超限丢较旧完整轮以满足预算。这是短期上下文，不是完整存档、长期记忆或语义摘要。
- 语音/TTS与口型音频、真人麦克风和自然打断、PiP/后台、看屏幕/相机/通知、长期记忆与日记、完整原版界面仍未接入。基础Java自用入口不是完整原Compose业务复刻。
- 建议先修B1/B2并补相应边界验收，单独验证R1故障恢复；换装接上原JNI/成功失败回调/按角色持久化/默认恢复，资源清单拒绝Nixie缺项；再按已定手机语音路线推进。没有新增对厂商账户/权益或支付服务的修改范围。

## 证据与产物

- 静态资源：work/android_mod/evidence/wardrobe-business-audit-20261115-135336/wardrobe.json。
- 真解析器探测：work/android_mod/evidence/business-edge-probe-20261115-135515/results.json。
- 现用APK仍为G:\animates\work\android_mod\outputs\20261115-133601\Animates-selfuse-release.apk，SHA-256 bf391c23e448eb9d9c9e6684b49c8a91cfa92b435b0e46e55be8a8bb3fdad5eb；本轮不生成新APK，不覆盖既有v3交接ZIP。
- 本轮根三文档、专题、两处副本docs同步；调查资料ZIP在outputs/20261115/mobile-wardrobe-business-review/20261115-135902，包含安全资源/探测回执和新增脚本，无Key、配置、私钥、用户聊天或原始日志。
