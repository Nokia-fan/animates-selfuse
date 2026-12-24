# 官方当前Windows安装包与Nixie缺项复核

日期：2026-11-15（Asia/Ulaanbaatar）。本轮按用户要求下载官方公开Windows通道安装包到G盘，独立静态解包、比对资源，不执行安装器或覆盖现用改造版。本报告补充并优先于OFFICIAL_RESOURCE_PIPELINE_20261115中“尚未核对当前Windows发行包”的时点结论。

## 当前结论

官方公开win更新清单目前最高完整版本是**1.1.2**。本次下载的有效Animation Inc签名安装包，与G:/animates/Animates.exe原始基线**整个文件SHA-256完全相同**；内嵌完整nupkg也匹配官方更新清单的SHA-256。因此不仅版本号一致，实际程序载荷及包内资源也一致。

安装包中的catalog没有换目录，仍指向20261028121557/StandaloneWindows64；包内catalog、重新取得的在线catalog与现用改造副本catalog逐字节相同。Nixie集合仍注册两套，但实际资源中只找到第一套衣服及一个发型；缺失ID对应Outfit对象仍未找到。**这次官方公开Windows发行包不能补齐该套，不是用新安装包覆盖改造版就能修好。**

结论限定本次核验的公开win通道和固定官方资源目录，没有检索或断言不存在内测、其他平台或未公开发行资源。没有猜新版本CDN路径、调用厂商账户/订阅接口，或把别的角色/平台资源当作缺失款。

## 来源、下载及验证

| 项目 | 实际结果 |
|---|---|
| 官方入口 | [Animation Inc.主页](https://www.animation.inc/)Windows链接指向[animates.ai/win](https://animates.ai/win)。本机该入口遇Cloudflare校验，浏览器连接/窗口控制也未完成，未将其当“没有下载” |
| 下载地址 | [官方Windows下载主机](https://downloads.animates.ai/windows/win/Animates.exe)。直链线索来自公开Linux使用记录，随后以第一方域名、官方清单、签名和实际文件验证；没有把第三方转存当官方包。未声称本机已完整观察/win的重定向链 |
| 官方清单 | [releases.win.json](https://downloads.animates.ai/windows/win/releases.win.json)，HTTP200；含1.1.2 Full/Delta及1.1.1 Full，公开通道最高1.1.2。文件名规则由[Velopack官方文档](https://docs.velopack.io/distributing/overview)与本机sq.version的win通道核对，不枚举未知版本目录 |
| 文件位置 | work/download_cache/windows-official-20261115-102439/Animates-official.exe |
| 文件大小 | 427,939,400字节（约408.1 MiB） |
| 最后修改响应头 | Wed, 28 Oct 2026 12:53:10 GMT；只是HTTP元数据，不单独当版本证明 |
| 文件版本/包版本 | 1.1.2 / 1.1.2，分别来自PE版本和AnimateApp.nuspec/sq.version |
| Authenticode | Valid，CN=Animation Inc, O=Animation Inc, L=Atherton, S=California, C=US；证书指纹BA7AC953556905112EBC3CC1A7A658E073694830 |
| 整个安装包SHA-256 | cc5dae6fb76a86305f2c7e38e6447b925ef158d0405c0694ca4c218e5df1f753；与原始Animates.exe相同 |
| 内嵌完整包 | AnimateApp-1.1.2-full.nupkg，425,057,708字节，从首ZIP头偏移2,867,712起核对；SHA-256 628b10a041d2dce28f7ee77bda7613959f88a91a0be660b83f456feb0dbaaf1c，与官方清单一致 |
| ZIP完整性 | 实际读取检查所有成员CRC通过；不是仅看文件存在或哈希文本 |

HEAD请求在下载主机返回403，但普通GET及Range请求可成功。下载先保存独立前缀，后续4连接分段续传，逐段核对Content-Range/ETag、总长度并重新组合计算SHA-256。完整文件、ZIP CRC与清单验证后，仅清理本任务自身的24个重复临时分段/前缀，释放427,939,400字节；没有删除用户或其他项目缓存。下载安装包、分段、解包目录均在G盘。

早期通过终端启动独立浏览器配置的方式被自动审批拒绝，工具仅返回blocked by policy；该命令未执行。改用桌面浏览器工具时窗口识别恢复失败，未对不确定窗口输入。最终用公开CDN普通GET完成任务，没有需要用户确认的遗留动作，也未自动运行下载的软件。

## 包内资源检查

独立解包位置：work/windows-release-audit-20261115-102439/extracted。只提取版本信息及Addressables的设置、catalog和bundle，未安装或启动新客户端。

- 本安装包有6个bundle；现用副本另有先前从已知catalog补充的9个bundle，本轮没有用包内6个覆盖现用15个。
- 新包settings.json的确切hash地址仍为https://assets.animates.ai/20261028121557/StandaloneWindows64/catalog_20261028121557-40686432816-x64.hash。
- hash仍为0c7b96f0203bb51bab1e50d6c97d3bb7；catalog为12,073字节，SHA-256 b3264914659a12a8907c5f8e88729f54b17b2c596b71da670029d823d703008c。重新访问原hash/.bin地址均成功，在线文件与安装包及现用目录一致。
- UnityPy对提取bundle中的MonoBehaviour读取错误0。Nixie_OutfitCollection注册衣服69f46e88-ef31-4850-bead-3ea81e0745bb和1bdf048f-b8c6-4738-b23e-1b48ba732f8f；实际找到Nixie_Outfit_01（第一项）和Nixie_Hair_01，未找到第二项的Outfit组件。

已有换装实现对该缺项继续显示资源缺失并禁用；本轮没有修改服装目录可用标记。现有默认款和其他已验收服装沿用原实现，本轮不重复冒称做了新的穿戴/渲染测试。

## 现用副本保护与交接

开始下载前记录了25个受保护文件：当前主DLL/辅助DLL、原WebUI设置脚本、wardrobe目录/模块、HTTP模块及Addressables资源/设置。结束重新逐个计算SHA-256，全部未变。未停止/重启现用客户端、未运行厂商安装器或更新器。仅文档副本按规则同步到mod_workspace/docs。

新增独立工具work/download_latest_windows.py（G盘、唯一目标、分段/ETag校验）和work/audit_latest_windows.py（静态ZIP/版本/清单/目录/Outfit对象及受保护文件检查）。沿用已有Python3.14桥接解释器及Python3.12/UnityPy审计环境，无新依赖。

证据目录work/windows-release-audit-20261115-102439：state.json、download.json、releases.win.json、baseline-feed-comparison.json、audit.json、signature.json、cleanup.json及extracted/。其中均无API密钥、用户对话或厂商账户令牌；下载原文件的SHA另附同目录文本。

配套文档打包工具work/package_windows_release_docs.py使用时间戳独立输出，再核对25个受保护文件及官方EXE哈希；包内源文档/副本/ZIP逐字节比对。

同次更新HANDOFF.md、CHANGELOG.md、本专题和上一轮调查的当前指针，工作副本docs同步。安装包旁另放本轮配套文档ZIP及SHA，含docs/AGENTS、HANDOFF、CHANGELOG、专题和安全验证摘要，文件清单排除自身；不修改下载的签名安装包或历史自用增量包。

下一步若要继续找该套，需官方发布带对应Windows资源与catalog/GUID映射的新版本，或获得明确可核验的官方单独资源；当前不制造下载地址、空替代模型或成功标记。
