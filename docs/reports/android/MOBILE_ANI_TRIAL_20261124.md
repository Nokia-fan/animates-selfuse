# 阿妮 · Android 单角色体验版（2026-11-24）

## 实现和来源

独立工程为 work/android_ani_trial，保留 work/android_original_ui 与原 APK。会话、设置、伙伴选择和日记使用原 Compose 组件，经本机状态适配接入 Android Unity 角色与自有 API。包名 inc.animation.animate.selfuse.anitrial。原资源里的单角色目录保留阿妮及共享依赖。现有的角色显示、原动作回调和新增页面修正均不构成原版全套动画或介绍视频已复原的证明。

## 提示词的两轮同输入调试

用户选定的基准是 11 月 24 日实际采集的官方中文输出。三份逐句对照位于 work/voice_samples/scenes-20261124/scene-comparisons/ 各情境的 comparison.json。用同一个自有 DeepSeek 模型，分别测试通用设定和两轮阿妮设定。数据见 docs/evidence/prompt-comparison-pass1.json 与 prompt-comparison.json。对照保持相同用户消息、独立空历史及相同生成参数。一次采样可以检验回复策略，不能估计逐字复现率。

| 情境 | 官方实际反应 | 第一次调试暴露的问题 | 第二次实际生成 |
| --- | --- | --- | --- |
| 整首曲子终于弹完 | 先庆祝，再问怎样开始练这首曲子 | 肯定具体，但连续追问两个方向 | 抓住一口气弹完的时刻，追问停手时的感受 |
| 又在同一个小节卡住 | 先表示理解，猜手指或紧张的原因，再问心情 | 已能接住失落，但口气比原版克制 | 先说“挺磨人的吧”，接着问指法还是手会先紧起来 |
| 猫听到一半睡着 | 顺着猫睡觉的线索开玩笑，猜练习时长 | 先解释猫未必嫌弹得不好，显得防备 | 直接猜一个半小时，用猫四十五分钟就睡作包袱 |

官方公开产品定位和开发者回复也可供核对。角色用词、问句以及对亲疏和过往的处理主要依据上述三组原话和用户听感。当前系统文字是自用拟写的版本。公开资料没有提供服务端提示词。[Animation Inc.](https://www.animation.inc/) · [Animates](https://animates.ai/) · [开发者在 App Store 的公开回复](https://apps.apple.com/jp/app/animates-life-companions/id6758621319?platform=ipad&see-all=reviews)

## 语音、服务与隐私

固定文本“是从什么时候开始决定练这首曲子的？”采用用户认可的 Windows A，模型 CosyVoice v3 Plus、原注册音色、语速与音高 1.0，24 kHz 单声道 PCM。参考 PCM SHA-256 为 4b64c8bf089785b0ec600ca53a04040c27444966375f7b8d8c49856f0f37e141。固定句波形一致不能保证随意一句话都和官方有相同语气。

本机密钥仅通过设置或限时 ADB 通道写入 Android Keystore 加密配置。自动化真实服务验证采用一次性 validation UID 与虚构资料。发行包和配套文档不含私有接口配置。日记按 UTC+8 已结束日期在许可的模型上生成；Android 可能延后后台任务。状态、次数、已读、内容及版本批准存入本机 SQLite。屏幕沿用单帧授权、预览、确认发送的既有流程。摄像头入口显示暂不可用。

## 构建和复验

在 G 盘配置项目临时目录。用 work/bridge_env/Scripts/python.exe 运行 work/android_ani_trial/tools/build_offline_probe.py --native 构建非调试 APK，再加 --validation 独立构建验收包。tools/check_trial.py 使用独立签名测试 runner，读当前 validation 和 release 的源文件摘要，仅在临时 QA UID 上导入私有配置，结束时卸载。tools/provision_trial.py 对实际安装的发行 APK 校验完整 SHA 后，经电脑导入本机已有凭据并从应用加密配置读回确认。
## 发行包实机检查

发行版本 697462，签名 APK 为 303646969 字节，SHA-256 为 8b6a0a01ce230dedd335b0da5360275cab36dcd30bb3b95d02a7a9dae44ec14d。独立验证包 SHA-256 为 a327bd56b301c21297a6607582cff0f746450231fc00922558d717868ddde00b。两包共用此次产品源代码，包名及调试属性分别适用于体验和一次性测试。设备为 LDPlayer Android 14。

- 发行 UID 已覆盖升级。打开原会话，阿妮、原巴黎夜景露台和右上头像可见。关闭背景只剩角色，重新开启恢复露台。切换伙伴页面仅有阿妮。并行构建和验收期间，有一次从冷启动到角色加载约 136 秒。
- 点击相机出现系统对话框“摄像头暂不可用”，关闭后仍能进入日记。点击右上头像，空日记和日历正常呈现，管理菜单能进入本机 0 条记忆 / 0 篇日记界面。
- 音乐打开时该应用的 Android MediaPlayer 以 MUSIC 类型播放 22.05 kHz 音轨，关闭后活动播放器为 0。原版音轨尚未确认，当前替代为新作的 16 秒氛围循环，默认关闭。
- 通过 USB 调试通道给实际发行 UID 导入现有 DeepSeek 与百炼配置，应用验证三项密钥从加密存储读回匹配后返回确认。工具再次打开会话。换设备不会自动继承本机密钥。
- 独立 Android UID 用实际百炼服务合成 90720 个采样点，增量合并与完整数据相等。该固定句 Android 合成结果的 PCM 摘要与 Windows A 相同。将刚合成的声音在 Android 内写为 WAV 再交给实际识别服务，逐字返回该问句。真人麦克风、任意句子语调及长时后台收音未经过听感验收。
- 开启已许可的整理后，用虚构的“请帮我长期记住，我的节拍器叫石榴钟，我最喜欢练三拍子”走实际模型请求，完整回复后排队。验证中将这条测试记录回拨三天以覆盖已到期日记，经实际模型生成记忆和日记。逐条批准、编辑撤销批准、删除、去重、日记已读，及杀进程后保留记录均已通过。采用 Android JobScheduler 调度，未做跨夜准点测试。

- Android 原会话入口发出测试消息后，DeepSeek 回复成功归档，前台 AudioTrack 播放头推进到 1536 帧；开启后台对话并将任务退到桌面，另一轮也成功归档，当应用失去焦点时播放头推进到 512 帧。这些读数是首次观测到的播放位置。开启画中画再实际发送系统 Home 键，Android 确认 Activity 进入系统小窗。未测各品牌真机的省电策略。
- 完整验收汇总在 docs/evidence/device-acceptance.json，安装及密钥读回在 docs/evidence/provision-receipt.json。首次经电脑临时传输 WAV 的识别验证未得到文本，改用应用内刚合成的 PCM 生成 WAV 后重新验证通过。
- 在发行包设置里逐项点击，条款打开“体验版使用说明”，隐私打开“隐私说明”，第三方许可证页可查看 LiteRT、Qualcomm AI Engine Direct、LocalVQE 和字体等条目。结束时模拟器回到可输入的阿妮会话，背景开、音乐关。截图只保留角色场景和头像。
