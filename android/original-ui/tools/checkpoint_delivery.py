"""Write the final candidate checkpoint from actual receipts; run once after validation."""
from pathlib import Path
import datetime,json,shutil
R=Path(__file__).resolve().parents[1];P=R.parents[1]
def main():
    b=json.loads((R/'build/latest.json').read_text(encoding='utf-8'))
    rows=[]
    for pattern in ['continuous-voice-*','streaming-native-*','native-speech-*']:
        p=sorted((R/'evidence').glob(pattern+'/results.json'))[-1];v=json.loads(p.read_text(encoding='utf-8'));checks=v.get('runtime',{}).get('checks',[])
        rows.append(f"- {p.parent.name}：passed={v.get('passed')}，{sum(x.get('passed',False) for x in checks)}/{len(checks)}项；对应SHA {v.get('source_sha256')}。")
    entry=f'''## 原界面连续语音候选交接（{datetime.datetime.now():%Y-%m-%d %H:%M}）

最新完整候选{b['version_code']}：{Path(b['apk']).relative_to(P).as_posix()}，{b['bytes']}字节，SHA-256 {b['sha256']}。源文件逐项哈希已核对；正式main保持v9，未覆盖正式应用或数据。

本轮收尾实际记录（不同SHA的结果不能直接当最新包全部通过）：
{chr(10).join(rows)}

连续语音12项业务检查使用虚构识别文字与loopback聊天，并未启动真人麦克风；固定PCM分段10项另见vad-20261116-2040/results.txt。已通过原会话自动发送及归档、回复成功保留显式模式、忙时不重复收音、接口错误/空识别/后台/离开会话/停止关闭模式。不把这些检查称为真人连续对话验收。

streaming-native-20261116-204406重装时ADB卡住，204639读取设备APK SHA超过90秒，均未进入语音测试（sessions为空），失败记录保留。先重连ADB，再退出/启动雷电恢复；不认定原生退出卡顿已修复。verify_streaming_native.py新增设备APK哈希相同时复用安装，仍核验包身份，不用旧画面代替运行。

205243重启后10/11项通过，音频焦点停止在原5秒上限内未确认，记录仍为失败。测试随后增加focus_observation（实际等待毫秒、播放器及native id状态），把观察上限扩至15秒；产品代码没有为这次失败修改，后续若通过也不能据此宣称5秒内快速响应或根因已修复。

静态补充：原gf/b.java第454–459行明确含Telegram连接/打开机器人、摄像头许可、场景取色回调；当前OriginalConversation的对应noAction/noArg仍未接入，摄像头capability也是空适配。这些属于剩余功能差异，不应宣称只剩真人验收。外部连接器仍默认关闭且需要自有服务及明确范围；原介绍视频按用户要求暂缓，缺失服装与原厂服务端提示词未恢复，视觉服务未配置。真机后台、麦克风准确率、听感与口型音素同步仍未验。

新增USAGE_CANDIDATE.md，说明独立验收包、配置入口、普通录音/连续模式、退出行为及验收边界。package_candidate_support.py更新收录本轮按SHA区分的验证记录、失败记录、必要源码和使用说明，排除私有配置、签名材料及一次性编辑脚本；SHA清单不包含自身，并核对包内AGENTS/HANDOFF/CHANGELOG与源文档一致。交接包在outputs/support-*目录、其package.json记录哈希与对应APK，不能将配套包当正式发布。

下一步：完整连续麦克风→STT→真实聊天→TTS真人验收；原生暖恢复/退出稳定性定位；继续补摄像头/视觉、场景取色、可选外部连接器及资源缺口。正式包迁移和整体发布仍未执行，不能称“全部做完”或与原版完全一致。

'''
    for rel in ['HANDOFF.md','CHANGELOG.md','apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md','work/android_original_ui/CONTINUE_20261116.md']:
        p=P/rel;s=p.read_text(encoding='utf-8');first,sep,rest=s.partition('\n');p.write_text(first+'\n\n'+entry+rest.lstrip('\n') if first.startswith('# ') else entry+s,encoding='utf-8')
    for folder in ['work/android_mod/docs','work/mod_workspace/docs']:
        for name in ['HANDOFF.md','CHANGELOG.md']:shutil.copy2(P/name,P/folder/name)
        for rel in ['MOBILE_ORIGINAL_UI_RESTORE_20261116.md','apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md']:
            target=P/folder/rel
            if target.parent.exists():shutil.copy2(P/'apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md',target)
if __name__=='__main__':main()
