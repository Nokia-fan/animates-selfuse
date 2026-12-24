from pathlib import Path
import shutil
P=Path(__file__).resolve().parents[3]
entry='''## 本机资料、启动选择、横屏和停止边界回归（2026-11-16 19:46）

697440无Unity小包outputs/20261116-193948，SHA 7f7ceaf5a6752dd7625641b550048ed02d411a808ea144e8feb032e3e96f3082，23659150字节。实际local-data-20261116-194042共6项：本机资料入口、提示词来源说明、角色设定冷重启保存、本机档案页、APP_START当前角色可选并进入原会话。193813先验4项后发现APP_START仍禁用当前角色；原hr.p实际按hr.w.e比较选中状态，与source无关，已改为启动页无正在会话角色（null），picked保留上次角色，设置页仍保留current。备份after-client438-20261116。记录分页和长消息、跨角色提示词隔离尚未专项UI验收。

orientation-20261116-194158共5项通过：真实sw600dp横屏、原设置页/下拉可交互、回竖屏、原页面继续可用，设备旋转设置已恢复。前次194126误将滚动区域下方未显示的启动项判缺失，看图后修测试，非页面渲染失败。此轮横屏仅无UnityUI，完整原生场景旋转待验。

original-screen-20261116-194211共14项通过：实际系统授权、新帧预览、明确发送且仅一次loopback图片请求，再取第二帧预览时点击通知栏停止共享，旧预览发送控件消失、服务结束无额外上传；两次一致DB/WAL只读快照+integrity_check、回复归档且不存图片。取消末尾force-stop改只读快照不代表之前native退出卡顿已解决，191451失败证据保留。

VoiceController在录音异常/结束finally清录音状态及资源；原mr.x停止动作现在同时传给voice.stop。behavior-20261116-194313共5项控制器检查通过：固定QA、无麦克风许可、实际录音权限失败反馈、isRecording复位、原mr.x调用实际VoiceController→测试Engine.stop。不是真人麦克风/真实音频听感验收。speech-import-20261116-194344用假Key执行已有加密聊天与空语音profile→首次Application导入→TTS/STT解密、暂存删除、密钥加密、旧聊天Key保留、auto关闭共10项通过；QA与instrumentation均卸载。未调用供应商。

完整697441已编译/签名/DEX和密钥排除审计通过，outputs/20261116-194314/Animates-original-ui-native-probe.apk，622383616字节，SHA 38cf4f0d100dec1f8873d85d946b70aad3a5623fa2a63375dbcb5ec209c7a2bc。仅向.validation安装，正在冷启实际组合验收；不要用440的小包回归当441全原生通过。正式main仍v9，未发布；新配套支持ZIP尚未生成。

工具新增verify_local_data_ui/verify_orientation/BehaviorInstrumentation和当前语音导入回归；所有缓存/依赖仍G盘。待完成原生横屏/角色导航/真实固定语音回归、运行稳定性及交付资料；连续语音/边合成边播放、真人麦克风听感、缺失原介绍视频等仍未验或未实现，不声称原版全功能一致。

'''
for rel in ['HANDOFF.md','CHANGELOG.md','apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md','work/android_original_ui/CONTINUE_20261116.md']:
    p=P/rel;s=p.read_text(encoding='utf-8');first,sep,rest=s.partition('\n');p.write_text(first+'\n\n'+entry+rest.lstrip('\n') if first.startswith('# ') else entry+s,encoding='utf-8')
for folder in ['work/android_mod/docs','work/mod_workspace/docs']:
    for name in ['HANDOFF.md','CHANGELOG.md']:shutil.copy2(P/name,P/folder/name)
    for rel in ['MOBILE_ORIGINAL_UI_RESTORE_20261116.md','apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md']:
        target=P/folder/rel
        if target.parent.exists():shutil.copy2(P/'apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md',target)
