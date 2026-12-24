"""Publish docs + safe validation metadata only; excludes private SQLite/config."""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import shutil
import urllib.request
import zipfile

ROOT=Path(__file__).resolve().parent.parent
WORK=ROOT/'work'
TOPIC='reverse/00-report/MEMORY_PIPELINE_20261114.md'


def main():
    log=(WORK/'native_runtime/tests-memory-pipeline-final-20261114.log').read_text(encoding='utf-8-sig')
    assert 'Ran 82 tests' in log and log.rstrip().endswith('OK')
    health=json.load(urllib.request.urlopen('http://127.0.0.1:18081/health',timeout=4))
    req=urllib.request.Request('http://127.0.0.1:18081/api/local/config',headers={'X-Animates-Console':'1'})
    cfg=json.load(urllib.request.urlopen(req,timeout=4))
    flags={k:cfg[k] for k in ('memory_pipeline_enabled','auto_reflection','summary_send_to_api')}
    assert not any(flags.values()),'Keep generation/sharing off for this token-free delivery.'
    assert health['connected_clients']>=1
    assert (WORK/'native-settings/local-settings.js').read_bytes()==(WORK/'mod_workspace/WebUI/local-settings/local-settings.js').read_bytes()
    heading='## 当前：持久会话与自动整理可行性（2026-11-14）'
    handoff=ROOT/'HANDOFF.md';s=handoff.read_text(encoding='utf-8-sig')
    if heading not in s:
        s=s.replace('最近更新：2026-11-13','最近更新：2026-11-14',1)
        s=s.replace('最新桌面依据：[语音缓冲与上下文预算](reverse/00-report/SPEECH_BUFFER_CONTEXT_20261113.md)','最新桌面依据：[无Token记忆整理验证](reverse/00-report/MEMORY_PIPELINE_20261114.md)',1)
        i=s.index('\n## ')
        block='\n\n'+heading+'''

当前依据：[持久整理与摘要实现](reverse/00-report/MEMORY_PIPELINE_20261114.md)，优先于下文旧“Session纯内存/无滚动摘要”的状态。本轮按用户要求仅本机模拟模型/假HTTP服务验证，不调用真实模型、不填Token。82项最终回归及JS语法通过，包含HTTP请求→验证→持久保存、重启标记恢复、限次失败/手动重试、同日归档和摘要批准。不是实际模型质量验收。

已补桌面成功对话存档、恢复最近30轮，按角色隔离；显式启用后空闲默认300秒或跨日可入持久任务，每20秒检查、前台忙时让出，分批最多12轮、不跨对话日期。单次任务滚动摘要、日记、记忆，事务提交；失败三次暂停。按UTC+8归档自动日记，追加撤销许可；记忆仅正文精确去重。原记忆重置清理对应存档/摘要/任务，保留日记。

自动整理、旧按轮整理和摘要聊天开关实际均保持关闭。摘要用于聊天还需总许可及当前版本预览批准，更新后重新批准；整理任务开启本身会上传未整理文字和旧摘要并产生额外模型请求，原设置已说明。QQ/Telegram仍隔离。摘要最多2000字符，原6轮原文与24000字节预算保留；不保证省Token或语义无损。长期相关检索、语义去重/冲突更正、摘要编辑和真实质量/成本仍待实现或验收。

新增conversation_archive.py与test_conversation_archive.py；改engine/http/settings、共用JSON验证、原设置及功能清单。备份work/memory-pipeline-backup-20261114-193936，含私有数据库快照（不打包）；无新依赖/DLL/Android修改。已按身份重启，客户端连接18081/诊断6；启动work/start_mod.ps1。文档和安全元数据另包，非新安装器。

'''
        handoff.write_text(s[:i]+block+s[i:],encoding='utf-8')
    change=ROOT/'CHANGELOG.md';s=change.read_text(encoding='utf-8-sig');heading='## 2026-11-14 — 无Token持久整理、日记归档与摘要许可验证'
    if heading not in s:
        i=s.index('\n## ')
        block='\n\n'+heading+'''

- 新本地会话存档和恢复、持久队列/空闲及跨日触发、限次失败重试/重启回收、滚动摘要/按日日记/精确记忆去重；完整JSON验证后事务提交。自用方案，不冒称原memorizer。
- 原设置增加自动模式、状态/重试、摘要预览/逐版本批准；摘要聊天还需总许可与开关，更新即撤销批准；日记追加撤销单条许可，旧按轮自动与新模式不并发。重置清理对应角色任务防复活。
- 82项最终回归、JS语法、部署资源一致通过；虚构资料/隔离数据库/127.0.0.1假模型HTTP整链，无真实API请求或付费。真实DB迁移前私有备份，按身份重启、实际客户端连接；自动整理和摘要聊天开关仍关。
- 改bridge_engine/http/settings、local_reflection、原生JS、功能清单；新conversation_archive和测试。同步HANDOFF、本记录、新MEMORY_PIPELINE专题及副本docs，日期/来源/验证摘要和SHA256文档ZIP在outputs/20261114/memory-pipeline，不含配置/数据库/令牌/真实用户对话。原安装器/基线/DLL/Android未动，无新下载。
- 未验证：真实模型输出质量/费用/延迟、真人界面使用；未完成语义去重/冲突更正、相关性检索、摘要编辑和存档清理。恢复目录memory-pipeline-backup-20261114-193936；后续有Token再做受控模型验证。

'''
        change.write_text(s[:i]+block+s[i:],encoding='utf-8')
    report=ROOT/TOPIC;s=report.read_text(encoding='utf-8');s+='\n交付核对：最终82项回归通过；JS语法及源/部署一致通过，实际客户端连接至少1个。启用/发送三开关均关闭。启动日志client-20261114-195019.log。\n';report.write_text(s,encoding='utf-8')
    out=ROOT/'outputs/20261114/memory-pipeline';out.mkdir(parents=True,exist_ok=True)
    stamp=datetime.now().strftime('%Y%m%d-%H%M%S')
    metadata={'date':'2026-11-14','validation':'82 unit/integration tests PASS; local fake HTTP provider only; JS syntax PASS',
              'live_connected_clients':health['connected_clients'],'flags':flags,'real_provider_calls_in_validation':0,
              'dependencies':'Existing G: Python bridge environment and original Windows client; no new downloads.',
              'limits':'Real provider quality/cost unverified; semantic consolidation, retrieval and summary editing not implemented.'}
    evidence=out/('verification-'+stamp+'.json');evidence.write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')
    sources={f'docs/{name}':ROOT/name for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md',TOPIC,'reverse/00-report/ORIGINAL_PROMPTS_FLOW_20261113.md','reverse/00-report/MEMORY_AUTOMATION_STATUS_20261113.md']}
    sources['docs/verification.json']=evidence
    for name,source in sources.items():
        dest=WORK/'mod_workspace'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,dest)
    manifest={name:hashlib.sha256(source.read_bytes()).hexdigest() for name,source in sources.items()}
    package=out/('Animates_memory_pipeline_docs_'+stamp+'.zip')
    with zipfile.ZipFile(package,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for name,source in sources.items():z.write(source,name)
        z.writestr('docs/MANIFEST.json',json.dumps({'excludes_self':True,'sha256':manifest},indent=2))
    with zipfile.ZipFile(package) as z:
        for name,source in sources.items():assert z.read(name)==source.read_bytes()
    digest=hashlib.sha256(package.read_bytes()).hexdigest();package.with_suffix('.zip.sha256').write_text(digest+'  '+package.name+'\n',encoding='utf-8')
    print(package);print(digest);print(json.dumps(metadata,ensure_ascii=False))


if __name__=='__main__':main()
