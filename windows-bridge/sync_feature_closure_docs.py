"""Current inventory + bounded runtime evidence. Never package config/user DB."""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT=Path(__file__).resolve().parent.parent
work=ROOT/'work';out=ROOT/'outputs/20261113/character-recovery'
inventory=json.loads((work/'client_features.json').read_text(encoding='utf-8'))
native=json.loads((out/'native-features-smoke.json').read_text(encoding='utf-8'))
assert len(native['roles'])==8 and len(native['views'])==5
assert all(r['http']==200 and r['completed'] for r in native['roles']+native['views'])
assert all(r['native_state']['view_phase']=='Steady' for r in native['views'])
report=ROOT/'reverse/00-report/CLIENT_FEATURES_CLOSURE_20261113.md'
text='''# 客户端功能总表与继续实施结果

日期：2026-11-13，Windows1.1.2自用改造副本。依据是原窗口/设置/协议、当前代码、用户反馈与本轮真实原生执行。不是Android1.7.2全功能清单，不包含原厂服务端源码。下列26项为功能分组，不是源码覆盖率。

## 本轮实际做成的内容

- 对8个角色逐一调用原角色回调，确认实际已初始化场景；对5种视图等待原PiPController过渡结束（Steady）与已应用模式，再检查真实窗口几何。已恢复测试前Ani/透明模式。画中画300×450、放大1920×1008；未据此称所有角色动画、主题、多屏或DPI视觉完全验收。
- 角色/视图设置改为原生执行回执；修正模式值先变化、淡入淡出尚未完成就误报成功的问题。回执仅允许8角与5视图，不接任意脚本。过期/取消的未消费指令会清理。
- 原设置新增“连接器”“功能核对”，导航可横向滚动。清单来自client_features.json，随版本交接；配置不回显Token。
- Telegram实现自有Bot私聊文字：getMe验证、getUpdates轮询、消息分片、独立私聊上下文、白名单、错误反馈、偏移持久化，首接跳过积压。原managed-bots/status和init接本机状态/深链，未连接不再返回空成功。已有Webhook/其他轮询产生409时明确报告，不自动删除Webhook。
- QQ实现OneBot v11 HTTP私聊文字：HMAC-SHA1事件签名、私聊白名单、5分钟事件时效、持久去重、独立上下文、自有模型及send_private_msg回执。消息用text段发送，防止回复被当作CQ操作。队列有界，不处理群聊/多媒体，不安装或登录QQ。
- Telegram与QQ默认关闭，没有复用其他项目身份或密钥；真实账号未接入，因此仅完成代码和mock契约验收。外部聊天不读取桌面会话、日记、记忆，仅使用配置角色的已启用persona/style/emotion模板。回复会调用自有模型，开启后的平台通信由用户配置驱动。
- 发现原“重置记忆”之前落到空响应，补原memory-count和DELETE relay到本地记忆软删除/版本快照、角色会话与待整理任务清理；保留日记与角色提示词。保持原确认弹窗。本轮只用临时fixture验证，未删除用户真实数据。
- 未实现接口改为明确501，避免空JSON被当成功。65项回归通过，JS语法及11项原生IL契约通过，原NoOp追踪器与Unity兼容程序集保留。

## 真实模型与延迟复测

最终网关恢复，模型列表HTTP200（3个模型），用两条明确标注为测试的短消息，实际调用当前deepseek-v4.1-flash，使用本机TTS向连接的Unity客户端推送音频。首次首字6069ms、首音频7071ms（TTS首段989ms）；第二次首字1628ms、首音频1654ms（TTS首段25ms）。两次朗读长度6180/4634ms，全部发送12808/5885ms，后者含朗读时长，不能拿来算模型TPS。早先连接失败与恢复共同表明链路波动，不能从两次样本保证稳定速度。

第二条开心测试由模型选择excitement，原Unity活动特效列表在09:49:28Z记录excitement，随后清空。证明真实模型→情绪标记→对应语音段→原特效的链条通过一次，不等于所有情绪选择和角色表现验收。固定测试正文、真实用户正文、密钥不进入证据包；只保存分段计时和特效ID。增加原API页读取已保存网关模型列表入口。实测首条TTS启动约989ms后，已将本机TTS工作进程移到桥接启动阶段预热；新隔离200ms模型测试首音频345/211ms，不额外调用网络模型。此处有两次正常自有模型请求，不是购买服务，实际调用费用未核算。

## 客户端功能清单

| 功能 | 当前状态 | 限制与实际范围 |
|---|---|---|
'''
for item in inventory['features']:
    text+='| '+item['title']+' | '+item['status']+' | '+item['detail'].replace('|','/').replace('\n',' ')+' |\n'
