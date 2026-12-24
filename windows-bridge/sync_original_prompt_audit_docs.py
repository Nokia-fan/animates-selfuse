from pathlib import Path
import shutil,datetime,hashlib,zipfile,json
root=Path.cwd()
report='ORIGINAL_PROMPTS_FLOW_20261113.md'
h=root/'HANDOFF.md'
s=h.read_text(encoding='utf-8-sig')
header='## 当前：原版提示词优先与记忆触发复核（2026-11-13）'
section='''## 当前：原版提示词优先与记忆触发复核（2026-11-13）

用户要求提示词和流程优先采用有出处的原版方案，已写入 AGENTS.md。当前依据：[原版提示词与触发复核](reverse/00-report/ORIGINAL_PROMPTS_FLOW_20261113.md)。已恢复的日记注释指向服务端 memorizer 在 conversation flush 后写入；未取得 flush 调度和生成提示词，不能证明六轮、每日定时或模型主动写记忆。找到原 onboarding.card → 用户编辑确认 → 回传的引导记忆卡流程，但不是全部长期记忆算法。前端30秒缓存和日历统计不能当生成周期。

目前在已检索代码及有界导出文本资源中，未找到可确认的原厂角色/情绪/日记/记忆模型提示词；自制 TASK_PROMPTS 和六轮整理仍明确为替代实现，自动整理默认关闭，本轮不改变用户配置或运行策略。没有因找不到原文而编造或替换原方案。后续须取得可追溯原文、用途和版本后再接入，继续保留本地保存和双许可。

最新真人反馈：原绿色连续麦克风已有字幕且自动回复，本项通过用户现场确认；先前章节“连续语音待确认”保留为历史。字幕准确性、长时稳定性和自然打断未通过，当前半双工限制不变。此轮纯调查与文档同步，没有修改执行代码、重启或新增模型请求；未重跑二进制构建和48项回归。文档已同步副本 docs，新增独立文档包，不暗示旧安装器包含本轮更新。

'''
if header not in s:
    pos=s.index('## 当前：连续语音')
    s=s[:pos]+section+s[pos:]
s=s.replace('绿色麦克风真人效果待用户确认。','绿色麦克风现已获用户确认：有字幕且自动回复；准确率和长时表现仍未验收。')
s=s.replace('原连续开关已接本地VAD，真人效果待验收。','原连续开关已接本地VAD，用户确认有字幕且自动回复。')
h.write_text(s,encoding='utf-8')
c=root/'CHANGELOG.md'
s=c.read_text(encoding='utf-8-sig')
entry='''## 2026-11-13 — 原版提示词优先，复核日记/记忆触发证据

- 按用户要求在 AGENTS 中固定“有证据的原版提示词/流程优先”，自制模板须标明来源；不将界面文案、示例或服务器输出当提示词。现有六轮整理明确为替代实现，默认关闭，本轮不修改当前配置。
- 核对 diary.ts、useDiary.ts、记忆卡 App/markers、PipecatConversationController 和 AccountService；有服务端 memorizer/conversation flush 线索及引导记忆卡确认流程，没有恢复服务端调度或生成模板。不能从时区、天数或30秒缓存推出每日生成，也不能确认 LLM 主动写长期记忆。Android 1.7.2 不完整方法仅作旁证。
- 有界检索导出文本（Windows2633、Android31文件）未命中所列提示词/生成关键字，非全部二进制与服务端排除证明。范围、限制、证据路径和下一步见 ORIGINAL_PROMPTS_FLOW_20261113.md。
- 用户最新确认原绿色连续麦克风有字幕且自动回复；更正此前待验收结论。识别准确率、长时稳定性、自然打断仍未验收，半双工限制保留。
- 影响文件：AGENTS、HANDOFF、CHANGELOG、MODEL_MEMORY_AUDIT 增补及新专题；同步 work/mod_workspace/docs。纯调查/文档，没有运行逻辑修改、重启或新增付费调用，不重建 DLL、不重跑48项测试。新增 outputs/20261113/character-recovery/Animates_original_prompt_audit_docs_*.zip 及 SHA256，不覆盖历史包；下一步取得可溯源服务端实现后再接入原模板/触发。

'''
if entry.splitlines()[0] not in s:
    pos=s.index('## ')
    s=s[:pos]+entry+s[pos:]
c.write_text(s,encoding='utf-8')
p=root/'reverse/00-report/MODEL_MEMORY_AUDIT_20261113.md'
s=p.read_text(encoding='utf-8-sig')
update='''## 后续更正：原版优先与真人连续语音确认

原底部连续麦克风已由用户确认有字幕且自动回复；下文待确认是此前历史状态。识别准确率和自然打断仍不作通过。更深入的提示词/触发核对见 [ORIGINAL_PROMPTS_FLOW_20261113.md](ORIGINAL_PROMPTS_FLOW_20261113.md)：原版优先，但目前缺少服务端 flush 调度与提示词，不能用六轮、日历统计或引导记忆卡推定原版长期记忆规则。自制整理保持替代实现标识，默认关闭，本轮未修改运行配置。

'''
if update.splitlines()[0] not in s:s=s.replace('\n\n','\n\n'+update,1)
p.write_text(s,encoding='utf-8')
docs=root/'work/mod_workspace/docs'
for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:
    shutil.copy2(root/name,docs/name)
for name in [report,'MODEL_MEMORY_AUDIT_20261113.md']:
    dest=docs/'reverse/00-report'/name
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(root/'reverse/00-report'/name,dest)
entries={f'docs/{n}':root/n for n in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']}
for name in [report,'MODEL_MEMORY_AUDIT_20261113.md']:
    entries['docs/reverse/00-report/'+name]=root/'reverse/00-report'/name
for name,path in entries.items():
    assert path.read_bytes()==(docs/Path(name).relative_to('docs')).read_bytes(),name
out=root/'outputs/20261113/character-recovery'
stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
package=out/('Animates_original_prompt_audit_docs_'+stamp+'.zip')
def digest(b):return hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(package,'x',compression=zipfile.ZIP_DEFLATED) as z:
    manifest=[]
    for name,p in entries.items():
        data=p.read_bytes();z.writestr(name,data);manifest.append(digest(data)+'  '+name)
    z.writestr('SHA256SUMS.txt','\n'.join(manifest)+'\n')
keys=[v.encode() for k,v in json.loads((root/'work/bridge_config.json').read_text(encoding='utf-8-sig')).items() if k.endswith('_api_key') and isinstance(v,str) and v]
with zipfile.ZipFile(package) as z:
    for name,p in entries.items():
        b=z.read(name);assert b==p.read_bytes();assert not any(k in b for k in keys),'Sensitive content'
sha=digest(package.read_bytes())
package.with_suffix('.sha256.txt').write_text(sha+'  '+package.name+'\n',encoding='utf-8')
print(json.dumps({'package':str(package),'sha256':sha,'doc_files':len(entries),'verified_equal':True},ensure_ascii=True))
