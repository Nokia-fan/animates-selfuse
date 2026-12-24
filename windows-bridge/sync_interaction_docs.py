"""Incremental correction; preserve existing handoff and unrelated changelog work."""
from pathlib import Path
import shutil
root=Path(__file__).resolve().parent.parent
report=root/'reverse/00-report/INTERACTION_STATE_20261113.md'
report.write_text('''# 交互动作与语音识别复核（2026-11-13，第二轮修正）

## 当前结论

用户最新反馈：说话时有忙碌动作，但打字、发送后等待时没有明显动作。因此此前“能看到动作变化”仅证明部分语音动作，不能作为文字/等待动作验收通过。角色切换、文字回复、六选项卡、原四角缩放已获用户确认；实际五视图模式仍待逐项核对。

## 本轮修正

1. 旧后端把 typing.stop 翻译为 local.activity idle，可能覆盖等待状态。改为独立 local.typing active；原生 helper 分开记录打字与回复阶段，打字停止有1.5秒缓冲，不清除 thinking。
2. 原 AnimatorStatesController 的状态退出/自动复位可清除 bool 参数。helper 每250ms检查自己拥有的参数，只有原系统已清除时才补触发，避免每帧重置原请求计时。
3. 已登记参数不等于桌面动画能明显播放。监听/文字关注优先原 listening，其次 phone、typing；等待优先 thinking、listening、phone、typing。Ani 无专用 thinking/listening，改用用户已见到效果的 phone；不是新增思考片段，也不强制跳过原动画过渡。
4. 首段语音 speaking 或真实 isSpeaking 释放自有动作；完成/失败/断线清除回复阶段。保留原 SetUserTyping、PTT、ProcessJsonText、UpdateData 和角色数据，不另造动画系统。

## 语音识别

用户已看到“正在识别”但没有回复。此前现场诊断收到13,860ms音频，RMS24、峰值563（16位PCM），识别为空，因此未向模型提交文字。诊断不是“模型API已失败”的证据。Windows识别前现保留静音裁剪，并对低音量做最高24倍、受峰值约束的补偿；近静音不放大，不伪造识别文字。失败明确提示检查原生设置中的麦克风。

真实本机合成中文语音识别通过；同一音频降低20倍后，经新路径得到相同结果。这个测试不访问麦克风/网络，不代表真人语音通过。部署后的最新现场后台记录已显示：8470ms、RMS30、峰值445的录音recognized，随后一轮audio_sent，首音频10665ms；原生记录listening:phone→thinking:phone→speaking→idle。已观察到识别及音频推送链，识别内容是否正确、实际听感和文字动作仍待用户确认。脱敏证据见microphone-metadata.json，不含正文/录音。

仅本机 /api/local/speech 暂存识别文本与诊断，不写入health/交接包；原输入窗和设置识别诊断显示结果。识别文本正常提交自有LLM，TTS仍依赖在线服务。

## 验证与产物

- 33项Python回归通过，含模型等待中停止打字不得发送空闲、近静音/受限增益、原协议、媒体许可和本地数据隔离；LLM均为localhost mock，无新增付费模型测试。
- Windows PowerShell独立动作契约5项通过：打字选取参数、停止打字保留等待、原复位后恢复、语音释放动作、完成退出。测试链接隔离的AnimatorStates替身，不等同Unity视觉验收。
- 合成及20倍低音量STT实测通过；DLL编译、9项IL检查通过。改造客户端已重启，最新状态以本轮启动结果为准。
- 修改：LocalActivity.cs、bridge_http.py、bridge_engine.py、test_model_media.py、test_local_activity.ps1、test_windows_stt_smoke.py及文档/证据脚本。DLL原件保存在work/interaction-fix-backup-*，原安装器/解包基线不动。
- evidence：outputs/20261113/character-recovery下activity-contract.json、windows-stt-smoke.json、il-checks.json、tests.log（打包后）及verification.json。文档包有SHA256清单，无新完整安装器。

下一步只需现场核对文字输入、发送后等待动作，以及语音识别；如仍无正文，核对原输入设备与电平，不将合成测试当真人通过。完整视频、QQ/Telegram、搜索、电脑控制、自动日记/记忆仍未实现。
''',encoding='utf-8')
p=root/'HANDOFF.md';text=p.read_text(encoding='utf-8')
text=text.replace('31 项','33 项').replace('31项','33项')
text=text.replace('本轮以 sync_recovery_docs.py 为源','交互修正以 sync_interaction_docs.py 增量同步；旧 sync_recovery_docs.py 会覆盖较新结论，不再运行')
heading='## 2026-11-13 交互动作第二轮更正'
note='''## 2026-11-13 交互动作第二轮更正

最新现场反馈只确认说话时有动作，打字及发送后等待动作未通过；不能将此前笼统反馈视为全部动作验收。已分离local.typing与local.activity，避免typing.stop覆盖等待，检查并补回原动画自动复位的参数，Ani优先使用已有phone动作。33项桥接回归、5项隔离动作契约、9项IL检查通过；最新真实视觉表现待确认。

旧真人反馈为有提示无正文、RMS24/峰值563。受限音量补偿后，最新现场8470ms/RMS30/峰值445录音已recognized，随后audio_sent（首音频10665ms）；原生监听→等待→发声→空闲有记录。后台识别/推送链已有一次实际证据，识别准确性、实际听感及打字动作仍待用户确认。合成和降低20倍音量测试也通过。详见[交互专题](reverse/00-report/INTERACTION_STATE_20261113.md)及microphone-metadata.json，本段优先于下面旧阶段“尚未通过”的历史描述。

'''
if heading not in text:text=text.replace('## 已确认',note+'## 已确认',1)
else:
    i=text.index(heading);j=text.index('\n## ',i+len(heading));text=text[:i]+note+text[j+1:]
