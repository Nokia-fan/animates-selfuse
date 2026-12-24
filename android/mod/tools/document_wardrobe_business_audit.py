"""Document this read-only audit without changing the installed APK or historical ZIPs."""
from pathlib import Path
import datetime,hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def prepend(path,text):
    content=path.read_text(encoding='utf-8-sig');first,rest=content.split('\n',1);path.write_text(first+'\n\n'+text.strip()+'\n\n'+rest.lstrip('\n'),encoding='utf-8')
def main():
    invdir=Path(json.loads((ROOT/'build/wardrobe-audit-latest.json').read_text())['output']);inv=json.loads((invdir/'wardrobe.json').read_text(encoding='utf-8'));probedir=Path(json.loads((ROOT/'build/business-probe-latest.json').read_text())['output']);probe=json.loads((probedir/'results.json').read_text(encoding='utf-8'));b=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'))
    assert inv['release']==probe['installed_release_sha256']==b['sha256'] and len(inv['collections'])==8 and not inv['parse_failures']
    out=PROJECT/'outputs/20261115/mobile-wardrobe-business-review'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S');out.mkdir(parents=True)
    report='''# 手机版换装资源及业务流程复核

2026-11-15。用户询问“换装又都有吗，业务逻辑目前有没有问题”。本轮对697403/1.7.2-selfuse.3做静态资源/代码审查，并对已安装APK的真实ApiClient做四个合成本机响应探测。没有修改产品Java、资源、配置或APK，没有升级/清除用户应用、操作用户聊天、调用真实模型/厂商账户。本轮只新增调查脚本/报告，不宣称问题已修复。

## 换装的准确现状

上一轮“八角色补齐”指八个默认角色场景加载通过，不等于换装界面/操作/持久化也已完成。当前SelfUseActivity只有选角、API设置、聊天/发送/停止/清空；NativeRuntime未调用changeCloth/changeHair，也没有处理onOutfitChanged/onOutfitLoadingFailed，没有按角色保存/恢复外观。当前手机版用户不能在自用界面直接换装。

原Android JNI确有changeCloth(String,boolean)、changeHair(String)、changeOutfitBackground(String)，并有服装变更/失败回调；接口存在不是当前预览已接通。不能直接搬Windows辅助DLL或以Windows染色读回代替Android验收。

本轮联合读取最终APK所用原六个＋新增九个Android bundle，使用同版Cpp2IL恢复程序集生成TypeTree，实际解出8个OutfitCollection、20个Outfit对象，相关对象解析失败0。按集合中的服装/头发业务ID对照对象，结果如下；数字均包含默认项，不是额外增加数量。

| 角色 | 登记服装 | 找到服装对象 | 独立发型对象 | 当前自用界面换装 |
|---|---:|---:|---:|---|
'''
    for row in sorted(inv['collections'],key=lambda x:x['collection']):
        role=row['collection'].replace('_OutfitCollection','');cloth=sum(x['outfit_object_found'] for x in row['cloth']);hair=sum(x['outfit_object_found'] for x in row['hair'])
        report+=f"| {role} | {len(row['cloth'])} | {cloth} | {hair} | 尚未接入 |\n"
    report+='''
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

'''
    report+=f"- 静态资源：{invdir.relative_to(PROJECT).as_posix()}/wardrobe.json。\n- 真解析器探测：{probedir.relative_to(PROJECT).as_posix()}/results.json。\n- 现用APK仍为{b['apk']}，SHA-256 {b['sha256']}；本轮不生成新APK，不覆盖既有v3交接ZIP。\n- 本轮根三文档、专题、两处副本docs同步；调查资料ZIP在{out.relative_to(PROJECT).as_posix()}，包含安全资源/探测回执和新增脚本，无Key、配置、私钥、用户聊天或原始日志。\n"
    name='MOBILE_WARDROBE_BUSINESS_REVIEW_20261115.md';(PROJECT/'apk-reverse'/name).write_text(report,encoding='utf-8')
    summary=f'''## 当前手机复核：换装未接UI，截断回复与重入取消问题待修（2026-11-15）

当前调查依据：[手机换装与业务复核](apk-reverse/{name})。v3八角色默认加载通过不能扩大成换装通过。本轮实际解出最终15个Android包的8集合/20个Outfit对象：登记13衣服，找到12衣服＋8独立发型；Nixie第二件仅登记未找到对应对象，其余匹配。当前Java界面/NativeRuntime未接changeCloth/changeHair、换装回执或外观持久化；所有组合仍未穿戴验收。

新增B1已用已安装APK实际ApiClient在Android app_process＋本机合成服务复现：SSE/JSON的finish_reason=length均回complete，UI源码随后按普通完整轮保存/报完成，未提示截断。B2静态确认onNewIntent无条件取消当前请求/清partial，不恢复已提交问题；不是所有后台返回必然中断，该UI场景未实测。R1场景失败只改提示、不清加载标志/无超时重试，是否无后续复位回调而卡住仍待故障注入。三项均未修复，不因此前19项/八角色验收而称逻辑无问题。

当前提示词仅通用陪伴模板＋角色名、最多30轮本机历史/默认6轮上下文，无角色专属人设恢复、长期记忆日记或手机语音/PiP/屏幕通知等。建议先修B1/B2、验证R1，再接原JNI换装及保存恢复，Nixie缺项继续禁用。原APK仍697403/v3、哈希不变；本轮无用户应用/配置/聊天操作、真实模型/厂商请求、APK重建或安装。仅新增audit_mobile_wardrobe.py、probe_business_edges.py、文档整理脚本和调查证据；临时reverse/设备探针清理，全部主机产物G盘。

资源回执{invdir.relative_to(PROJECT).as_posix()}/wardrobe.json（相关解析失败0），探测{probedir.relative_to(PROJECT).as_posix()}/results.json（4合成控制/截断项）；根三文档/本专题/当前资源与验收指针/副本docs同步，独立调查ZIP {out.relative_to(PROJECT).as_posix()}。不覆盖旧APK和旧ZIP，不将尚未修复写成已完成。
'''
    prepend(PROJECT/'HANDOFF.md',summary);prepend(PROJECT/'CHANGELOG.md',summary.replace('## 当前手机复核：换装未接UI，截断回复与重入取消问题待修（2026-11-15）','## 2026-11-15 — 手机版换装盘点与业务边界审查（未修改产品）'))
    agents=PROJECT/'AGENTS.md';s=agents.read_text(encoding='utf-8');anchor='## 每次更新必须同步文档';assert anchor in s
    s=s.replace(anchor,'- 手机换装/业务以 `MOBILE_WARDROBE_BUSINESS_REVIEW_20261115.md` 为当前调查依据：八角色默认加载不是换装通过，12服装＋8独立发型对象静态找到但UI未接，Nixie第二服装缺对象。B1截断原因被当完整回复已合成实测，B2新启动Intent无条件取消为静态发现，R1原生场景失败复位待验证；未修复前不得以旧验收概括业务无问题。\n\n'+anchor,1);agents.write_text(s,encoding='utf-8')
    notice=f'> 2026-11-15 业务复核补充：[换装与业务审查]({name})。12服装/8独立发型对象静态存在，Nixie第二服装未找到，当前手机版换装UI/调用/保存尚未接入。新发现截断完成判定及新Intent取消问题尚未修复；原有通过项不覆盖这些分支。本轮未更改APK。'
    for n in ['MOBILE_CHARACTER_RESOURCES_20261115.md','MOBILE_ACCEPTANCE_20261115.md','MOBILE_SELF_USE_SPEC_20261114.md','STATUS.md','README.md']:prepend(PROJECT/'apk-reverse'/n,notice)
    mapping={};docs=ROOT/'docs';shared=PROJECT/'work/mod_workspace/docs'
    for n in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:
        src=PROJECT/n;mapping['docs/'+n]=src
        for d in [docs,shared]:shutil.copy2(src,d/n)
    for n in [name,'MOBILE_CHARACTER_RESOURCES_20261115.md','MOBILE_ACCEPTANCE_20261115.md','MOBILE_SELF_USE_SPEC_20261114.md','STATUS.md','README.md']:
        src=PROJECT/'apk-reverse'/n;mapping['docs/apk-reverse/'+n]=src
        for d in [docs/'apk-reverse',shared/'android']:d.mkdir(parents=True,exist_ok=True);shutil.copy2(src,d/n)
        if n not in ['STATUS.md','README.md']:shutil.copy2(src,shared/n)
    for n in ['audit_mobile_wardrobe.py','probe_business_edges.py','document_wardrobe_business_audit.py']:mapping['tools/'+n]=ROOT/'tools'/n
    mapping['verification/wardrobe.json']=invdir/'wardrobe.json';mapping['verification/business-edge-probe.json']=probedir/'results.json';mapping['verification/MobileApiAudit.java']=probedir/'MobileApiAudit.java'
    hashes={n:sha(p) for n,p in mapping.items()};archive=out/'Animates-mobile-wardrobe-business-review.zip'
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
        for n,p in mapping.items():z.write(p,n)
        z.writestr('SHA256SUMS.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in hashes.items())
        assert all(z.read('docs/'+n)==(PROJECT/n).read_bytes() for n in ['AGENTS.md','HANDOFF.md','CHANGELOG.md'])
    (out/'delivery.json').write_text(json.dumps({'date':datetime.datetime.now().isoformat(),'archive':archive.name,'sha256':sha(archive),'root_docs_match':True,'product_apk_unchanged':b['sha256'],'issues_fixed':False},indent=2),encoding='utf-8')
    (out/'SHA256SUMS.txt').write_text(f'{sha(archive)}  {archive.name}\n{sha(out/"delivery.json")}  delivery.json\n',encoding='utf-8')
    print(json.dumps({'report':name,'output':str(out),'files':len(mapping),'product_unchanged':True,'issues_fixed':False}))
if __name__=='__main__':main()
