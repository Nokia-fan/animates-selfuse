# Animates 手机版功能与自用改造规格

> 2026-11-15后续：[MOBILE_PERSONAL_CANDIDATE_20261115.md](MOBILE_PERSONAL_CANDIDATE_20261115.md)。本机连续性已写入候选并有v10限定运行记录，修正版v11未完成设备回归，正式仍v9；不能把候选编译当全部能力通过。

> 2026-11-15系统功能后续：[MOBILE_SYSTEM_FEATURES_20261115.md](MOBILE_SYSTEM_FEATURES_20261115.md)记录v9实际PiP/本机通知/授权单帧明确发送、自有模型固定图识别和八角色重建；优先于下方旧未实现时点。真实语音/真机/完整后台及记忆日记等仍欠。

> 2026-11-15后续自用更新：[MOBILE_USABILITY_VOICE_20261115.md](MOBILE_USABILITY_VOICE_20261115.md)记录697407/v7换装/完整存档/业务修复及独立TTS/STT配置和合成链验收；优先于下方旧时点。真实语音服务/听感、PiP/视觉通知/长期记忆日记仍未完成。

> 2026-11-15 业务复核补充：[换装与业务审查](MOBILE_WARDROBE_BUSINESS_REVIEW_20261115.md)。12服装/8独立发型对象静态存在，Nixie第二服装未找到，当前手机版换装UI/调用/保存尚未接入。新发现截断完成判定及新Intent取消问题尚未修复；原有通过项不覆盖这些分支。本轮未更改APK。

> 2026-11-15 资源更新：当前697403/v3已补齐原Android目录对应的九个包，八角色离线两轮切换及Ani新进程冷启通过，正式更新保留配置/历史。详见[角色资源与验收](MOBILE_CHARACTER_RESOURCES_20261115.md)。下文仅两角色/另六缺资源描述保留为旧版时点；语音等缺口不因此消失。

2026-11-15实际验收见[手机版验收与修复](MOBILE_ACCEPTANCE_20261115.md)：v2已安装，Yuki/Nixie可用，另外六个原选项实测超时，现按本地资源状态说明并阻止无效加载。短期上下文/真实API/生命周期等已测；其余手机功能仍按本规格推进，不把本地资源保护当充值门槛或补齐资源。

2026-11-15记忆链深入复核：[原手机版记忆、日记与上下文](MOBILE_MEMORY_DIARY_CONTEXT_20261115.md)细化原厂客户端/服务端边界：目前明确的记忆编辑来自onboarding事实卡确认，日记确认远端读取/已读而未确认正文编辑；模型上下文由已追到的会话服务链处理，生成/提炼/检索规则未知。不能把下方页面/JNI存在当后端算法已恢复。

2026-11-15迁移复核：[EXE与手机版能力对照](MOBILE_DESKTOP_PORTABILITY_20261115.md)逐项列出手机可采用的桌面成果、需要Android改写的部分及优先顺序；本轮仅调查，未增加已完成功能。

2026-11-15实施更新：[Android自用第一阶段](ANDROID_SELF_USE_PHASE1_20261115.md)为当前实际状态。独立自用包已签名安装，免厂商登录/本地充值判断，Yuki/Nixie真实显示、自有API文字收发与冷重启配置保存通过；语音、小窗、屏幕和通知仍待实施。以下未改/未安装是规格形成时状态，不覆盖本轮结果。

日期：2026-11-14（Asia/Ulaanbaatar）。对象：Android 1.7.2，versionCode 6974，包名 inc.animation.animate。本规格以手机版代码和用户已确认的方向为依据，供后续独立改造与交接使用。

2026-11-15实测更新：[雷电与原APK运行记录](LDPLAYER14_RUNTIME_VALIDATION_20261115.md)确认雷电14/Android14、原四split安装及Unity/IL2CPP启动，当前受Google Play许可和Google/Apple登录阻塞；实时角色与语音尚未验收。[改造工具与G盘环境](MOBILE_TOOLCHAIN_READINESS_20261115.md)记录可用工具、旧Apktool损坏及独立替代版、仍缺的编译环境。下文“尚未安装/运行”属于规格形成时状态，不覆盖本次实际进展。