p.write_text(text,encoding='utf-8')
p=root/'CHANGELOG.md';text=p.read_text(encoding='utf-8')
heading='## 2026-11-13 — 分离打字与等待动作，补偿低音量识别'
record=heading+'''

- 按最新用户反馈更正：仅说话有动作，文字输入及发送后等待尚未通过。typing.stop改发独立local.typing，不再覆盖local.activity；原生检查自有参数被自动复位后补触发，优先已有listening/phone，保留原动画控制器和语音接管。
- Windows STT加入最高24倍受限音量补偿，近静音不放大；正常合成和降低20倍音量均实测得到相同中文识别。部署后一次现场录音recognized，后续audio_sent，原生动作状态链完整；内容准确性及实际听感待用户确认。不伪造正文、不额外自动付费调用模型。
- 修改LocalActivity.cs、bridge_http.py、bridge_engine.py及回归/合成/契约测试，更新证据打包脚本。保留interaction-fix-backup-*二进制；仅重启核对身份的改造客户端及桥接。
- 33项Python回归、5项隔离动作状态检查、9项IL检查通过。隔离契约不代表Unity视觉验收；真人语音、文字等待动作和各视图仍待现场核对。
- 同步HANDOFF、CHANGELOG、INTERACTION_STATE专题与副本docs，发布outputs/20261113/character-recovery内带哈希文档证据ZIP；没有完整新安装器。下一步核对实际文字动作及原麦克风输入。

'''
if heading not in text:
    i=text.index('## ');text=text[:i]+record+text[i:]
else:
    i=text.index(heading);j=text.find('\n## ',i+len(heading))
    text=text[:i]+record+(text[j+1:] if j>=0 else '')
p.write_text(text,encoding='utf-8')
docs=root/'work/mod_workspace/docs';docs.mkdir(exist_ok=True)
for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:shutil.copy2(root/name,docs/name)
dest=docs/'reverse/00-report';dest.mkdir(parents=True,exist_ok=True)
for name in ['INTERACTION_STATE_20261113.md','RECOVERY_REVIEW_20261113.md','NATIVE_REBUILD_20261113.md','COMPLETENESS_REVIEW_20261112.md']:shutil.copy2(root/'reverse/00-report'/name,dest/name)
print('Interaction correction and app docs synchronized.')
