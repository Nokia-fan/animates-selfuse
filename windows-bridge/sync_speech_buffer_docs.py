"""Incremental handoff + timestamped docs-only delivery, never overwrite old ZIPs."""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT=Path(__file__).resolve().parent.parent
WORK=ROOT/'work'
OUT=ROOT/'outputs/20261113/character-recovery'
TOPIC='reverse/00-report/SPEECH_BUFFER_CONTEXT_20261113.md'
HEADER='## 当前：语音缓冲、WebSocket与输入预算（2026-11-13）'
BLOCK=HEADER+'''

当前依据：[语音缓冲、连接与成本复核](reverse/00-report/SPEECH_BUFFER_CONTEXT_20261113.md)，本段优先于旧阶段8字硬切/无输入预算的描述。新增自然句优先、停顿时逗号边界、默认450ms文字等待及450ms首段播放预缓冲；完整短回复合成完提前播放。修复断档后突发补发，原设置可调两项缓冲并查看发送侧断档、输入字节和历史裁剪。保持原窗口、字幕、角色语音/情绪顺序。重新打开原设置读取新资源；真人较长回复听感尚待确认。

74项回归、JS语法通过。340ms模拟模型停顿：无预缓冲断档154ms，有450ms预缓冲实际等待346ms，此次无断档；600ms停顿/100ms缓冲仍断档298ms。这是模拟PCM，不是线上或扬声器实测。另200ms模拟模型+真实本机TTS首音频339/226ms，两条短回复额外缓冲0ms。本轮无新增模型请求，不能将旧真实模型时延改写成新版结果。

原Unity WS新增30秒heartbeat，保留应用ping/pong；重启后连接正常，实际1个Ani连接两次3秒采样帧持续增加、无非法帧，独立探针传输/应用pong均通过。证据speech-transport-20261113-215006.json；不是长期稳定性或实际扬声器验收。

已确认当前没有语义摘要压缩，原日记/记忆整理与此不同。新增统一24000 UTF-8文本字节预算，先删最旧完整历史轮，保留系统提示和当前问题，必需内容超限在调用前报错；兼顾原6轮/输出256配置，不暗增摘要API调用，自动整理仍关闭。预算不等于精确计费Token，图片及协议开销另计。QQ/Telegram与桌面仍隔离。

SnowLuma2.4.2本机静态发送/签名及提取纯HMAC函数验证一致，现有OneBot localhost链通过；未读账号配置、未启动/登录QQ、未实际外发。原设置补充HTTP客户端accessToken→事件签名密钥、HTTP服务端Token→OneBot Access Token的映射；默认关闭。真实平台与群聊/多媒体未验收。

源码入口speech_buffer/context_budget/bridge_engine/http/settings、原生local-settings.js与client_features；备份work/speech-buffer-backup-20261113-190058。运行仍work/start_mod.ps1，18081/诊断6；新日志client-20261113-190700.log。副本docs与新时间戳文档ZIP同步，不是新安装器；视频/视觉、自然打断、搜索、电脑控制和跨机独立安装等既有缺口继续保留。

'''


