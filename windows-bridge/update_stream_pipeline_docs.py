import json,shutil
from pathlib import Path
R=Path(__file__).resolve().parent.parent;W=R/'work'
REPORT='reverse/00-report/STREAM_PIPELINE_LATENCY_20261119.md'
section='''## 当前Windows：解除整句TTS等待，接入实时云端识别（2026-11-19 20:55）

当前依据：[流式音频与识别延迟](reverse/00-report/STREAM_PIPELINE_LATENCY_20261119.md)。用户确认上一轮更流畅；本轮查明模型已SSE流式、原本地WS已连，主要代码阻塞在整句TTS/结束事件收齐才发送，以及ASR说完才整段上传。原会话正文约3.7秒完成、首PCM6.6–7.9秒到，但旧桥接首音14.3–17.9秒发出，不能归为文本一直未生成。

本机已重启部署：新增speech_stream.py，百炼PCM增量保持顺序直送原客户端，末400ms保留尾音保护，原1200/900缓冲仍在；LLM期间提前准备首句TTS WS。新增bailian_live_stt.py边录边上传实时ASR，text+stash预览、completed最终只提交一次；失败回原整段识别。连续模式开且未静音才一次性预备ASR连接，最多20秒，静音/停止回收，无后台录音/循环续租。默认tts_stream_audio=true、tts_first_audio_timeout=12、stt_realtime=true、stt_realtime_model=qwen3-asr-flash-realtime；原API/语音页可关闭/编辑。部分音频已发后失败不从头切微软重复朗读，未发音频前仍按既有配置回退。DeepSeek主模型及私有配置保持。

最终47项本地/协议检查、JS语法通过。当前原客户端固定测试实际百炼：正文4480ms完成、首PCM7364ms、首音8306ms、供应商整句15544ms结束，证实首音不再等整句；仍有5048ms发送断档，真人新版本听感未验。隔离提前建连试验首音7819ms；不能与旧13839ms当受控提速比。识别冷连接仍波动，一次connected5514ms/ready7296ms，结束后最终文本7570ms；预备仅在有效窗口内能隐藏握手。最终原WS连续固定音频8项通过、ASR实时=true，但该轮TTS前置连接失败转微软，不能当全部云端通过。网络/供应商分块间等待仍未解决，不能称低延迟/无断档/全双工完成。

入口：bridge_engine/bailian_speech/bridge_settings/continuous_voice.py、源及部署local-settings.js/settings/index.html；新增speech_stream/bailian_live_stt及test_stream_pipeline/run_stream_pipeline_units/verify_stream_latency/verify_stream_native/verify_stream_wire。原verify_continuous_wire的mock关闭实时云ASR，避免误调用真供应商。无DLL/依赖/下载/Android修改，原DLL对仍c3a1ed6c…/3f3b60aa…。备份work/stream-pipeline-backup-20261119-203941，当前启动client-20261119-205240.log，连续静音状态保持。运行仍stop_mod/start_mod；原设置关闭两个流式开关可回整句，完整回滚见专题。

根AGENTS/HANDOFF/CHANGELOG、专题、功能清单与副本docs同步。work/package_stream_pipeline.py产出outputs/20261119/stream-pipeline/时间戳allowlist增量与校验；依赖现有匹配Windows/Python/WebView2，非独立安装器。保留真实成功与失败、排除私有配置/DB/原始日志/用户录音。下一步按供应商分块到达和真实网络采样改善长断档，不盲目加长统一延迟；真人识别率/新听感、长时/长句仍未验。

'''
def main():
    for rel in ('HANDOFF.md','CHANGELOG.md'):
        p=R/rel;s=p.read_text(encoding='utf-8-sig');first,rest=s.split('\n',1)
        if section.splitlines()[0] not in s:p.write_text(first+'\n\n'+section+rest.lstrip('\n'),encoding='utf-8')
    p=R/'AGENTS.md';s=p.read_text(encoding='utf-8-sig')
    bullet='- Windows语音当前以 STREAM_PIPELINE_LATENCY_20261119.md 为准：PCM增量直送/模型期间预建TTS、百炼实时ASR边录边传及连续模式20秒一次性预备已部署；原设置可关闭回退。47项本地检查通过；原客户端首音8.306秒、整句15.544秒才结束，仍有5.048秒断档。真实WS连续链ASR通过但该轮TTS转微软，不能称全云端稳定。DeepSeek保持，真人新听感/识别率未验。旧VOICE_DOCK报告语音整句限制已由本轮修正，其窗口/按钮结论保留；DLL未改，Android不适用。\n\n'
    if bullet not in s:p.write_text(s.replace('## 目标与现状\n\n','## 目标与现状\n\n'+bullet,1),encoding='utf-8')
    p=W/'client_features.json';data=json.loads(p.read_text(encoding='utf-8-sig'));data['version']='2026-11-19-stream-pipeline'
    changes={
      4:('DeepSeek正文流已验证；首次回复仍有服务等待','11-19当前原客户端正文4480ms完成，首音8306ms，不再等整句15544ms。LLM仍HTTP SSE，原客户端WS持续；不同请求首字约3.5–7.3秒，不能承诺固定速度。'),
      5:('连续实时ASR/自动回复链通过；真人待验','原脚边字幕按钮/动态定位保留；实时百炼边录边传，最终只提交一次。连续明确开且未静音才预备ASR，20秒过期/静音/停止回收，不循环录音。固定音频原WS8项通过，ASR实时=true，该轮TTS回退微软。半双工、真人准确率/长时待验。'),
      6:('百炼实时ASR已接，冷连接仍慢','独立qwen3-asr-flash-realtime复用本机STT Key/地址，原整段模型保留回退；云端text+stash仅预览，completed提交。冷连接一次5.5秒，结束后转录4.3–7.6秒波动；有效预备连接可隐藏握手，真人效果未验。原设置可关闭。'),
      7:('百炼PCM已流式直送；分块长断档未解决','不再等整句或session.finished。LLM期间提前建TTS WS，保留两段预备/400ms尾部/既有1200ms储备与900ms上限。原客户端首PCM7364ms、首音8306ms、供应商整句15544ms结束；仍有5048ms断档。部分输出失败不重读，首块前失败按原许可微软回退。47项本地通过，真人听感待验。'),
      24:('新增流式与连接阶段计时；上游波动保留','原设置可看实时ASR/回退/阶段计时、TTS首PCM/整句完成/实际增量。模型SSE和原WS实际接通；成功与超时/回退证据保留。连接就绪和首音通过不能等于上游长期稳定。')}
    for i,(status,detail) in changes.items():data['features'][i].update(status=status,detail=detail)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for rel in ('AGENTS.md','HANDOFF.md','CHANGELOG.md',REPORT):
        target=W/'mod_workspace/docs'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(R/rel,target)
    print('Synchronized stream pipeline docs and feature inventory.')
if __name__=='__main__':main()