text+='''
## 原版依据与边界

来源：reverse/03-webui-source/src/renderer 下context-menu/App、BottomActionButtons、CharacterHeader，settings/PreferencesPane、CompanionPane、ResetMemoryRow，input、plus-menu、view-mode-popup、diary、onboarding-memory、agent-bridge；renderer/shared/bridges/CharacterControllerBridge与api/character-controller-agent；reverse/02-managed-source/Assembly-CSharp下WindowsUIController、PiPController、FrostedGlassBackgroundView、TelegramStatusService、TelegramLinkService、AccountService和PipecatConversationController。

agent-bridge是云端角色状态/额度桥接，不等于通用电脑控制。原加号菜单注释中的“Send file/Send image”是扩展示例，不能据此算出厂已启用附件功能。原角色/语音资源保留不代表全部服务器功能已经搬到本地。厂商账户、订阅、支付和云更新不在自用等价实现范围；不更改厂商权益。

协议依据：[Telegram Bot API](https://core.telegram.org/bots/api#getupdates)、[OneBot HTTP事件上报与签名](https://github.com/botuniverse/onebot-11/blob/master/communication/http-post.md)、[OneBot发送私聊API](https://github.com/botuniverse/onebot-11/blob/master/api/public.md)。均只用了本机模拟服务验证，无真实外发消息。

## 运行、配置与未解决项

根启动器启动mod_workspace，原设置底部进入连接器。Telegram需自己的BotFather Token与允许的私聊chat_id。QQ需现成OneBot HTTP服务、允许回复的QQ号及事件签名secret，上报到http://127.0.0.1:18081/api/integrations/onebot/events；两边secret相同。Access Token和secret只填本机配置，不发到聊天。先支持私聊文字，不承诺群聊、语音/图片或厂商托管机器人OAuth完全等价。

两种连接器为避免断线歧义造成重复外发，都在处理前记录消费/去重信息，发送失败不自动重试。因此崩溃窗口或发送失败可能丢失该条回复，界面会记录错误；不是可靠消息队列或严格exactly-once交付。聊天历史仅内存。持久元数据在mod_runtime/telegram-offset.json和qq-receipts.json，不随交接包发布。

待完成：真实云端识别准确率/流式识别；真实视觉与视频通话/屏幕理解；自然打断/全双工；原角色音源和全部角色动作主题的逐一体验；日记配图、成熟长期记忆检索；QQ/Telegram真实平台及群聊多媒体；联网搜索与通用电脑控制；跨电脑独立安装。早先自有网关连接失败，最终模型列表和两次真实聊天已恢复；仍有6秒与1.6秒首字波动，不保证长期稳定。新的设置和接口不改变这些未通过结论。

## 产物和恢复

代码：work/native_control.py、telegram_connector.py、onebot_connector.py、client_features.json、bridge_engine/http/settings.py、local_store.py、native-settings/LocalRuntime.cs、LocalWindowActions.cs、local-settings.js/.css，测试test_feature_closure、test_onebot_connector、verify_native_features。恢复目录work/feature-closure-backup-20261113-171904与此前runtime-depth-backup；原安装器和extracted保留。

helper仍以Windows PowerShell5运行compile_runtime_depth.ps1编译，11项IL检查通过。启动器核对具体客户端/桥接身份后重启，不杀未知监听器、不加全局任务。全部新增源码、证据和缓存位于G盘，无新模型或依赖下载。本轮新文档/证据包不包含bridge_config、数据库、原始用户日志或真实平台身份；不是完整安装器。
'''
report.write_text(text,encoding='utf-8')
title='## 当前：客户端总表、8角5视图、原记忆重置与连接器（2026-11-13）'
section='''
当前总表：[客户端功能总表与继续实施](reverse/00-report/CLIENT_FEATURES_CLOSURE_20261113.md)，清单同时进入原设置“功能核对”页（client_features.json，26组，不是覆盖率）。真实逐一加载8角色成功；5视图等待原过渡完成及已应用模式，窗口画中画300×450、放大1920×1008。角色/视图现在以实际执行回执显示结果，不再仅提示已发送；恢复到测试前Ani/透明。仍不代表所有角色动作、多屏/DPI或视觉质量全部验收。

已补原memory-count与DELETE relay到本地记忆软删除/版本快照和对应角色会话清理，保留日记/模板，沿用原重置确认。未知接口明确501，不能空成功。新增原设置“连接器”：Telegram自有Bot私聊文字轮询、独立上下文、偏移；QQ OneBot签名HTTP事件、白名单、持久去重与私聊发送回执。两者默认关闭、没有平台实际外发；mock通过不等于真实账号验收。QQ需要用户已有本机桥接，不安装/登录QQ；群聊与多媒体仍未实现。回复会调用自有模型，不读取桌面会话/日记/记忆，不自动接管Webhook。密钥只在本机。

65项本地回归、JS语法、11项IL通过；证据native-features-smoke.json与tests-feature-closure-20261113.log。入口native_control、telegram_connector、onebot_connector、client_features.json及native helper/页面。恢复feature-closure-backup-20261113-171904；文档与证据新ZIP配套，非独立安装器。AGENTS增加连接器隔离/真实验收规则。当前仍缺真实视频/屏幕理解、自然打断、搜索、电脑控制及跨电脑独立安装，云端识别/连接器仍需用户配置和现场验收；最终网关恢复后增加两条真实对话：首字6069/1628ms，首音频7071/1654ms，第二条真实触发Ani兴奋特效；链路稳定性仍未验收。
'''
handoff=ROOT/'HANDOFF.md';s=handoff.read_text(encoding='utf-8-sig')
if title not in s:
    i=s.index('\n## ');s=s[:i]+'\n'+title+'\n'+section+'\n'+s[i:];handoff.write_text(s,encoding='utf-8')
