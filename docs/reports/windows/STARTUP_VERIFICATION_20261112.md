# 改造版启动、文字协议与声音现场复核

日期：2026-11-12（Asia/Ulaanbaatar）。本报告优先于旧文档中“全部改造完成、实际可用”的泛化结论。范围为用户反映没有运行改造版、发送文字无响应的问题。

## 最终已确认与未完成

- 当前使用独立副本 `G:\animates\work\mod_workspace\Animates.exe`，不是原安装器或 AppData 原版；通过实际进程路径核对。
- 用户确认看见角色，右键角色的 Ask/文字入口能打开输入框；输入框不是默认常显。
- 用户实际发送文字后，桥接记录到接收、DeepSeek 回复、TTS 下载、PCM 生成与发送完成；用户最终确认“没有字幕，有声音”。**文字到回复声音已通，字幕未显示。**
- 当前桥接为 `127.0.0.1:18081`，`diagnostics_version=2`，`audio_decoder=miniaudio`，与副本 DLL 内端点一致。
- 麦克风 STT、服务端完整打断、多模型切换界面、完整本地角色/日记/账户 API 均未实现。口型/身体动作是否正确对齐声音、完整停启与干净配置安装未验收。

## 发现的问题和对应修复

### 1. 原启动器误报成功

旧 BAT 只按 netstat 判断端口、启动后台后等两秒，不核对服务身份、客户端路径、进程存活或握手，然后固定打印“启动完成”。初次现场启动实际上数分钟后才进入会话，不能把 BAT 已退出当成程序可用。

新增 `work/start_mod.ps1` 和根目录 `启动Animates自用版.cmd`，副本 BAT 转交新脚本。现在先核对配置端口与 Config.Runtime.dll 的端点，再核对健康接口服务标识/诊断版本；启动或复用精确路径的客户端，等待启动日志和 WebSocket 连接。等待中每 15 秒输出阶段，默认最多 360 秒；超时失败并保留进程供诊断。启动器成功只表示 boot/bridge ready，不能代替 UI 和真实对话验收。

修复了初次查询进程时 ExecutablePath 尚未返回的问题：等待图像路径后再记录身份，不以空路径认定验证成功。

### 2. 客户端文字被桥接丢弃

用 dnlib 读取实际副本 `PipecatConversationController/<SendUserTextMessage>d__139.MoveNext`：消息是 `type=send-text`、正文位于 `data.content`，随后调用 `PipecatFrames.SerializeMessageFrame` 和 WebSocket.Send(byte[])。

实际封装为 Frame field 4 → Message field 1 → UTF-8 JSON。旧桥接只认普通文本 `text.submit/text-input`，而 BINARY 分支全部 pass。现在按客户端合同解码 Message 帧，兼容原先的普通文字输入；音频/图像帧不会误投文字模型。

### 3. 模型已回复，语音转换阻塞

真实日志显示 LLM 已返回，但后续长时间停在语音阶段；健康接口也曾无法响应。独立测试确认 Edge-TTS 可以下载 MP3，原 ffmpeg 转换则出现超时。

最终移除桥接中的 ffmpeg 进程转换，使用 miniaudio 1.73 在进程内解码/重采样（通过工作线程执行），不再依赖启动 145 MB 的外部 ffmpeg.exe。仍对下载和转换设置超时，健康接口提供 last_turn 阶段和错误类型，且不返回密钥或聊天正文。没有修改其他应用使用的 ffmpeg。

当前 TTS 配置为 `zh-CN-XiaoxiaoNeural`、24kHz、16-bit、单声道 PCM。Edge-TTS 是在线语音服务；miniaudio 只是本地解码器，不是新 TTS 模型，也不是原 Ani 声音。可参考 [miniaudio 官方项目](https://github.com/irmen/pyminiaudio) 的内存音频解码接口。

默认关闭自动问候，避免用固定问候冒充模型成功。用户实际输入才走真实 LLM 调用。TTS 仍先取得整段 MP3 再生成 PCM，不应描述为完整边生成边播放。

### 4. 旧端口残留与作用范围

旧 18080 实例未响应，Stop-Process 后仍在 tasklist/netstat 列表；进一步 taskkill 报“没有运行实例”。未确认底层原因，未修改系统网络/安全软件或结束无关应用。

使用核对为空闲的 18081 继续；只改造副本 Config.Runtime.dll 的本地端点与本地配置端口，并使 `patch_dlls.ps1` 从配置取端口。未重新应用或改写 Assembly-CSharp 的现有补丁。启动器验证 DLL 与配置一致，防止端口再次错配。

新的 stop 脚本按照运行记录中的路径、创建时间、桥接实例与脚本识别目标，替换旧按映像名称/端口强杀全部进程的方式。创建时间按 UTC ticks 比较，避免 PowerShell JSON 日期格式差异。停止脚本已做语法检查，未为测试而关闭用户当前已工作的会话。

## 实际验证证据

| 检查 | 结果 | 范围 |
|---|---|---|
| 精确客户端路径 | 指向 mod_workspace | 不只是 EXE 名称比较 |
| 启动日志和桥接 | boot done、真实 WebSocket 已连 | 迁移到 18081 后重新核对 |
| 用户界面反馈 | 角色、文字输入框可见 | 用户确认，未自动截图证明动作效果 |
| 真实文字输入 | 已到桥接，LLM 返回，语音发送完成 | 用户发起，不额外主动发起付费 LLM 测试 |
| 真实 TTS 独立测试 | 89,856 字节 PCM，生成 `work/mod_runtime/tts-smoke.wav` | 24kHz/16-bit/单声道，1.872 秒；不包含用户聊天正文 |
| 声音反馈 | 用户确认有声音 | 字幕未显示，动作同步未验收 |
| 本地协议测试 | 5/5 通过 | 模拟 LLM/TTS：两轮文字/音频、麦克风分离、损坏帧、失败收尾、事件循环响应 |
| 原出厂基线 | 对受影响的两个原 DLL 与既有逐文件清单比对 | 结果见 verification.json；不等于本轮重验全部 552 文件 |

一次实际用户输入的记录（不包含正文）：16:34:12 接收文字，16:34:17 模型回复，16:34:23 生成 509,184 字节 PCM，16:34:33 发送完成。这不是低延迟或所有网络状态下的性能承诺。

主要证据：[verification.json](../../outputs/20261112/startup-fix/verification.json)、`work/mod_runtime/protocol-tests.log`、`runtime-state.json` 与运行日志。旧 18080 的程序 stdout 包含历史正文，不进入交接包。

## 使用与回退

1. 启动：项目根目录 `启动Animates自用版.cmd`。看到角色后，右键角色选择 Ask/文字入口。不要用旧原安装器验证改造效果。
2. 停止：副本目录 `停止桥接服务.bat`。若身份核验失败，保留错误并检查记录，不能回退成结束所有 python/Animates 进程。
3. 配置：`work/bridge_config.json`，含本地 API 密钥，不打包、不打印、不提交。端口与 DLL 同步，不可只改一处。
4. 依赖：`work/bridge-requirements.txt` 是本轮固定版本清单；`work/bridge_env` 为本地运行环境。
5. 回退材料：`work/startup-fix-backup-20261112/` 中保留先前脚本、DLL 和配置；目录可能含凭据，已排除跟踪与交接包。回退需同时处理端口配置和 DLL，不能盲目重放全部补丁。

本轮没有重新制作产品安装包。根文档及副本 docs 已同步；`outputs/20261112/startup-fix/Animates_handoff_docs.zip` 仅为配套文档/验证材料，不含用户配置密钥和运行环境。
