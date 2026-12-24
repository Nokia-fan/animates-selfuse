"""Synchronize current continuous voice/memorizer-equivalent findings incrementally."""
from pathlib import Path
import shutil
root=Path(__file__).resolve().parent.parent
p=root/'HANDOFF.md';text=p.read_text(encoding='utf-8')
heading='## 当前：连续语音、日记与模型来源（2026-11-13）'
note=heading+'''

用户确认PTT临时字幕已出现但不够准确；打字/等待动作已通过。原底部连续语音此前只上传PCM而桥接丢弃，本轮已用原开关/静音/重连信号接入本地VAD→Windows实时识别→停顿自动提交→回复，原连续字幕窗保留；角色发声期间暂停识别，尚未完成双向同时讲话/自然打断。VAD参数在原API/语音设置；绿色麦克风真人效果待用户确认。

原日记客户端注释明确生成来自云端memorizer，不是已找到完整本机总结算法。现复用原日记窗口和relay列表/summary/read，接本地已读、当前想法与日期统计；配图仍无。新增自有等价整理：设置日记/记忆页手动整理，或用户开启默认关闭的自动整理（6轮）。额外调用自有模型，只分析本角色最近最多6轮已完成会话，不读取既有私有记录；新记录固定仅本机，后续发送仍须总开关+单条许可。提示词页可编辑实际日记/记忆任务模板，不混入聊天。生成内容是可编辑候选，未验收准确率/成熟长期记忆。

原聊天、STT、TTS、视觉型号在现有Windows证据中未确证；Whisper是订阅档位，不能当识别器。相机/屏幕是图片帧上行，具体服务端视觉/视频模型未知。当前依据[模型与记忆复核](reverse/00-report/MODEL_MEMORY_AUDIT_20261113.md)，优先于下方旧阶段描述。当前文档脚本work/sync_continuous_memory_docs.py；旧sync_*会覆盖新结论，不再运行。

48项回归、10项隔离原生契约、11项IL及全方法栈检查通过。continuous-smoke.json是原二进制PCM→VAD→真实微软识别→一次mock回复的合成整链；不是真人验收。未额外自动调用付费LLM；实际UI/连续语音和整理质量待核对。程序已按身份重启，证据/文档ZIP在outputs/20261113/character-recovery；不是新安装器。

'''
if heading not in text:
    i=text.index('## ');text=text[:i]+note+text[i:]
text=text.replace('- 33 项本地回归通过','- 48 项本地回归通过')
text=text.replace('按住说话后松开识别，连续 VAD 未实现。','PTT有流式临时字幕；原连续开关已接本地VAD，真人效果待验收。')
text=text.replace('自动日记/记忆提取、QQ/Telegram','日记/记忆整理已实现但质量待验收；QQ/Telegram')
p.write_text(text,encoding='utf-8')
p=root/'CHANGELOG.md';text=p.read_text(encoding='utf-8')
heading='## 2026-11-13 — 接原连续语音开关，复用日记并补自有记忆整理'
record=heading+'''

- 用户确认PTT临时字幕可见但准确率不足；原绿色连续麦克风无识别。查明原持续PCM被PTT桥接忽略。原helper同步开关/静音/重连，补本地20ms能量分句、预录/停顿、实时识别、原speaking事件及字幕窗保留；角色发声期间暂停识别，半双工/真人未验收。API页可调VAD参数。
- 真实合成整链发现静音覆盖RMS导致有临时字仍被拒绝，改用本段音量快照。原二进制PCM→VAD→实际Windows STT→一次mock回复通过；没有真人音频/网络模型调用。
- 找到原WebUI diary.ts关于服务端memorizer/relay.ts注释，纠正“总结完整在客户端”假设；原云端LLM/STT/TTS/视觉型号未确证，Whisper订阅词不作识别器证据。MODEL_MEMORY_AUDIT记录来源/缺口。
- 接本地原日记read/summary、已读/想法/日期统计；新增local_reflection自有整理，当前会话手动或默认关闭的自动生成（6轮），默认仅存本机、角色隔离/去重/JSON验证原子保存。日记/记忆模板开放编辑；不读取既有记录发模型，仍保留双发送许可。不是恢复原厂memorizer，也不是完整长期记忆/配图。
- 修改continuous_voice.py、local_reflection.py、local_store.py、bridge_engine/http/settings.py、native helper/页面、patch/verify与测试。DLL/WebUI和SQLite有本机恢复快照，未改出厂基线。修正补丁只匹配call而非分支目标，新增全方法IL栈检查，未跳过校验。
- 48项本地回归、10项隔离原生契约、11项IL检查通过。连续整链合成通过；用户现场连续语音、整理入口/质量待反馈。无额外自动付费请求。同步HANDOFF、CHANGELOG、专题、副本docs与新文档ZIP/哈希；没有新完整安装器。

'''
if heading not in text:
    i=text.index('## ');text=text[:i]+record+text[i:]
p.write_text(text,encoding='utf-8')
docs=root/'work/mod_workspace/docs'
for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:shutil.copy2(root/name,docs/name)
dest=docs/'reverse/00-report';dest.mkdir(parents=True,exist_ok=True)
for name in ['MODEL_MEMORY_AUDIT_20261113.md','VOICE_FEEDBACK_20261113.md','INTERACTION_STATE_20261113.md','RECOVERY_REVIEW_20261113.md','NATIVE_REBUILD_20261113.md','COMPLETENESS_REVIEW_20261112.md']:shutil.copy2(root/'reverse/00-report'/name,dest/name)
print('Continuous voice and memory docs synchronized.')