手机版以应用内角色交流、系统画中画、后台交流、看屏幕和通知为主要使用形态。自用目标是保留角色与互动体验，取消厂商登录及充值额度门槛，接入自己的模型和语音等 API。当前交付为代码功能核查与实施规格，尚未修改 APK，也没有手机安装和运行验收。

## 用户已确认的方向

| 项目 | 本版要求 |
|---|---|
| 登录 | 自用版启动不要求厂商账户、登录、OAuth 或账户绑定；直接进入本地角色选择或上次角色 |
| 饥饿和充值 | 取消用户所说的“饥饿／充值”使用门槛；已定位的余额、每日／每小时用量及订阅限制纳入移除范围 |
| 功能开放 | 原有面向用户的功能不再受厂商付费档位限制；按实际资源和服务接通，失败或缺失明确显示 |
| API | 使用自己的 API；模型、地址及凭据可配置，沿用桌面版按接口和模型区分参数的经验 |
| 主要体验 | 应用内交流、人物小窗、看屏幕和发通知；按手机能力设计，不套用 Windows 桌宠窗口和五视图 |

“全开放”指自用产品的功能可用性。系统的麦克风、相机、屏幕捕获和通知授权继续保留；自有 API 的真实错误、限流和调用成本正常呈现。厂商服务器的账户、订单、订阅和余额不作为修改目标，自用功能由自己的实现和服务提供。

当前 Java 关键字索引与英文界面资源没有发现独立的 hunger／hungry／satiety／satiation 养成系统。可确认的限制是 balance、usageLimit、entitlements，以及每日／每小时额度和相机／屏幕共享锁定提示。因此先按这些实际限制落实“取消饥饿／充值”；不能据此断言原生库或动态内容中绝无其他机制。

## 手机上的实际形态

### 应用内角色交流

MainActivity 承载原生界面与 Unity，存在角色选择、会话、设置、日记、连接器和订阅页面的导航类型。会话消息包含文字、转录、音频和控制事件。角色的语音动画仍通过原生推理和 Unity JNI 连接，应优先保留。

### 系统画中画

已定位的“人物悬浮窗”使用系统 Picture-in-Picture。Manifest 为 MainActivity 声明 supportsPictureInPicture；qu/a.java 调用 enterPictureInPictureMode，设置 2:3 比例与操作按钮，并包含自动进入配置。jp/c.java 提供静音／取消静音和继续后台交流操作；MainActivity 处理进入、退出和离开前台的生命周期。

Manifest 没有声明 SYSTEM_ALERT_WINDOW，Java 索引也没有命中 TYPE_APPLICATION_OVERLAY／canDrawOverlays 等覆盖层入口。当前可以确认的是画中画，尚不能称为脱离矩形小窗、可任意拖动的透明人物覆盖层。如果后续希望这种覆盖层，应作为独立新增需求评估；本轮不自动扩大范围。[S01–S03]

### 后台交流

原设置有 Picture-in-Picture 和 Background conversation 两项。ConversationService 声明 microphone|mediaPlayback 前台服务，代码创建会话通知，显示连接、监听和静音状态，提供静音和结束操作。退出应用页面、进入画中画、转为后台交流和结束会话应分别处理；关闭小窗后是否继续说话不能只靠“窗口已隐藏”判断。[S01、S02、S09]

## 功能与改造对照

下表“已定位”表示静态代码或协议有依据，不表示手机上已执行通过；“接口”只证明原生入口存在。

