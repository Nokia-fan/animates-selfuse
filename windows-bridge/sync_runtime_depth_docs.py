"""Incremental handoff and bounded evidence package; no secrets or databases."""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT=Path(__file__).resolve().parent.parent
REPORT='reverse/00-report/RUNTIME_DEPTH_LATENCY_20261113.md'
title='## 当前：延迟实测、本机语音与原生情绪（2026-11-13）'
section='''
当前依据：[延迟与原生情绪后续报告](reverse/00-report/RUNTIME_DEPTH_LATENCY_20261113.md)，优先于下文旧阶段“仍是Edge/语义情绪未接”的描述。已接原effect.start，单次模型请求内输出角色白名单情绪标记，按语音段触发并剥离字幕/TTS/历史；原音频驱动仍保留，日记任务不注入。新增原设置情绪开关、角色/视图特效预览；真实Ani的love/angry/sad进入Unity活动列表并自行清空，其余角色视觉与真实模型语义选取未验收。

当前TTS已切本机System.Speech/Microsoft Huihui Desktop（原在线音色配置保留，可在原API页切回），无需新增模型或依赖。短句独立冷534ms、热11/9ms；200ms模拟模型+真实语音+原协议整链首音频冷1300ms、热216ms，不是线上模型/扬声器体验证明。在线失败支持60秒本机回退，配置改变立即重试，在线连接3秒、模型连接8秒。新增实际语音来源与连接阶段错误。此前成功对话模型首字4.2–4.9秒、首音频8.1–11.3秒，剩余约4秒左右包括分句/TTS；不能用全部朗读耗时衡量TPS。

目前自有网关在连接阶段失败，直连/显式代理/真实IP均未成功，无法验收当前线上模型提速；最后网关与云端ASR域名均连接超时，早前ASR域名曾返回401，网络存在波动，未锁定单一根因。Clash Fake-IP不等于故障，未改全局网络。57项回归、JS语法、11项IL契约通过，修复并发清理重复取消导致识别进程回收问题；已按身份重启恢复实际场景与连接。证据在outputs/20261113/character-recovery；新增代码/缓存均G盘，无新下载。

新增入口：expression_stream.py、character_effects.json、windows_tts.py/.ps1、compile_runtime_depth.ps1、benchmark_local_response.py；原生helper和页面恢复目录runtime-depth-backup-20261113-162744。用户稍后填云端识别密钥；当前识别精度、真人首响、完整视频/自然打断与全部角色情绪仍待验收。QQ/Telegram/搜索/电脑控制未实现；不把本轮局部修复称为全功能复现。独立文档证据包同步到副本docs，不是新独立安装器。
'''
h=ROOT/'HANDOFF.md';text=h.read_text(encoding='utf-8-sig')
if title not in text:
    pos=text.index('\n## ')
    text=text[:pos]+'\n'+title+'\n'+section+'\n'+text[pos:]
    h.write_text(text,encoding='utf-8')
change='''## 2026-11-13 — 真实延迟定位、本机低延迟语音与原生语义特效

- 真实API请求在连接阶段失败；直连、局部代理及保留TLS的真实IP测试均未取到模型响应。最后网关和ASR地址均连接超时，早期ASR401表明链路波动；不把Fake-IP本身当故障、不改全局网络、不伪造模型速度。
- 新常驻本机微软TTS，内存PCM，现配置切windows，保留Edge音色可切回。独立短句冷534ms、热11/9ms；200ms模拟模型+真实语音+原协议整链首音频1300/216ms，仅证明本地链路。在线失败60秒兜底、配置变化重试、3秒连接与模型8秒连接限制，原设置显示实际来源和网络错误。
- 恢复原effect.start，角色白名单/同次LLM内部情绪标记/流式剥离/语音段对齐，无额外分类请求。原设置新增开关与特效预览；真实Ani三种特效进入Unity活动列表后清空；不宣称全部角色或模型语义质量已验收。
- 改bridge_engine/http/settings、WindowsLiveSTT、原生helper与JS；新expression_stream/character_effects、WindowsTTS、独立编译、整链基准与测试。修复重复关闭导致识别子进程回收被取消；最终57项回归无泄漏警告，JS语法及11项IL通过，按身份重启。恢复目录runtime-depth-backup-20261113-162744，原基线不动。
- 同步HANDOFF、本记录、新专题RUNTIME_DEPTH_LATENCY及副本docs；新文档/元数据证据ZIP和SHA256位于outputs/20261113/character-recovery。配置/数据库/原始日志不打包，无新模型或依赖下载；不是完整安装器。下一步实际网关恢复后真人提速与情绪验收、用户补云端ASR密钥；视觉/视频/QQ/Telegram/搜索/电脑控制未完成。

'''
c=ROOT/'CHANGELOG.md';text=c.read_text(encoding='utf-8-sig')
if change.splitlines()[0] not in text:
    pos=text.index('\n## ');c.write_text(text[:pos]+'\n'+change+text[pos:],encoding='utf-8')
docs=ROOT/'work/mod_workspace/docs';docs.mkdir(exist_ok=True)
for name in ('AGENTS.md','HANDOFF.md','CHANGELOG.md'):shutil.copy2(ROOT/name,docs/name)
shutil.copy2(ROOT/REPORT,docs/Path(REPORT).name)
out=ROOT/'outputs/20261113/character-recovery'
files=[ROOT/n for n in ('AGENTS.md','HANDOFF.md','CHANGELOG.md',REPORT)]
files += [out/n for n in ('latency-before.json','live-upstream-benchmark.json','network-route-benchmark.json','final-network-check.json','windows-tts-benchmark.json','local-response-benchmark.json','native-expression-smoke.json')]
files += [ROOT/'work/native_runtime/tests-runtime-depth-20261113.log']
stamp=datetime.now().strftime('%Y%m%d-%H%M%S')
manifest={'built_local':datetime.now().isoformat(),'scope':'Documentation + metadata evidence. Not an installer. Original baseline unchanged.','files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files if p.exists()}}
binary=ROOT/'work/mod_workspace/Animates_Data/Managed/Animates.LocalWindows.dll'
manifest['deployed_helper_sha256']=hashlib.sha256(binary.read_bytes()).hexdigest()
package=out/f'Animates_runtime_depth_docs_{stamp}.zip'
with zipfile.ZipFile(package,'x',zipfile.ZIP_DEFLATED) as z:
    for p in files:
        if p.exists():z.write(p,str(p.relative_to(ROOT)))
    z.writestr('MANIFEST.json',json.dumps(manifest,ensure_ascii=False,indent=2))
with zipfile.ZipFile(package) as z:
    for n in ('AGENTS.md','HANDOFF.md','CHANGELOG.md'):
        assert z.read(n)==(ROOT/n).read_bytes()==(docs/n).read_bytes()
digest=hashlib.sha256(package.read_bytes()).hexdigest()
package.with_suffix('.zip.sha256').write_text(digest+'  '+package.name+'\n',encoding='ascii')
print(package);print(digest)
