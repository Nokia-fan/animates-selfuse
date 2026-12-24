from pathlib import Path
import shutil
P=Path(__file__).resolve().parents[3]
entry='''## 原UI八角色与后台通知完整路径，分块语音候选（2026-11-16 20:04）

697441完整原生候选实际冷启6项通过，evidence/native-ui-20261116-194521，PID5327，安装30.78秒、加载24秒；scene.png已看。orientation-20261116-194747实际6项通过，包含原生会话横屏/原设置横竖屏交互，native-conversation-landscape.png已看，人物及原Compose显示正常，旋转设置恢复。

selector-native-20261116-195110实际原设置→切换伙伴→圆形头像→切换→每个角色新JNI加载回调→原聊天输入框，共8角色/32项通过。六张Valentine/Mika/Jareth/Nixie/Bot/Raccoon会话图已看，Yuki冷启图已看；Ani本轮会话图保存待看。194807误点文字标签，194930已点头像但测试仍误认按钮文案为“选择”，实际设置来源是“切换”；看图后只修测试并通过，产品未为这两次误判改动。

background-reply-20261116-200213实际8项通过：原API表单保存loopback配置、原发送控件提交、Home后响应完成、真实回复逻辑投通知、点击回已完成原会话，一次虚构请求且无真实密钥。195352首次检查通知过早，随后cmd notification list确认QA通知存在；195811/200030固定竖屏坐标在Home返回横屏后失效。测试改读当前尺寸/新控件边界及限时等待，未为这些测试假失败修改通知业务。旧native退出卡顿仍未确认修复。

新增分块TTS源码：SpeechApi暴露既有BailianRealtime.AudioSink，OriginalConversation的VoiceController.Engine支持流式append/complete，NativeRuntime按同一speechId逐块appendInferenceSpeech并在合成完成后completeInferenceSpeech；取消后丢弃排队旧块，中途断线停止部分音频。兼容HTTP端仍整段解码播放。备份before-streaming-20261116，没有修改protected旧engine。此阶段未加VAD/连续收音，不把WebSocket分块等同真人连续对话。

完整697443已构建/签名/DEX及凭据排除审计通过：outputs/20261116-195522/Animates-original-ui-native-probe.apk，622387712字节，SHA e77c9cf0f9212abb45e5b9138954176acba2b9434a80cff9260ddd745513cc21。StreamingNativeInstrumentation/verify_streaming_native.py正在用固定历史合成PCM、loopback Qwen协议延迟response.done验证提前AudioTrack播放、完成、取消及断线；尚未取得结果，不能称边合成边播通过。主机websockets17.4既有环境可用，未新装依赖；无新真实供应商调用。

正式main仍v9；本轮候选未正式发布/配套ZIP尚未生成。后续需分块原生验收、真实固定TTS回归、连续语音方案及完整组合收尾。真人麦克风/听感、原介绍视频、缺失服装及原厂服务端提示词仍有缺口，不能宣称原版全功能一致。

'''
for rel in ['HANDOFF.md','CHANGELOG.md','apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md','work/android_original_ui/CONTINUE_20261116.md']:
    p=P/rel;s=p.read_text(encoding='utf-8');first,sep,rest=s.partition('\n');p.write_text(first+'\n\n'+entry+rest.lstrip('\n') if first.startswith('# ') else entry+s,encoding='utf-8')
for folder in ['work/android_mod/docs','work/mod_workspace/docs']:
    for name in ['HANDOFF.md','CHANGELOG.md']:shutil.copy2(P/name,P/folder/name)
    for rel in ['MOBILE_ORIGINAL_UI_RESTORE_20261116.md','apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md']:
        target=P/folder/rel
        if target.parent.exists():shutil.copy2(P/'apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md',target)
