# 语音字幕可见性与实时识别（2026-11-13）

## 最新反馈与更正

用户已确认“打字和等待都有动作”，此前文字动作缺失已获现场通过。语音已能得到回复，但用户指出松开/发送后原输入窗隐藏，无法及时看到自己说了什么；仅后台recognized/audio_sent不构成可用交互。此前的录后识别也不提供边说边看字幕。

## 修改

- 只在原WindowsUIController.HandlePTTInput松开长按的SendHideInput调用处，改为LocalActivity.EndInput→原SendShowInput(text)。保留原输入WebView和关闭按钮，其他隐藏/关闭行为不做全局禁用。快捷键长按释放窗口保留的真实视觉结果待用户核对；输入框内其他PTT入口未逐项验收。
- WindowsLiveSTT在原PCM帧到达时启动隐藏的本机System.Speech流式识别，使用SpeechHypothesized临时文字与SpeechRecognized最终片段；不另开麦克风，不访问网络。SAPI要求可定位流，适配器保留不超过原30秒录音上限的内存音频；读到暂时无数据会等待，不能误报EOF。
- 录音阶段每500ms刷新原输入窗的“临时字幕”，松开后显示“正在确认”与最终“听到”。长句允许换行/滚动，不再只给省略号；沿用宿主setNudgeHeight调整原窗口尾部。
- 预览不触发LLM；松开后仅确认的final提交一次。流式失败/空正文自动回退既有整段Windows识别；可选API识别仍按原录后流程，不虚称所有API支持实时流。
- 延续受限音量补偿；新录音、断线、取消会关闭流式子进程。临时/最终文本仅进程内诊断和正常对话，不进health、打包日志或录音文件。原客户端录音/日志没有全面隐私审计。

## 实际验证

- 34项桥接回归通过；新增流式预览不得调用模型、松开只发送最终文字一次，并核对收尾。模型均localhost mock，无自动付费验收。
- 6项隔离原生契约通过，包含PTT保留text原生表面；10项IL检查通过。DLL编译/精确重启、桥接连接另核对；不是最终视觉验收替代。
- windows-live-smoke.json为真实本机识别器+按时间分块PCM：合成中文在释放前出现9次预览，首条约2024ms，最终文字正确。无真人麦克风、无网络。这证明本机流式适配能工作，不证明真人准确率和固定2秒延迟。
- 上一版真人后台证据microphone-metadata.json：8470ms/RMS30/峰值445 recognized，后续audio_sent。当前新流式的真人字幕、窗口保留效果、是否能看清长句尚待现场确认。
- 本轮启动曾超过指定120秒等待，脚本如实报超时；稍后核对Ani场景初始化、1个WebSocket连接，并重新调用启动器复用同一客户端确认ready。桥接更新只重载核对身份的进程，未启动第二客户端。不是把首次超时算启动通过。

## 文件与下一步

修改windows_stt.ps1、新windows_stt_live.cs/windows_live_stt.py、bridge_engine.py、LocalActivity.cs、patch_window_actions.ps1、verify_recovery_patch.ps1、local-input.js及测试/文档打包。原DLL可从interaction-fix-backup-*恢复，出厂解包不动。新交付仅文档证据ZIP，客户端仍依赖本地work环境，不是新完整安装器。

下一步验证长按时看到临时字幕、松开后原窗仍可见且最终文字保留；若其他PTT入口仍关窗，再按对应原回调修正。QQ/Telegram、完整视频、搜索/电脑控制等仍未完成。

接口依据：[Microsoft SetInputToAudioStream](https://learn.microsoft.com/en-us/dotnet/api/system.speech.recognition.speechrecognitionengine.setinputtoaudiostream)、[SpeechHypothesized](https://learn.microsoft.com/en-us/dotnet/api/system.speech.recognition.speechrecognitionengine.speechhypothesized?view=netframework-4.8.1)。
