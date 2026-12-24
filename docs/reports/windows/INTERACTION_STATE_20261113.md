# 交互动作与语音识别复核（2026-11-13，第二轮修正）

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