| 功能 | 手机版证据和当前范围 | 自用改造要求 |
|---|---|---|
| 角色选择与加载 | 已有角色导航、远端 CharacterDto、Unity 加载回调；配置8角色，随包角色 bundle 仅见Yuki/Nixie相关项 | 本地角色目录和资源映射；逐个确认真实场景加载，不只改名称 |
| 应用内文字交流 | send-text 的 data.content、MessageFrame、会话页面与输入文案已定位 | 对接自有模型，保留流式字幕、错误与取消 |
| 麦克风交流 | ConversationService、AudioEngineNative、音频 protobuf、转录和说话事件已定位 | 接自有／手机可用 STT，核采样率、静音、转录提交与重复防护 |
| 角色语音与动画 | JNI 有 appendInferenceSpeech、completeInferenceSpeech、音频就绪／完成回调 | 自有TTS音频转换后走原推理和播放链；实测口型、身体动作和收尾 |
| 语义情绪 | 协议有 effect.start，JNI有 playEffect | 复用实际角色可用特效；对应说话内容，不随机轮播 |
| 取消与自然打断 | 协议有用户开始／停止说话，JNI有 interruptInference，音频引擎有VQE和参考音频入口 | 完整停止旧模型/TTS/音频/动画，并验下一轮；存在入口不等于全双工已可用 |
| 人物小窗 | 系统画中画，2:3，静音和转后台操作 | 保留原画中画，核前后台切换、返回应用和结束行为 |
| 后台交流 | 前台服务、会话通知、原设置开关 | 保留显式开关、状态和结束入口，手机锁屏/息屏/切应用实测 |
| 看屏幕 | MediaProjection捕获服务、ImageReader、截图帧及会话控制器已定位 | 接自有视觉模型，保留系统授权和停止入口；见下一节 |
| 相机交流 | CAMERA权限、翻转相机文案、ClientCameraFrame、会话cameraFactory已定位 | 接自有视觉API，验证前后摄像头、帧方向和开关状态 |
| 系统通知 | 会话控制通知、屏幕共享通知、角色Pushwoosh/FCM推送三类 | 保留运行状态通知；角色消息来源和后台投递改为自有方案 |
| 日记和当前想法 | DiaryEntryDto、摘要/未读/相伴天数、列表/已读接口与页面已定位 | 使用自己的本地存储和整理，保留原界面；配图服务另核 |
| 记忆 | onboarding.card的facts/summary→高亮与编辑→bio_confirm，另有重置入口；不等于完整长期记忆管理 | 本地角色隔离、可编辑和发送许可；原服务端生成/检索规则未恢复，详见11-15记忆专题 |
| Telegram | 原连接器页面、managed-bots及状态/深链DTO，数据库表telegram_bots已定位 | 自有机器人及私聊范围；取消对厂商托管账号的依赖，平台实测另做 |
| 服装、头发和背景 | CharacterTheme/Outfit DTO；JNI有changeCloth/changeHair/changeOutfitBackground/changeActiveBackground | 对照实际角色资源启用；不能把JNI接口当全部资源已在包内 |
| 音乐、舞蹈、录像和回放 | 原设置有角色音乐；JNI有submitMusicAudio/setDanceMode/startVideoRecording/playReview | 属于接口或设置线索；先追用户入口和资源，再安排适配与验收 |
| 联网搜索 | 订阅展示文案有Web search access | 未恢复Android侧完整搜索工具链；自有模型普通回答不当作搜索，需另接来源和结果链 |
| 通用手机控制和读取其他应用通知 | Manifest未见相应通知监听服务；本轮未定位通用操作链 | 不纳入“看屏幕”现成能力，不默认申请或添加 |

对应源码见S01–S17。原角色、图像和服务接口仍有动态资源／服务依赖，解除订阅提示本身不会补齐这些依赖。

## 看屏幕的完整链路

### 已定位的客户端部分

