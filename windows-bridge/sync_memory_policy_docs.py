"""Safe metadata and documentation delivery for the user-specified policy."""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import shutil
import urllib.request
import zipfile

ROOT=Path(__file__).resolve().parent.parent
WORK=ROOT/'work'
TOPIC='reverse/00-report/MEMORY_DIARY_VISION_POLICY_20261114.md'


def main():
    log=(WORK/'native_runtime/tests-memory-policy-final-20261114.log').read_text(encoding='utf-8-sig')
    assert 'Ran 87 tests' in log and log.rstrip().endswith('OK')
    health=json.load(urllib.request.urlopen('http://127.0.0.1:18081/health',timeout=4))
    req=urllib.request.Request('http://127.0.0.1:18081/api/local/config',headers={'X-Animates-Console':'1'})
    cfg=json.load(urllib.request.urlopen(req,timeout=4))
    assert not cfg['llm_memory_enabled'] and not cfg['diary_daily_enabled']
    assert health['connected_clients']>=1
    assert (WORK/'native-settings/local-settings.js').read_bytes()==(WORK/'mod_workspace/WebUI/local-settings/local-settings.js').read_bytes()
    h=ROOT/'HANDOFF.md';s=h.read_text(encoding='utf-8-sig');heading='## 当前：LLM主动记忆、每日定时日记与默认视觉（2026-11-14）'
    assert heading not in s,'Already synchronized; do not duplicate historical records.'
    s=s.replace('桌面运行结论沿用11-13','桌面当前依据见最新机制报告',1)
    s=s.replace('[无Token记忆整理验证](reverse/00-report/MEMORY_PIPELINE_20261114.md)','[记忆/日记/视觉新机制](reverse/00-report/MEMORY_DIARY_VISION_POLICY_20261114.md)',1)
    i=s.index('\n## ')
    block='\n\n'+heading+'''

最新依据：[用户指定三条机制](reverse/00-report/MEMORY_DIARY_VISION_POLICY_20261114.md)，替代下文旧空闲统一整理。记忆仅由桌面聊天LLM调用标准request_memory_summary工具发起，支持SSE分片/非流式，一次工具续答；本轮成功保存后请求排队。后台只写记忆/滚动摘要。普通正文不触发记忆，后台不宣告工具，不递归触发。

日记独立每日后台定时，默认UTC+8 02:00整理前一天完整自然日及更早积压；可在原设置改时分。每20秒检查，前台忙时让出，离线/退出期间不执行，重启后到当日时间补做；只写日记，不顺带写记忆。两类任务独立进度及启用许可；旧按轮/空闲自动运行已停用，旧字段/历史任务兼容保留但不自动执行。

图片允许发送时默认用当前聊天LLM；视觉地址/模型留空即可。配齐独立视觉配置时走独立服务，不混用密钥；不自动拍照/截图，视频及真实识别质量未验收。统一输入预算、摘要逐版本批准、日记/记忆许可继续保留。

87项最终回归与JS语法通过，含本机假HTTP工具回执续答→记忆入队/保存、两类任务不串写、每日时间边界、普通正文不触发、非法工具拒绝、图片两路路由。没有真实模型Token调用，新记忆/定时日记开关保持关闭；真实思考模型工具兼容、主动作出整理决策、日记/摘要质量/费用待验收。

新增memory_tool.py与test_memory_policy.py；修改engine/archive/model_protocol/settings、原生JS和受影响测试/功能清单。备份work/memory-policy-backup-20261114-200441（私有DB快照不打包）；已身份核对重启，日志client-20261114-201407.log，连接18081/诊断6。同步本次专题、CHANGELOG、副本docs并产新文档ZIP。非新安装器，无DLL/Android/基线改动，无新下载；语义去重、检索、摘要编辑等缺口仍保留。

'''
    h.write_text(s[:i]+block+s[i:],encoding='utf-8')
    p=ROOT/'CHANGELOG.md';s=p.read_text(encoding='utf-8-sig');i=s.index('\n## ')
    block='''

## 2026-11-14 — 按用户规则拆分LLM主动记忆/每日定时日记、默认LLM图片路由

- 记忆改为标准request_memory_summary工具触发，流式/非流式工具续答，成功本轮后排队，后台只写记忆/摘要；无普通正文触发，无任意工具/参数，后台不宣告工具。日记独立每日时间默认02:00 UTC+8处理前一天，持久进度/积压补做；不写记忆。旧按轮/空闲运行停用。
- 图片总许可保留，默认交当前聊天LLM；独立视觉地址/模型配齐后覆盖，不借用聊天密钥，部分配置明确校验；不自动开摄像头。
- 新memory_tool/test_memory_policy，改engine/archive/model_protocol/settings、原设置/功能清单及两条受影响旧断言。87项最终回归、JS语法、源/部署一致通过；全部生成验证虚构资料/本机假HTTP，无真实模型请求或Token消耗。真实提供方、思考工具兼容及内容质量仍待验收。
- 新MEMORY_DIARY_VISION_POLICY专题，同步HANDOFF、本记录及副本docs；新独立文档ZIP/验证元数据/SHA256在outputs/20261114/memory-policy。按身份部署重启、连接恢复，新开关保持关；备份memory-policy-backup-20261114-200441，含私有数据库快照不入交付。原安装器/解包/DLL/Android未动，无新下载。旧专题/旧ZIP保留为历史。

'''
    p.write_text(s[:i]+block+s[i:],encoding='utf-8')
    report=ROOT/TOPIC
    with report.open('a',encoding='utf-8') as f:f.write('\n最终验证：87项回归通过，JS语法及部署资源一致通过；重启后实际客户端连接恢复，新开关关闭。\n')
    out=ROOT/'outputs/20261114/memory-policy';out.mkdir(parents=True,exist_ok=True)
    stamp=datetime.now().strftime('%Y%m%d-%H%M%S')
    metadata={'date':'2026-11-14','tests':87,'result':'PASS','provider':'127.0.0.1 fixtures only','real_provider_calls_in_validation':0,
              'live_connected_clients':health['connected_clients'],
              'settings':{k:cfg[k] for k in ('llm_memory_enabled','diary_daily_enabled','diary_hour','diary_minute','vision_enabled')},
              'limits':'No real provider, thinking/tools compatibility or visual quality acceptance; full video not verified.'}
    evidence=out/('verification-'+stamp+'.json');evidence.write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')
    sources={f'docs/{name}':ROOT/name for name in ('AGENTS.md','HANDOFF.md','CHANGELOG.md',TOPIC,'reverse/00-report/MEMORY_PIPELINE_20261114.md','reverse/00-report/ORIGINAL_PROMPTS_FLOW_20261113.md')}
    sources['docs/verification.json']=evidence
    manifest={}
    for name,path in sources.items():
        dest=WORK/'mod_workspace'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest)
        manifest[name]=hashlib.sha256(path.read_bytes()).hexdigest()
    package=out/('Animates_memory_policy_docs_'+stamp+'.zip')
    with zipfile.ZipFile(package,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for name,path in sources.items():z.write(path,name)
        z.writestr('docs/MANIFEST.json',json.dumps({'excludes_self':True,'sha256':manifest},indent=2))
    with zipfile.ZipFile(package) as z:
        for name,path in sources.items():assert z.read(name)==path.read_bytes()
    digest=hashlib.sha256(package.read_bytes()).hexdigest();package.with_suffix('.zip.sha256').write_text(digest+'  '+package.name+'\n',encoding='utf-8')
    print(package);print(digest);print(json.dumps(metadata,ensure_ascii=False))


if __name__=='__main__':main()
