"""Synchronize this Windows change without rewriting Android history."""
import json
import shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
W=ROOT/'work'
REPORT='reverse/00-report/VOICE_DOCK_FLOW_INPUT_20261119.md'

def main():
    backup=ROOT/(W/'native_runtime/voice-dock-backup-path.txt').read_text(encoding='utf-8-sig').strip()
    for rel in ('AGENTS.md','HANDOFF.md','CHANGELOG.md','work/client_features.json'):
        dst=backup/rel;dst.parent.mkdir(parents=True,exist_ok=True)
        if not dst.exists():shutil.copy2(ROOT/rel,dst)
    summary='''## 当前Windows：原麦克风旁字幕开关、动态定位与语音续接（2026-11-19）

当前依据：[语音停顿、原麦克风及游戏输入修正](reverse/00-report/VOICE_DOCK_FLOW_INPUT_20261119.md)。本机已部署并重启。字幕开关直接挂原MicModeCanvas，距原麦克风44逻辑像素；收起只隐藏原输入窗，不停止实时语音。展开/收起3轮、角色移动后输入窗跟随、原右键第一层四项（收起至托盘、缩小、放大、游戏输入保护）等17项原进程检查通过。位置使用原角色/输入窗矩形、优先下方、空间不足转上方并限制在屏幕工作区，手动拖动暂停本次跟随；不再使用旧脱离角色的固定麦克风窗。用户已确认收起效果好，其余真人点击、跨DPI和实体手柄仍待验。

游戏输入保护默认开：外部程序前台时，原全局快捷键回调和每帧PTT/区域轮询不再唤起桌宠；已按下的录音仍能释放。原系统钩子继续CallNextHookEx，不吞键/模拟设备；被动窗口不激活、全屏让位及Unity导航关闭保留。关闭保护可恢复旧后台快捷键。不能以15项托管契约代替真实游戏/手柄验收。

连续模式修正等待回复时环境声误触发取消、静音误取消已采集识别，以及临时微软预览清理阻塞云端最终结果；停止模式仍会取消。真实固定合成录音经原WS处理器→百炼ASR→DeepSeek→百炼TTS的8项检查通过，模式保持开启、不需关麦才回复。它仍是半双工，云端最终识别在停顿后完成，不保证真人识别率。

语音默认两段TTS有界并行预备、80ms同语气短文本合并（最多32字）、最多120ms稳定有声尾音WSOLA延展；原hybrid/6字符预读及1200ms储备/900ms上限保留。尾音仅在未完句且后续音频未就绪时尝试，拒绝静音/不稳定波形，不补字、不改变整句语速；最多200ms，可在原API/语音页设0关闭。36项单元/进程内协议检查通过。严格真实百炼固定节奏试验串行发送断档5153ms、两段预备未测到断档，但首音9549→12408ms变慢；不是受控速度优越性证明，最终80ms/32字默认另经回归。真人听感未验。

延迟当前仍有阻塞：最终原客户端固定测试DeepSeek首字3015ms，百炼TTS约30秒超时后按既有配置回退微软，TTS阶段31083ms、首音发送34160ms。该测试云端provider断言失败，证据保留；此前/独立真实百炼成功不能覆盖此失败。保留DeepSeek及全部私有配置，未改聊天模型。当前仍逐句收完整PCM再发，未实现供应商首PCM直通；网络/供应商合成与会话关闭耗时均可能影响首音，不能全归模型计算或预缓冲。

修改入口：work/native-settings六个C#、local-input/context/settings.js、compile_runtime_depth.ps1、patch_voice_dock.ps1；桥接continuous_voice/bridge_engine/bridge_settings/bailian_speech与新增speech_prefetch/speech_tail.py。两DLL须配套：Assembly-CSharp c3a1ed6c…，Animates.LocalWindows 3f3b60aa…。与本轮前5473方法体比较只变3处输入保护（此前4处桌面补丁保留）。备份work/voice-dock-backup-20261119-192746，阶段二work/voice-flow-backup-20261119-200219。停止/启动仍work/stop_mod.ps1、work/start_mod.ps1；构建用PS5 compile_runtime_depth再patch_voice_dock，依赖现有dnlib。无新下载/依赖，缓存/临时目录均G盘；Android、原解包基线、角色资源、私有Key和记忆/日记许可不改。

根三文档、功能清单与副本docs同步；新增allowlist打包脚本work/package_voice_dock.py，输出outputs/20261119/voice-dock/时间戳目录，附一致文档、校验和安全验证摘要；这是依赖现有Windows副本/资源/Python/WebView2的增量包，不是完整安装器。下一步优先跟踪百炼超时并单独评估首PCM播放；再按真人反馈验收字幕点击/识别率/听感与手柄，不将探针通过当全部正常。下方11-16和本日早期窗口记录为历史，以本节和新专题为当前依据。

'''
    for rel in ('HANDOFF.md','CHANGELOG.md'):
        p=ROOT/rel;content=p.read_text(encoding='utf-8-sig');head,rest=content.split('\n',1)
        if summary.splitlines()[0] not in content:p.write_text(head+'\n\n'+summary+rest.lstrip('\n'),encoding='utf-8')
    p=ROOT/'AGENTS.md';content=p.read_text(encoding='utf-8-sig')
    bullet='- Windows当前以 VOICE_DOCK_FLOW_INPUT_20261119.md 为准：原麦克风旁原生字幕按钮/动态定位/右键第一层收起缩放保护17项通过；后台快捷键与轮询受默认游戏保护约束，真人设备未验。语音两段预备/80ms短句合并/最多120ms稳定尾音延展，36项本地回归通过；云端固定音频全链8项通过但最终原客户端百炼超时转微软（首音34.16s），不能称全部正常。DeepSeek保持，ASR准确率/听感未验。DLL当前c3a1ed6c…与3f3b60aa…配套，旧Windows章节/哈希均按历史理解；私有配置/Android不改。\n\n'
    if bullet not in content:p.write_text(content.replace('## 目标与现状\n\n','## 目标与现状\n\n'+bullet,1),encoding='utf-8')
    p=W/'client_features.json';data=json.loads(p.read_text(encoding='utf-8-sig'));data['version']='2026-11-19-voice-dock-flow-input'
    updates={
      3:('原缩放/托盘保留，右键快捷入口已接','11-19首层右键含收起至原托盘、缩小、放大；实际尺寸及隐藏/恢复探针通过。设置/日记原最大化保留。用户确认收起效果好；真人各入口/跨DPI仍待验。'),
      4:('DeepSeek真实回复通过；云端TTS仍不稳定','11-19最终原客户端固定测试首字3015ms，正文返回；百炼约30秒超时转微软，首音发送34160ms。当前网关至少该请求可用，不能据此承诺持续稳定。原上下文预算/字幕保留。'),
      5:('原麦克风旁折叠按钮与自动回复链已验','原MicModeCanvas右侧44逻辑像素字幕按钮，原窗口展开/收起不停止连续语音；位置跟随角色/屏幕并允许当次拖动。17项原生检查、14项DOM通过。修复等待误取消/静音取消待识别；固定PCM原WS到真实服务8项通过。半双工、真人麦克风准确率/指针点击未验。'),
      6:('真实固定语音通过；非云端流式听写','百炼qwen3-asr-flash最终识别；微软临时预览不代表云端最终结果，清理预览不再阻塞云端。最终固定你好音频识别6491ms，原WS自动回复通过；真人噪声/口音准确率未验。'),
      7:('两段预备/短尾音延展已部署；云端超时仍在','默认prefetch2、同语气80ms/最多32字合并、稳定未完句尾音最多120ms WSOLA（0关闭/上限200）；hybrid/1200ms储备/900ms上限保留。36项本地检查通过。严格云端固定试验串行5153ms断档、预备无测得断档但首音更慢；非普遍速度保证。最终原客户端百炼超时回退微软，首音34.16秒。仍逐句收齐PCM，真人听感未验。'),
      13:('原快捷键保留，后台受游戏保护控制','首层右键默认开启游戏输入保护：外部程序前台时阻止原回调/PTT/区域轮询唤起，已按下录音仍可结束。关闭保护恢复旧后台快捷键。15项托管输入契约通过，不吞系统键；实体设备与冲突/持久化未全面验收。'),
      24:('原WS真实链通过；供应商超时未解决','原生17项、固定音频原WS真实服务8项通过；字幕区分临时预览/云端识别/等待模型/语音合成。DeepSeek本轮真实可回复，但百炼TTS有超时转微软；本机连接正常不能代表全部上游稳定。'),
      28:('原生/托管检查通过；真实游戏待验','首层右键可收起/缩放/切游戏输入保护；继承无激活隐藏托盘/全屏让位/Unity导航关闭，并保护原全局回调和每帧轮询。17项原生、15项输入契约通过；不更改设备驱动/系统输入，未验实体手柄、Steam输入、独占全屏。')}
    for index,(status,detail) in updates.items():data['features'][index].update(status=status,detail=detail)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for rel in ('AGENTS.md','HANDOFF.md','CHANGELOG.md',REPORT):
        dst=W/'mod_workspace/docs'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/rel,dst)
    print('Updated root documentation, feature inventory and matching docs copies.')

if __name__=='__main__':main()