1. mr/a0.java 保存 ScreenCaptureConsentResult 的 resultCode 与 Intent；mr/l1.java 的会话控制器持有 screenCaptureController。授权结果和业务状态已有连接点，但发起系统授权页的具体调用位置本轮未追全。
2. ScreenCaptureService 创建“Sharing your screen”前台通知，通过 getMediaProjection 取得捕获对象，建立 VirtualDisplay 和 ImageReader。当前实现把较长边限制到1280，并包含捕获线程、回调和释放逻辑。
3. ju/k.java 使用 acquireLatestImage；ju/g.java 能停止服务、释放投影、图像读取器与显示资源。
4. zp/d.java 将图像序列化为 ClientScreenshotFrame，填 imageData、mimeType、width、height、attachOnly；相机使用独立 ClientCameraFrame。
5. ju/g.java 还有 AudioPlaybackCaptureConfiguration 代码，采48kHz参考音频并排除本应用UID。它说明存在系统播放音频采集尝试，不证明能抓取所有应用声音，也不证明已经把系统声音送到语音识别。[S04–S08]

这些代码支持“原客户端有屏幕捕获与上行能力”的判断。图像编码、取帧调度、完整授权入口以及图像到自有模型的理解和回复还需核全，不能把当前材料当成实时屏幕理解已通过。

### 自用版要求

- 用户从原入口开始／停止共享，界面和通知持续显示实际状态；系统拒绝、撤销或捕获结束时及时回收资源。
- 看屏幕请求必须路由到支持图片输入的自有模型。可以与聊天模型共用兼容接口，也可单独配置视觉模型；仅文本模型不可静默接收后丢弃图片。
- 开始共享后的取帧间隔、触发方式、缩放和队列上限可配置；先按最新帧处理，防止积压过期截图。具体默认值待手机实测，不套用Windows参数。
- 屏幕帧和相机帧分别管理；明确何时随对话发送，停止后不继续采集或发送旧帧。图片默认不进入长期记忆和交接包。
- 图像调用、编码、网络、模型响应和播放分段计时；需要持续看屏幕时评估实际频率、耗电和API用量。

## 通知分为三种能力

| 类型 | 原代码 | 自用版处理 |
|---|---|---|
| 会话控制通知 | ConversationService：连接/监听/静音，静音和结束按钮 | 保留，与实际会话和麦克风状态一致；结束后清理 |
| 屏幕共享状态通知 | ScreenCaptureService：独立screen_capture通道和常驻状态 | 保留，让用户知道屏幕正在被分享；与停止/撤销同步 |
| 角色消息通知 | Pushwoosh/FCM；AnimateNotificationServiceExtension解析character_id/push_ref_id后打开对应角色；通知工厂尝试角色头像、消息分类和会话快捷方式 | 将消息生成和投递接到自有方案，通知点击返回正确角色；不能仅保留厂商SDK就认为免登录后仍可推送 |

PushDeviceRequest 包含provider/platform/hwid，说明设备注册也属于原远端链路。移除登录后须处理这些依赖，不能继承厂商凭据。通知工厂部分方法为jadx恢复失败占位，细节需进一步参考smali。[S09–S11]

用户已要求“发通知”；具体是对话回复提醒、定时关怀，还是模型主动发起消息，尚未指定。规格保留这些能力的设计空间，暂不擅自开启定时打扰。

若要主动通知，需要自己的触发规则、消息生成、持久待发记录、通知权限/开关、点击路由和防重复机制。应用运行中的本地通知、系统调度任务和远端推送应分别验收；本轮Java索引中出现的WorkManager/AlarmManager库不能证明原版已存在角色关怀任务。应用退出或进程被回收后的投递策略仍待选定。

本轮“发通知”指向系统发布本应用通知。它不自动包含读取QQ等其他应用通知，也不自动包含替用户回复外部消息。

## 取消登录和充值限制的实施范围

