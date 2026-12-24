"""Synchronize current resource acceptance findings into project handoff documents."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1]
def prepend(path,text):
    old=path.read_text(encoding='utf-8-sig');first,rest=old.split('\n',1)
    path.write_text(first+'\n\n'+text.strip()+'\n\n'+rest.lstrip('\n'),encoding='utf-8')
def main():
    b=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'));meta=json.loads((ROOT/'build/validation-latest.json').read_text(encoding='utf-8'));qa=Path(meta['output']);r=json.loads((qa/'bundled-characters.json').read_text(encoding='utf-8'));f=json.loads((qa/'final-release.json').read_text(encoding='utf-8'));pointer=json.loads((ROOT/'build/character-resources.json').read_text());respath=Path(pointer['manifest']);resources=json.loads(respath.read_text(encoding='utf-8'))
    assert r['passed'] and f['release_updated'] and f['validation_package_removed'] and f['same_role_history_preserved'] and f['api_configuration_preserved']
    rel=Path(b['apk']).relative_to(PROJECT).as_posix();qarel=qa.relative_to(PROJECT).as_posix();resrel=respath.relative_to(PROJECT).as_posix()
    report=f'''# 手机版八角色本地资源补齐与验收

2026-11-15。当前资源/运行依据，补充并优先于MOBILE_ACCEPTANCE_20261115中“仅Yuki/Nixie有资源”的v2时点记录。本轮只补齐角色场景及依赖，不改变聊天协议、API配置、角色加载接口或桌面程序，不把资源补齐称为全部产品完成。

## 找到的资源与平台区别

工作区根bundles有九个补充包，覆盖Ani/Bot/Jareth/Mika/Raccoon/Valentine。其中所有SerializedFile目标平台为19/StandaloneWindows64，Unity6000.3.18f1；不能直接作为Android包。原手机版同版本Yuki样本平台13/Android。本轮.bundle扫描覆盖原手机解包目录、根bundles与自用工作副本，发现这批Windows补充及其副本、原Android六个本地bundle，未发现缺六角色的另一批本地Android包；不是对所有压缩包内资源的穷举。

原手机assets/aa/catalog.bin实际有15条bundle位置：6条本地＋9条远端。九条远端已写明20261027195315/Android的完整文件名及依赖，未猜测Windows文件名或替换平台标记。按这些确切公开HTTPS地址下载九个对应Android包，总计{sum(x['bytes'] for x in resources['downloads'])}字节。HTTP无厂商账号/认证字段，未调用支付、账户或模型API。每包核响应总长度、UnityFS、SHA-256、Unity6000.3.18f1和平台13；再与原六包一起核外部CAB引用闭合，缺失0。

Unity平台限制依据：[官方AssetBundle平台说明](https://docs.unity.com/en-us/engine/6000.0/manual/assets-and-media/assets-managing-runtime/assetbundles-section/platforms)。原始Windows补充包、XAPK/四split、原安装和桌面均保留不改。

## 实际改造

- 新inspect_mobile_catalog.py按已恢复BinaryStorageBuffer的长度前缀、动态字符串链读取目录；prepare_character_resources.py下载和审查，缓存均work/download_cache/android-characters-20261115。
- 九个资源写进独立自用副本assets/aa/Android。目录仅将九条远端bundle字符串链的nextId改为原六条正在使用的RuntimePath/Android前缀；目录长度/角色GUID/业务键/依赖/CRC/版本映射保持。每处前后字节在resources.json可核。
- catalog.hash重算，自用settings仅将m_DisableCatalogUpdateOnStart设为true，避免启动远端目录覆盖本地引用。CharacterCatalog原有本地清单自动识别新增六场景，八角色可选；不增加厂商权益条件。
- build.py升级697403/1.7.2-selfuse.3；验证原未改运行成员{b['runtime_member_fidelity']['verified_members']}个、原存储契约{b['runtime_member_fidelity']['stored_contracts']}个。catalog.bin/catalog.hash/settings.json三成员是明确记录的改动，不再称所有173成员完全不变；九新bundle在最终APK逐一SHA匹配。签名和16K/4字节对齐实际通过。

修改前备份work/android_mod/backups/characters-20261115-132526，旧v2 APK/源码文档ZIP与原四split继续保留。下载有断流/一次URLError，保留完整及分段数据后续传；初次UnityPy文件读句柄造成WinError32改名失败，改为内存读取后完成。构建脚本初次语法检查发现多余括号，修正后才构建。验收包签名后记录阶段发生参数变量被循环变量覆盖的AttributeError，修正并重新验签、逐一比DEX/运行成员/实际二进制Manifest，再补写记录；没有将记录失败冒充测试通过。不隐去这些工具失败或称一次全过。

## 运行验证：角色资源无需联网

独立固定包inc.animation.animate.selfuse.validation，全新UID，没有用户历史/Key。四DEX逐字节相同，native/assets等{meta['runtime_members_equal']}运行成员的CRC/长度/压缩方式与待发正式包一致；包名、资源命名空间、名称、debuggable及移除INTERNET权限是明确差异。运行时dumpsys确认无INTERNET权限，未改模拟器网络/系统设置，也未依靠厂商登录或联网缓存补资源。正式自用包保留网络权限供自有API。

| 角色 | 首轮加载 | 首轮切换含截图秒 | 第二轮 |
|---|---|---:|---|
'''
    second={x['role']:x['loaded'] for x in r['second_switch_cycle']}
    for row in r['roles']:report+=f"| {row['role']} | {'通过' if row['loaded'] else '失败'} | {row['switch_s']} | {'通过' if second[row['role']] else '失败'} |\n"
    report+=f'''
首次启动到Yuki就绪（含新鲜UI查询）{r['fresh_yuki_startup_s']}秒。八角色首轮同进程逐个原生onCharacterLoaded回调、截图，第二轮连续切换全部通过；逐张检查首轮截图可见对应角色且无整模粉色/空白（只代表默认视角/服装，不保证所有细节）。Ani强制停止后换PID离线冷启动{r['cold_ani']['startup_s']}秒，新进程原生回调与截图通过。筛选日志无CRC mismatch、错误平台、bundle加载失败或FATAL EXCEPTION；不等于长期性能/所有图形效果已验。

正式包同签名覆盖现有自用版，更新前后API地址/模型哈希、Key遮蔽与非空、同角色显示历史哈希一致。debuggable=false、run-as拒绝、APK无Key嵌入、安装APK哈希及原版四split哈希实际复核；未把用户原历史发送给模型。验收包最终卸载，未携带真实API Key，reverse清理；桌面与原版程序不改。本轮无模型调用；API功能沿用v2既有合成/真实调用结论，不冒充本轮重测。

## 产物、证据与构建

APK：{rel}，{b['bytes']}字节，SHA-256 {b['sha256']}。同目录Animates-android-selfuse-v3-support.zip、README.md、delivery.json和自排除SHA256SUMS.txt；ZIP含根三文档、当前报告、Java/下载/构建/验收源码及安全回执、测试截图，无私钥/配置/用户聊天/原始日志/调试APK。

资源与平台清单：{resrel}。运行回执：{qarel}/bundled-characters.json；正式更新/数据保留：同目录final-release.json；截图bundled-*.png及本机筛选日志保留。之前未完成的character-resources-时间戳目录不删除，下载最终清单为当前依据。

构建：先运行G盘Python环境下prepare_character_resources.py（使用现有apk-reverse/toolchain/pyenv以提供UnityPy，下载/临时/缓存仍G盘），生成build/character-resources.json指针及已审查资源；点源work/android_toolchain/Use-AndroidToolchain.ps1后用work/bridge_env/Scripts/python.exe运行tools/build.py --release。资源准备会复用已完成且哈希匹配的本机回执。构建仍依赖原四包baseline、G盘工具链和本机private签名，不是从反编译C#完整重建Unity工程。

## 未验证与下一步

只实测雷电14.0.36/Android14/API34/ARM64经Houdini。真机、所有衣服/头发/背景/镜头组合、长时间切换与内存占用未验证。v2首次50秒启动窗口失败仍作为历史性能观察保留，本轮用时不能推翻其发生。语音/口型音频、真人麦克风/打断、PiP/后台、屏幕/相机/通知、长期记忆日记及完整原界面仍未完成；离线仅指角色资源。下一步仍按手机语音/原推理播放停止链推进。

回退不卸载用户包、不清数据：旧v2版本码较低，不承诺直接覆盖；如需保留配置回退，应以同签名和更高版本码重建旧源码并核资源。此回退流程未实际测试。
'''
    (PROJECT/'apk-reverse/MOBILE_CHARACTER_RESOURCES_20261115.md').write_text(report,encoding='utf-8')
    headline=f'''## 当前手机：八角色Android资源随包并通过离线加载（2026-11-15）

最新依据：[手机版角色资源与验收](apk-reverse/MOBILE_CHARACTER_RESOURCES_20261115.md)，优先于下方v2“另六角色缺资源”的历史结论。根bundles九包确为Windows64，未直接混装；改按原Android catalog中的确切九URL取得对应Android/6000.3.18f1资源，共277106854字节，SHA/平台/长度及CAB依赖闭合通过。全部下载/缓存/临时/证据均G盘。

自用副本将九个bundle放入assets/aa/Android，二进制catalog仅改九条路径前缀链、重算hash并关闭启动catalog远端更新；原场景GUID/依赖/CRC/接口保持。CharacterCatalog自动识别，八项现在可选。build.py 697403/1.7.2-selfuse.3，新工具inspect_mobile_catalog/prepare_character_resources/verify_bundled_characters/document_character_release/package_character_release，build_validation新增仅验收去INTERNET，finalize版本检查取构建记录。备份work/android_mod/backups/characters-20261115-132526。

独立无INTERNET验收包与正式四DEX、native/assets一致：八角色两轮连续切换及逐图默认形象检查通过，Ani换PID离线冷启/新原生回调通过；无筛选资源错误。正式包已同签名覆盖，配置/Key遮蔽非空/同角色显示历史哈希保留，关闭调试/原四包哈希通过，验收UID已卸载。未用用户历史发模型请求，本轮无API调用；不重测或扩大v2聊天验收。

APK {rel}，{b['bytes']}字节，SHA-256 {b['sha256']}。原未改运行成员{b['runtime_member_fidelity']['verified_members']}个保真，catalog/settings三成员有意更改逐项记哈希，新九bundle SHA核对；签名/对齐通过。同目录配套v3源码文档ZIP、说明及哈希清单，根三文档/专题/副本docs同步。依赖和构建方式见专题；原始包/桌面/旧APK和ZIP保留。下载断流/WinError32文件句柄/脚本语法检查失败与修正记录在专题。

真机、全部外观组合、长时内存/性能未验。v2首启超50秒历史观察保留；语音/PiP/屏幕/通知/记忆日记/完整原UI未因本轮完成，下一步手机语音链。
'''
    prepend(PROJECT/'HANDOFF.md',headline)
    prepend(PROJECT/'CHANGELOG.md',headline.replace('## 当前手机：八角色Android资源随包并通过离线加载（2026-11-15）','## 2026-11-15 — 八角色Android资源补齐、本地目录与离线运行验收'))
    agents=PROJECT/'AGENTS.md';text=agents.read_text(encoding='utf-8');old='- Android当前运行以 `MOBILE_ACCEPTANCE_20261115.md` 的697402/v2验收为准；随包只确认Yuki/Nixie，其他角色先核资源，不能让缺场景选择进入已知卡住路径。'
    new='- Android当前角色运行以 `MOBILE_CHARACTER_RESOURCES_20261115.md` 的697403/v3验收为准；原Android目录对应九bundle已随包，八角色离线两轮/冷启通过。根bundles九个Windows64包不能直接混入APK，补资源必须核目标平台、原目录/依赖、SHA及实际加载；缺资源仍保留加载保护。v2聊天功能验收见 `MOBILE_ACCEPTANCE_20261115.md`。'
    assert old in text;agents.write_text(text.replace(old,new),encoding='utf-8')
    notice='> 2026-11-15 资源更新：当前697403/v3已补齐原Android目录对应的九个包，八角色离线两轮切换及Ani新进程冷启通过，正式更新保留配置/历史。详见[角色资源与验收](MOBILE_CHARACTER_RESOURCES_20261115.md)。下文仅两角色/另六缺资源描述保留为旧版时点；语音等缺口不因此消失。'
    for name in ['MOBILE_ACCEPTANCE_20261115.md','ANDROID_SELF_USE_PHASE1_20261115.md','MOBILE_SELF_USE_SPEC_20261114.md','MOBILE_DESKTOP_PORTABILITY_20261115.md','MOBILE_TOOLCHAIN_READINESS_20261115.md','STATUS.md']:prepend(PROJECT/'apk-reverse'/name,notice)
    prepend(PROJECT/'apk-reverse/README.md','Current role resources (2026-11-15): [Eight-role Android resource packaging and offline checks](MOBILE_CHARACTER_RESOURCES_20261115.md). Version 697403/v3 is installed with configuration/history preserved. Nine matching Android bundles from the original catalog are local; all eight roles loaded twice without INTERNET permission, and Ani cold-started in a new process. Windows supplemental bundles were not reused. Earlier two-role notes below are historical; speech and other product gaps remain.')
    print(json.dumps({'report':'MOBILE_CHARACTER_RESOURCES_20261115.md','root_docs_updated':True,'apk':rel}))
if __name__=='__main__':main()