def main():
    log=(WORK/'native_runtime/tests-speech-buffer-20261113.log').read_text(encoding='utf-8-sig')
    assert 'Ran 74 tests' in log and log.rstrip().endswith('OK')
    handoff=ROOT/'HANDOFF.md';text=handoff.read_text(encoding='utf-8-sig')
    assert HEADER not in text,'Already synchronized; create a deliberate follow-up instead of rewriting history.'
    text=text.replace('当前依据：[连接、角色、视图与本机识别复核](reverse/00-report/RECOVERY_REVIEW_20261113.md)',
                      '最新桌面依据：[语音缓冲与上下文预算](reverse/00-report/SPEECH_BUFFER_CONTEXT_20261113.md)；连接恢复基线：[连接、角色、视图与本机识别复核](reverse/00-report/RECOVERY_REVIEW_20261113.md)',1)
    position=text.index('\n## ')
    handoff.write_text(text[:position]+'\n\n'+BLOCK+text[position:],encoding='utf-8')
    changelog=ROOT/'CHANGELOG.md';text=changelog.read_text(encoding='utf-8-sig');position=text.index('\n## ')
    entry='''
## 2026-11-13 — 自然分句/语音预缓冲、WS心跳、文本输入预算及SnowLuma可行性

- 新speech_buffer保留待取模型流任务，不因等待超时取消上游；自然句/逗号优先，450ms可调文字等待与首段PCM预缓冲，完整短回复提前播放。修复断档后突发补发，增加缓冲/断档计时并对齐字幕情绪。原设置增加参数和诊断，保持原窗口；真人听感未验收。
- 原Unity WS增加30秒heartbeat和最近收帧时间，保留应用ping/pong。按身份重启后原Ani连接、3秒帧增量和独立探针传输/应用pong通过；不当作完整播放或长期监控。
- 更正成本结论：没有语义摘要压缩；原6轮和输出256并非输入上限。新context_budget在统一模型边界限制24000 UTF-8文本字节，删除最旧完整轮次，必需提示/当前输入超限前置报错，不新增摘要请求、不启用自动整理；不等于精确Token/价格或图像预算。
- 只读SnowLuma2.4.2源码，找到send_private_msg与X-Signature实现；提取纯HMAC函数固定虚构载荷测试一致。原设置注明客户端accessToken签名与服务端Token分别配置；未读账号配置/登录/实发，不复用其他项目密钥。
- 改bridge_engine/http/settings、原生JS和功能清单；新增speech_buffer、context_budget、test_speech_buffer及两项复核脚本。74项回归、JS语法通过；模拟340ms停顿断档154→0ms，付出约346ms预缓冲；长停顿仍断档。200ms模拟模型+真实本机TTS首音频339/226ms，短回复额外缓冲0。未新增真实网关测量。
- 同步AGENTS、HANDOFF、本记录、新SPEECH_BUFFER_CONTEXT专题及副本docs；新时间戳文档/元数据ZIP与SHA256在outputs/20261113/character-recovery，含验证范围/缺口，不含密钥/配置/数据库/真实用户日志。恢复speech-buffer-backup-20261113-190058，原基线/DLL/Android未动，无新下载。后续真人长回复调参和真实平台验收；高级既有缺口不标完成。

'''
    changelog.write_text(text[:position]+'\n'+entry+text[position:],encoding='utf-8')
    stamp=datetime.now().strftime('%Y%m%d-%H%M%S')
    summary={'build_date':'2026-11-13','type':'docs and non-sensitive verification metadata only; not installer',
             'tests':{'count':74,'result':'PASS','log':'work/native_runtime/tests-speech-buffer-20261113.log'},
             'js_syntax':'PASS','deployed_js_matches_source':True,
             'dependencies':'Existing G: Python bridge environment, Windows/System.Speech, existing Unity/WebView2; none downloaded.',
             'limitations':'No new real-provider test, native speaker/listening quality pending, no real QQ login/send; see report for all gaps.'}
    summary_path=OUT/('speech-buffer-summary-'+stamp+'.json');summary_path.write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    sources={f'docs/{name}':ROOT/name for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md',TOPIC,
        'reverse/00-report/CLIENT_FEATURES_CLOSURE_20261113.md','reverse/00-report/RUNTIME_DEPTH_LATENCY_20261113.md',
        'reverse/00-report/COMPLETENESS_REVIEW_20261112.md']}
    evidence=['speech-buffer-verification-20261113-190506.json','local-response-benchmark-20261113-190616.json','speech-transport-20261113-215006.json',summary_path.name]
    sources.update({f'docs/evidence/{name}':OUT/name for name in evidence})
    for archive,source in sources.items():
        target=WORK/'mod_workspace'/archive;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
    manifest={name:hashlib.sha256(path.read_bytes()).hexdigest() for name,path in sources.items()}
    package=OUT/('Animates_speech_buffer_docs_'+stamp+'.zip')
    with zipfile.ZipFile(package,'x',compression=zipfile.ZIP_DEFLATED) as archive:
        for name,source in sources.items():archive.write(source,name)
        archive.writestr('docs/MANIFEST.json',json.dumps({'excludes_self':True,'sha256':manifest},ensure_ascii=False,indent=2))
    with zipfile.ZipFile(package) as archive:
        for name,source in sources.items():assert archive.read(name)==source.read_bytes()
    digest=hashlib.sha256(package.read_bytes()).hexdigest()
    package.with_suffix('.zip.sha256').write_text(digest+'  '+package.name+'\n',encoding='utf-8')
    print(package);print(digest);print('Source/docs/ZIP comparison PASS; manifest excludes itself.')


if __name__=='__main__':main()