| 层次 | 已定位位置 | 自用替代行为 |
|---|---|---|
| 启动与账户路由 | OAuth Activity，SignInResponse/SocialSignInRequest，原账户菜单 | 本地首次设置→角色选择→会话；厂商登录/退出/删厂商账户页面移除或改成本地配置管理 |
| 会话认证 | 协商结果wsUrl/token/sessionId、WebSocket Bearer | 自有服务契约和用户自己的API凭据；模型401作为配置错误，不跳回厂商登录 |
| 账户状态 | AccountAgentStateDto：balance、usageLimit、entitlements；ns/i.java同时接accountAgent与billing | 取消厂商账户状态作为本地功能的前置条件，保留必要的角色互动状态 |
| 用量 | UsageLimitsDto的daily/hourly，cap/resetsAt，UsageLimitStatus与nudges | 取消厂商用量耗尽和升级门槛；自有API真实配额/错误单独显示 |
| 功能权益 | FeatureGateDto的enabled/disableAt、相机/屏幕共享benefit denial | 面向用户的现有能力改按本地配置、系统权限、资源及自有API可用性判断 |
| 订阅与充值界面 | RevenueCat/Billing、SubscriptionPlans、购买/恢复/升级提示 | 自用版移除这些购买流程和催升级提示，不连接厂商订单/权益系统 |

这是一组跨层改造，不能以隐藏按钮或改一处布尔值验收。成功标准是：无厂商登录的新装状态能进入角色与会话，切换角色、相机、屏幕、小窗和后台能力不会重新触发厂商权益门槛；失败有可读原因。不能把所有远程开关一律置真，调试、遥测、设备能力和用户授权不属于订阅开放的同一含义。[S12–S14]

## 自有 API 与手机架构

优先评估手机端直接使用自有API的运行形态；不预设日常使用必须开着这台Windows电脑。桌面现有Python桥接是协议适配参考，不能直接当手机版已具备的依赖环境。是否将适配逻辑放进手机模块，或使用自己的远端适配服务，应在最小链验证后确定。

| 服务 | 配置内容 | 对应能力 |
|---|---|---|
| 对话模型 | 基址、密钥、模型、流式、输出/上下文预算、模型专属思考参数 | 文字和语音识别结果的交流 |
| 语音识别 | 自有STT地址/模型/密钥，或另行验证的手机识别方案 | 连续/分段麦克风输入及转录 |
| 语音合成 | 自有TTS地址/音色/格式等，或另行验证的手机TTS | 原音频推理和播放所需PCM |
| 视觉 | 支持图片的聊天模型或独立视觉模型与凭据 | 相机和屏幕帧理解 |
| 日记和记忆 | 本地存储、整理模板、可选额外模型调用及发送许可 | 角色连续性与可管理个人数据 |
| 通知 | 本地通知配置；如需远端投递再配自有推送服务 | 角色消息和主动提醒 |
| 搜索与连接器 | 独立工具/自有机器人配置，按实际需要启用 | 联网搜索、Telegram及后续扩展 |

设置融入原手机应用。凭据不写进资源包、日志和交接文件；保留原版提示词/行为流程的可追溯来源，自制模板单独标明。日记、记忆和摘要沿用本地保存与明确发送许可的方向。

## 桌面经验的采用方式

可以参考：模型参数分档、流式模型边界、自然分句和预缓冲、取消收尾、语义情绪、角色隔离、存储许可、分阶段计时、真实执行回执和恢复机制。Windows语音、PowerShell、WebView2、Mono DLL补丁及窗口五视图需要手机替代实现。

桌面最新记忆/日记依据是 `reverse/00-report/MEMORY_DIARY_RUNTIME_REVIEW_20261115.md`：LLM工具主动请求记忆，后台只写记忆/滚动摘要；每日时点单独生成日记。桌面两个开关已开启，隔离真实模型流程和正式日记积压补做通过；摘要聊天仍未开启，生成默认本机，引用保留条目/版本许可。11-14策略报告保留设计来源，不能再把当时开关关闭/仅模拟当当前现状。图片获准发送时默认走当前聊天LLM，也可完整配置独立视觉服务，模型必须支持图片，真实屏幕/视频理解仍未验收。Android可借鉴上述机制，当前未移植或启用；不自动继承桌面数据/许可，手机调度需重新设计。完整迁移差异及本机30轮历史/缺工具链等缺口见MOBILE_DESKTOP_PORTABILITY_20261115。

## 分阶段交付与验收

### 模拟器作为前期测试环境（2026-11-14补充）

