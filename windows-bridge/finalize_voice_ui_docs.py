"""Synchronize this scoped Windows update without replacing concurrent history."""
from pathlib import Path
import json

root=Path(__file__).resolve().parent.parent
entry='''## 当前Windows：语音小图标与日记窗口已更新；聊天网关仍失败（2026-11-16）

当前依据：[实时语音动作与窗口报告](reverse/00-report/CONTINUOUS_VOICE_UI_20261116.md)。连续语音禁用phone/typing兜底，有原倾听状态则复用，否则自然待机加一次短暂原疑问粒子提示。按用户新反馈，“正在听/听到”彻底折叠成可展开的麦克风图标，草稿保留；模型错误优先显示。名字入口原日记支持收起后恢复、最大化/还原，收起是隐藏原窗口。

PS5编译、15项动作契约、3项取消契约、12项新DOM及6项既有DOM通过；9项真实原生窗口/合成活动探针通过，Ani未启手机，图标96×96/展开720×144物理像素，6次切换横向偏差0，日记最大化/还原和隐藏重开通过。不是真人连续对话或全部角色视觉验收；用户确认不再拿手机，最终图标/日记人工效果仍待确认。

无回复尚未恢复：最终识别观察到331ms成功，但原DeepSeek实际原生短测试5157ms连接失败；独立POST5219ms连接重置。模型目录曾200不能证明推理恢复。用户明确选择保持DeepSeek等待网关恢复，聊天地址/模型/Key和语音配置未改；未切百炼或改系统网络。当前功能清单已更正旧“聊天通过”结论。下一步网关恢复后复核正文→TTS→原客户端；不以目录200或UI通过代替。

入口work/native-settings的LocalActivity/LocalRuntime/LocalWindowActions、local-input/local-diary及原页面引用；备份work/voice-ui-backup-20261116-130304。辅助DLL20e5b57c…，Assembly-CSharp仍18bb1e2b…；启动work/start_mod.ps1，原日志client-20261116-134238.log。无新依赖/资源/Android修改。专题列完整哈希、失败证据、构建/恢复和验证边界；outputs/20261116/voice-ui下为带一致文档/校验的增量包，不是完整安装器，不含配置/Key/DB/原始对话。

'''
for name in ('HANDOFF.md','CHANGELOG.md'):
    path=root/name
    content=path.read_text(encoding='utf-8-sig')
    heading,rest=content.split('\n',1)
    path.write_text(heading+'\n\n'+entry+rest.lstrip('\r\n'),encoding='utf-8')
path=root/'AGENTS.md'
content=path.read_text(encoding='utf-8-sig')
marker='## 目标与现状\n'
note='\n- Windows实时语音/窗口当前以 CONTINUOUS_VOICE_UI_20261116.md 为准：连续模式不走手机兜底，识别文字默认完全折成麦克风图标；原日记隐藏/最大化/还原及9项原生检查通过，不当真人对话验收。最终识别成功但原DeepSeek推理POST仍连接失败；用户明确保持DeepSeek等待恢复，不切聊天模型。目录GET200不等于推理恢复，后续须验正文/TTS/原客户端完整链。辅助DLL当前20e5b57c…，旧a94校验仅属历史。\n'
assert marker in content
path.write_text(content.replace(marker,marker+note,1),encoding='utf-8')
path=root/'work/client_features.json'
cfg=json.loads(path.read_text(encoding='utf-8-sig'));cfg['version']='2026-11-16-voice-ui'
for f in cfg['features']:
    if f['title']=='文字聊天、上下文、字幕':
        f['status']='当前网关连接失败；保留历史通过记录'
        f['detail']='11-16实际原生短测试5157ms连接失败，独立POST5219ms连接重置；模型目录曾200但推理未恢复。用户选择保持DeepSeek等待恢复，未换模型。早前正文/音频链通过不代表当前可用。原UTF-8字节预算与上下文保护保留。'
    elif f['title']=='按住说话、连续麦克风':
        f['status']='识别有实际结果；当前回复受聊天网关阻塞'
        f['detail']+=' 11-16实际连续输入最终识别成功（观察释放后331ms），随后原LLM连接失败。正在听/听到默认折叠成可展开的麦克风图标，原DOM/草稿保留；真人最终图标效果待确认。'
    elif f['title']=='监听、打字、等待动作':
        f['status']='连续语音已取消手机兜底；原生Ani探针通过'
        f['detail']='文字输入策略保留。连续模式复用原listening/thinking，否则自然idle加一次短暂原疑问粒子提示；不是原厂思考动画。8角色资源静态核对、15契约和Ani原生合成状态通过，用户确认不再拿手机；全部角色可视效果未验。'
    elif f['title']=='缩放、四角拖动、设置最大化':
        f['detail']+=' 11-16名字入口原日记支持收起（隐藏原窗口）、再次点名字恢复和最大化/还原；原生几何/可见性检查通过，人工视觉待确认。'
    elif f['title']=='连接恢复与诊断':
        f['detail']+=' 11-16本机WebSocket仍连接但上游推理失败，不能把本机恢复当网关恢复；展开麦克风小图标可看模型错误，旧recognized状态不再遮住失败。'
path.write_text(json.dumps(cfg,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
path=root/'work/native_runtime/voice-ui-deployment-20261116.json'
data=json.loads(path.read_text(encoding='utf-8-sig'))
data.update(chat_reply_restored=False,chat_model_choice='Keep configured DeepSeek; wait for gateway recovery',last_observed_bridge_pid=37108)
path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
