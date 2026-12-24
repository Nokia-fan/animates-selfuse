from pathlib import Path
import json,hashlib,shutil,datetime,zipfile,urllib.request
root=Path.cwd();report='SPEECH_LATENCY_FEATURES_20261113.md';docs=root/'work/mod_workspace/docs'
h=root/'HANDOFF.md';s=h.read_text(encoding='utf-8-sig')
heading='## 当前：语音识别、首响、口语与功能清单（2026-11-13）'
section='''## 当前：语音识别、首响、口语与功能清单（2026-11-13）

当前依据：[语音/耗时/动作/功能清单](reverse/00-report/SPEECH_LATENCY_FEATURES_20261113.md)。用户接受原提示词缺失不强求、记忆机制先不苛求；本轮重点为识别、速度和动作对应。云端优先，用户晚些在应用内填写密钥；新增 SenseVoice 免费云端预填和 Azure 短音频适配，尚未真正启用/验收云端，当前仍 Windows zh-CN。云端最终结果不再被本机临时字幕覆盖，临时字幕可关闭以节省本机计算。云端目前非真正流式，只能用可选本机预览+云端最终结果。

此前三次成功现场对话：模型首字约4.2–4.9秒，首音频发出约8.1–11.3秒；全部音频发送含朗读时长。已发现并移除文本队列被播放反压造成的模型读取计时混入，补首句/TTS/模型完成/音频长度独立指标。首段14→8字，保留模型/音色/思考档案；全局提示词保留原内容追加简短口语约束；清理native字幕/TTS的Markdown、链接、emoji与可识别动作旁白。53项本地回归通过、JS语法通过，已核对身份重启并重新连接；真人提速幅度未验收。独立Edge测试两次连接失败，不伪称TTS基准成功。

原说话音频仍走原脸部/身体推理；打字/等待是状态动作。LLM语义情绪、气泡、粒子及时间轴未接完整，不用随机表情冒充。专题列18个复核项：8项基本路径现场确认、6项部分保留/替代/待验收、4项关键链未完成；不是源码覆盖率，不能称所有客户端功能复现。QQ/搜索/电脑控制等扩展仍未实现。

全部新环境/模型下载目标在G盘。pip默认C盘缓存问题已处理：本轮确认的21594137字节缓存及6个临时目录移到G盘；后续PIP_CACHE_DIR/TEMP/TMP在work/download_cache、download_tmp，写入AGENTS。独立基准已装sherpa-onnx/core2.0.1和psutil7.2.2；模型/其他依赖下载不完整且已停止，没有本机推理速度/CPU/内存测量，不保证或否定实时能力。不要加载.part文件。下一步用户填云端密钥后现场比较识别与新分段耗时，另验收语义情绪和高级功能。代码/资源恢复在work/speech-speed-backup-*；本轮文档与证据为独立ZIP，不含密钥/数据库/模型、不产出新完整安装器。

'''
if heading not in s:
 pos=s.index('## 当前：');s=s[:pos]+section+s[pos:]