安装和原包启动现以[11-15运行实测](LDPLAYER14_RUNTIME_VALIDATION_20261115.md)为准：已在G:\LDPlayer14安装雷电14.0.36.0，Android14和ADB通过，原包可到登录页；实时角色/语音仍未验。此前准备页、下载中、国际版备用启动取消、[11-14记录](LDPLAYER14_RUNTIME_20261114.md)及下文“未下载”为早期历史，不作为当前进度或完整功能验收。

可先用雷电14替代真机推进安装调试和业务链验证。当前Manifest第12–14行要求minSdkVersion=30（Android 11），雷电9的Android 9不满足此最低系统要求；[雷电官方14说明](https://help.ldmnq.com/docs/FAQ-lei-dian-14-yun-xing-chang-jian-wen-ti)确认雷电14采用Android 14。[官方命令行文档](https://help.ldmnq.com/docs/LDPlayer-ming-ling-hang-kai-fa-zhe-shi-yong-shuo-ming/800187326)支持雷电14/9的实例和应用管理及ADB接入，可用于安装split、抓日志和重复调试。

这是候选环境判断，不是Animates兼容性验收。此包的ARM64原生库、Unity渲染和原生推理能否在模拟器运行，仍须先验；不能仅凭“64位模拟器”推断ARM64库全部兼容。通过基线后可在其中测试免登录、自有API、文字/语音、权限、通知和屏幕捕获，画中画及前后台行为以实际结果记录。

MediaProjection在模拟器内捕获的是安卓虚拟显示内容，不会直接捕获Windows桌面。实际手机的麦克风/扬声器回声、相机、锁屏/省电/后台保活、耗电和真实推送投递仍需真机补验。当前未下载、安装或启动雷电，未改系统虚拟化设置；若后续安装，下载、镜像及主要数据放G盘项目目录。模拟器不能代替登录/API/充值门控的产品改造。

| 阶段 | 交付内容 | 手机实际验收 |
|---|---|---|
| 1 原生基线 | 独立工作副本、保留原split/资源/签名基线，明确设备和系统版本 | 安装、冷启动、一个随包角色和原生推理；记录重签/保护壳实际影响 |
| 2 本地入口与自有交流 | 本地启动、API设置、自有文字模型/TTS、原字幕与动画 | 新装无厂商登录可进入，连续多轮文字/发声/动作/取消；厂商充值不再阻断这条链 |
| 3 手机语音与小窗 | STT、静音、画中画、后台服务和控制通知 | 前后台/小窗/返回/结束/锁屏场景，实际麦克风和扬声器体验 |
| 4 视觉 | 屏幕共享和相机→自有视觉API | 同意/拒绝/撤销/停止、切应用、帧新鲜度、模型实际识别和回复 |
| 5 通知与连续性 | 自有角色消息通知、本地日记记忆和必要持久任务 | 点击对应角色、不重复、静音开关、进程恢复；真实整理质量单列 |
| 6 全功能收尾 | 其余角色、原有外观/音乐/录像等用户功能及需要的工具链 | 每项按资源、业务链、权限和实机效果验收；原订阅权益不再成为前置条件 |

阶段顺序是工程实施建议。用户确认的最终范围包含功能开放、看屏幕和通知，不能在文字聊天通过后把这些从目标中删去。无真机时可做静态/模拟契约检查，但不会把安装、画中画、屏幕理解、通知和真人语音标为通过。

## 代码依据

路径前缀J为 `G:\animates\apk-reverse\03-java-source\with-res\sources\`，R为同级 `resources\`。行号来自本轮文件；重导出后应重新定位。关键31文件的SHA-256和非敏感标记行见 `05-evidence/mobile_feature_review_20261114.json`。

| 编号 | 源码位置 | 支持的观察 |
|---|---|---|
| S01 | R/AndroidManifest.xml:22、131、158、162；J/inc/animation/animate/MainActivity.java:323、385、418 | 通知权限、画中画、捕获/会话前台服务、前后台生命周期；Manifest没有覆盖层权限 |
| S02 | J/qu/a.java:42、59、76；J/jp/c.java:83、95 | 画中画进入、2:3比例、自动进入、静音与后台操作 |
| S03 | R/res/values/strings.xml的settings__picture_in_picture、settings__background_session；J/mp/k1.java:213 | 画中画与后台交流设置线索 |
| S04 | J/mr/a0.java:14、36；J/mr/l1.java:126 | 屏幕授权结果及会话捕获控制器 |
| S05 | J/inc/animation/foundation/mediaprojection/ScreenCaptureService.java:91、119、135、142、165 | 屏幕状态通知、投影、最长边缩放、ImageReader和VirtualDisplay |
| S06 | J/ju/k.java:19；J/ju/g.java:92、105、139、208 | 最新图像、系统播放音频采集尝试、资源释放与停止 |
| S07 | J/zp/d.java:109、174、202；J/inc/animation/datasource/pipecat/proto/ClientScreenshotFrame.java:18 | 音频、截图、相机帧和尺寸/attachOnly字段 |
| S08 | J/bq/n0.java:9；J/bq/f0.java:13；J/bq/h0.java:13 | 已有消息类型及文字提交结构 |
| S09 | J/inc/animation/features/conversation/runtime/android/ConversationService.java:146、184、257、296 | 会话通知、结束/静音、前台服务和通知通道 |
| S10 | J/inc/animation/animate/push/AnimateNotificationServiceExtension.java:33；J/inc/animation/animate/push/AnimatePushNotificationFactory.java:60、142、237 | 角色消息点击路由、头像/快捷方式和消息通知；工厂部分方法恢复不完整 |
| S11 | J/hq/a.java:21 | 推送设备注册provider/platform/hwid |
| S12 | J/sp/b.java:15；J/sp/c2.java:13；J/sp/y1.java:13；J/sp/o1.java:13 | 余额、权益、每日/每小时额度、cap/resetsAt和功能门控字段 |
| S13 | J/ns/i.java:56；J/os/l.java:25；J/ur/o.java:61、93；J/ur/b0.java:35；J/tr/b.java:110 | 账户/Billing依赖、用量状态、权益拒绝与升级提示的业务连接 |
| S14 | J/eq/a.java:17；J/eq/d.java:17；J/hp/y.java:16；J/su/e.java:16、J/su/h.java:17 | 登录DTO、订阅页面、计划功能元数据 |
| S15 | J/fq/r.java:16；J/fq/b0.java:16；J/inc/animation/sdk/internal/unity/NativeBridge.java:424、465、536、544、553、579 | 角色数据、服装/背景、语音/情绪/中断/舞蹈/录像等JNI入口 |
| S16 | J/gq/d.java:17；J/gq/j.java:18；J/dq/k.java:277、390、961；J/hp/f.java:16 | 日记内容/统计/分页/已读和页面；不提供服务端生成算法 |
| S17 | J/hp/l.java:16；J/iq/g.java:18；J/inc/animation/datasource/database/AppDatabase_Impl.java:29 | 连接器、Telegram深链及本地telegram_bots表 |

## 本轮核查范围和交接

已对13,454个jadx Java文件生成关键字/序列化类型索引，选取31个关键源码文件复核，并解析Manifest和42条与功能有关的界面文案。索引为 `05-evidence/mobile_feature_index_20261114.json`，证据为 `05-evidence/mobile_feature_review_20261114.json`。关键字命中、DTO字段和JNI入口只按各自能支持的范围使用。

没有改产品代码、配置、依赖、资源或打包脚本，没有重签/重建APK、安装设备、启动手机摄像头/屏幕采集、调用模型或发送通知。前次20/20门控及验签结果仍属于对应资产检查，本轮没有重复执行，也不用于证明本规格功能已通过。

同步根目录HANDOFF.md、CHANGELOG.md及apk-reverse/STATUS.md、README.md，旧初查报告加本规格指针。新文档同步工作副本docs仅供交接；原安装器、原XAPK、桌面代码和历史归档均不覆盖。本轮没有新发布包。