heading='## 2026-11-13 — 全量功能分组、8角色5视图实测、记忆重置与私聊连接器'
change='''
- 新26组功能总表及原设置功能核对页，按真实验收/保留/适配/缺失分开；角色8角逐一初始化、5视图原过渡Steady与窗口尺寸实测，恢复原角色视图；操作等待原生回执，修正仅模式变量变化的过早成功。
- Telegram自有Bot私聊轮询/白名单/独立上下文/持久偏移及原managed-bots状态和深链接口；QQ OneBot签名HTTP事件/白名单/去重/私聊发送回执，新增原窗口连接器配置。默认关闭，无真实平台外发，真实账号/群聊/多媒体未验收；失败不盲目重试，存在崩溃丢回复窗口，已写明。
- 原重置记忆计数与删除端点接本地软删除、版本快照及对应角色会话清理，保留日记模板；保留原确认弹窗，未对真实用户数据执行重置。未知接口501，杜绝空JSON假成功。新API/连接器不回显密钥、不读桌面对话或私有记录。
- 修改bridge_engine/http/settings、local_store、native helper/JS/CSS；新增native_control、telegram_connector、onebot_connector、client_features、两组测试、真实原生复核与文档脚本。65项mock回归、JS语法及11项IL通过；按身份部署重启。恢复feature-closure-backup-20261113-171904，原基线未动，无新下载。
- 同步AGENTS、HANDOFF、本记录、新CLIENT_FEATURES_CLOSURE专题及副本docs；新文档/元数据ZIP与SHA256位于outputs/20261113/character-recovery，不含配置/数据库/原始日志，非完整安装器。真实模型两条复测首字6069/1628ms、首音频7071/1654ms，实际模型选择excitement并在Unity执行。新增读取网关模型列表。早先连接失败后本轮已恢复，不保证稳定；剩余视频/视觉/自然打断/搜索/电脑控制/独立安装和真实平台连接不标完成。
'''
changelog=ROOT/'CHANGELOG.md';s=changelog.read_text(encoding='utf-8-sig')
if heading not in s:
    i=s.index('\n## ');changelog.write_text(s[:i]+'\n'+heading+'\n'+change+'\n'+s[i:],encoding='utf-8')
docs=work/'mod_workspace/docs'
for n in ('AGENTS.md','HANDOFF.md','CHANGELOG.md'):shutil.copy2(ROOT/n,docs/n)
shutil.copy2(report,docs/report.name);shutil.copy2(work/'client_features.json',docs/'client_features.json')
paths=[ROOT/n for n in ('AGENTS.md','HANDOFF.md','CHANGELOG.md')]+[report,work/'client_features.json',out/'native-features-smoke.json',out/'il-checks.json',out/'local-response-prewarmed-benchmark.json',out/'live-response-feature-closure.json',out/'live-native-effect-metadata.json',out/'feature-closure-network-status.json',work/'native_runtime/tests-feature-closure-20261113.log']
stamp=datetime.now().strftime('%Y%m%d-%H%M%S');package=out/f'Animates_feature_closure_docs_{stamp}.zip'
manifest={'built_local':datetime.now().isoformat(),'scope':'Docs and metadata, not installer','source':'Modified Windows 1.1.2; original baseline preserved','files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
manifest['deployed_helper_sha256']=hashlib.sha256((work/'mod_workspace/Animates_Data/Managed/Animates.LocalWindows.dll').read_bytes()).hexdigest()
with zipfile.ZipFile(package,'x',zipfile.ZIP_DEFLATED) as z:
    for p in paths:z.write(p,str(p.relative_to(ROOT)))
    z.writestr('MANIFEST.json',json.dumps(manifest,ensure_ascii=False,indent=2))
with zipfile.ZipFile(package) as z:
    for n in ('AGENTS.md','HANDOFF.md','CHANGELOG.md'):assert z.read(n)==(ROOT/n).read_bytes()==(docs/n).read_bytes()
digest=hashlib.sha256(package.read_bytes()).hexdigest();package.with_suffix('.zip.sha256').write_text(digest+'  '+package.name+'\n',encoding='ascii')
print(package);print(digest)