h.write_text(s,encoding='utf-8')
c=root/'CHANGELOG.md';s=c.read_text(encoding='utf-8-sig')
entry='''## 2026-11-13 — 云端识别准备、分段耗时、口语过滤及18项功能核对

- 用户云端优先，密钥晚些自行填写。核对官方SenseVoiceSmall免费价格及转录协议，在原设置新增一键预填；准备Azure短音频REST/16kHz单声道/错误处理。当前配置仍Windows，不复用聊天密钥或擅自付费。可选本机临时字幕+云端最终识别，修复临时结果跳过云端的问题。
- 现场既有三次成功对话首字4.2–4.9s、首音频8.1–11.3s；发现播放反压混入模型完成计时并修复。新增首句、TTS请求自身、合成总耗时、音频时长及松开后识别计时，原设置可查看；首段14→8字。两次独立Edge测试连接失败，未完成提速真人验收。
- 全局提示词保留原文追加口语约束；新增conversation_text清理字幕/TTS的Markdown标记、链接URL、emoji及可识别动作旁白，保护跨分段标记，保留普通括号事实。不是完整Markdown渲染器。原音频动画推理保留；语义情绪/气泡对应未验证，不伪称已接完整。
- 原菜单/设置/协议与现场反馈分层核对18项：8项基本路径已确认、6项部分/待验收、4项关键链未完成；不是原版等价覆盖率。Windows透明窗口未被UI工具列出，没有假称已点遍界面。细项见SPEECH_LATENCY_FEATURES_20261113。
- 本地基准环境在G盘，sherpa-onnx/core2.0.1、psutil7.2.2已装；下载与其他依赖不完整，已停止，不作RTF/CPU/精度结论。发现pip默认C盘缓存后，确认归属的18文件共21594137字节及6个临时目录已迁移G盘；安装脚本固定PIP_CACHE_DIR/TEMP/TMP到G盘，AGENTS和gitignore同步。
- 修改bridge_engine/http/settings、native JS、实际本地配置（不打包），新增conversation_text、test_speech_quality、隔离安装/文档脚本。源码及部署资源有speech-speed-backup-*，未动DLL和基线。53项mock回归与node语法通过，客户端/桥接核对身份重启并重新连接；云端密钥/准确率、新版首响、语义情绪和高级功能未验收。
- 同步AGENTS/HANDOFF/CHANGELOG、专题与副本docs；独立文档/证据ZIP及SHA256在outputs/20261113/character-recovery，不覆盖历史包。下一步用户填云端密钥，按新计时现场比较，再处理高级链缺口。

'''
if entry.splitlines()[0] not in s:
 pos=s.index('## ');s=s[:pos]+entry+s[pos:]
c.write_text(s,encoding='utf-8')
for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:
 shutil.copy2(root/name,docs/name)
target=docs/'reverse/00-report'/report;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/'reverse/00-report'/report,target)
out=root/'outputs/20261113/character-recovery';entries={'docs/'+n:root/n for n in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']};entries['docs/reverse/00-report/'+report]=root/'reverse/00-report'/report
for n in ['latency-before.json','tts-network-benchmark.json']:entries['evidence/'+n]=out/n
entries['evidence/tests-speech-quality.log']=root/'work/native_runtime/tests-speech-quality-20261113.log'
test=entries['evidence/tests-speech-quality.log'].read_text(encoding='utf-8',errors='replace');assert 'Ran 53 tests' in test and test.rstrip().endswith('OK')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
files=['bridge_engine.py','bridge_http.py','bridge_settings.py','conversation_text.py','native-settings/local-settings.js','test_speech_quality.py','install_asr_benchmark.ps1']
health=json.load(urllib.request.urlopen('http://127.0.0.1:18081/health',timeout=5))
assert health['connected_clients']>=1 and health['supports']['latency_breakdown']
verify={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'tests':53,'connected_clients':health['connected_clients'],'mock_cloud_only':True,'live_cloud_verified':False,'local_asr_benchmark_complete':False,'native_js_equal':(root/'work/native-settings/local-settings.js').read_bytes()==(root/'work/mod_workspace/WebUI/local-settings/local-settings.js').read_bytes(),'files':[{'path':'work/'+n,'sha256':sha(root/'work'/n)} for n in files]}
p=out/'speech-quality-verification.json';p.write_text(json.dumps(verify,indent=2),encoding='utf-8');entries['evidence/speech-quality-verification.json']=p
for name,path in entries.items():
 if name.startswith('docs/'):assert path.read_bytes()==(docs/Path(name).relative_to('docs')).read_bytes()
stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S');package=out/('Animates_speech_quality_docs_'+stamp+'.zip')
with zipfile.ZipFile(package,'x',compression=zipfile.ZIP_DEFLATED) as z:
 for name,path in entries.items():z.write(path,name)
 z.writestr('SHA256SUMS.txt',''.join(sha(p)+'  '+n+'\n' for n,p in sorted(entries.items())))
keys=[v.encode() for k,v in json.loads((root/'work/bridge_config.json').read_text(encoding='utf-8-sig')).items() if k.endswith('_api_key') and isinstance(v,str) and v]
with zipfile.ZipFile(package) as z:
 for name in z.namelist():
  b=z.read(name);assert not any(k in b for k in keys)
  if name in entries:assert b==entries[name].read_bytes()
package.with_suffix('.sha256.txt').write_text(sha(package)+'  '+package.name+'\n',encoding='utf-8')
print(json.dumps({'package':str(package),'sha256':sha(package),'tests':53,'connected_clients':health['connected_clients']},ensure_ascii=True))
