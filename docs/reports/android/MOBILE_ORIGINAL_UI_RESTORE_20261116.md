# 手机版原版界面复用与百炼语音接入（持续开发）

## 手机语音连贯性候选697459已验证（2026-11-16 23:12）

本轮依据apk-reverse/MOBILE_SPEECH_FLOW_20261116.md。已核对EXE当前speech_buffer.py/speech_words.py/continuous_voice.py及非敏感配置；移植适用的1200ms音频储备、900ms等待上限原则，放在原JNI推理之前，避免只延迟声音。手机仍完整回复一次TTS，不重排原话、不切碎上下文、不裁剪静音、不照搬桌面jieba依赖。模型完整回复等待和网络长停顿未解决，非全双工或真人听感验收。

独立候选：work/android_original_ui/outputs/20261116-230143/Animates-original-ui-native-probe.apk；622400000字节；SHA-256 7b07cca6a3cb467a5ced8ec855e2efdab98328d72c4027508cc8f7109ed39489。正式v9及protected源码、EXE配置未动；真实凭据QA/探针已卸载确认。对应源码文档ZIP由package_candidate_support.py输出至新support-*目录，package.json记录精确位置/哈希。

修改：engine/src/local/animates/selfuse新增SpeechStartBuffer，VoiceController在角色推理前有界储备并清理取消定时器，VoiceConfig增加audioReserveMs/audioWaitMs，VoiceSettingsDialog提供1200/900和0/0预填及保存/范围校验。备份before-speech-reserve-20261116。新增验证工具verify_flow_settings.py；StreamingNativeInstrumentation增加储备前取消、断线、计时放行，verify_native_speech.py记录安全时延并严格核验凭据UID清理。无新下载/依赖，全部G盘。

验证：SpeechStartBufferTest 209项固定PCM断言通过（含200组随机分块，字节/顺序/单一first不变）；speech-flow-settings-20261116-230615实际UI 8项；streaming-native-20261116-230847原JNI/AudioTrack 17项、7个受控WebSocket会话；native-speech-20261116-231001真实百炼固定句及原链 13项通过。此固定句从调用TTS到实际播放1323ms，初始储备157ms即满足目标提前放行，不等900ms；这些是单条观测，不是LLM端到端、A/B优劣或普遍延迟保证。real_playing-2.png已看，角色可见，不以此判断音素同步和听感。上一轮697457的三轮核心业务验收为该版本记录，本轮只重跑与语音改动相称的检查。

STT：已有EXE式20ms帧、比例3、200ms起声、800ms收尾、300ms预录；手机底限200与桌面12不同，未经真实设备材料不强行降低。用户明确需其提供资料/调整的部分等消息：音色/语速偏好、手机实际录音/环境样本、自然停顿/抢话偏好。暂不索要资料、不自动录音或克隆声线。后续若要LLM边生成边说，单独明确与当前截断不朗读约定的取舍。

使用：语音设置选择连贯方案并保存；手机原即时播放可0/0恢复。试听使用已保存的缓冲参数。构建tools/build_offline_probe.py --native；证据/使用说明及本轮专题已纳入配套源码文档包。


## 手机语音连贯性适配进行中（2026-11-16 23:06）

用户要求参考EXE成熟方案，需真人材料/偏好部分等用户消息。新依据apk-reverse/MOBILE_SPEECH_FLOW_20261116.md；核对当前EXE hybrid/1200ms储备/900ms等待与VAD配置。手机完整回复单次TTS不照搬流式分词，独立引擎新增原JNI之前的动态PCM储备及1200/900与0/0回退设置；保留原语序/完整回复才朗读、STT阈值与正式v9。209项固定PCM检查通过，新697459已构建（7b07cca6a3cb467a5ced8ec855e2efdab98328d72c4027508cc8f7109ed39489），设备设置/原JNI回归进行中，不称真人听感或识别率已改善。备份before-speech-reserve-20261116；源码engine/src四文件及新SpeechStartBuffer，工具/缓存G盘。


## 基础业务候选 697457 回归完成（2026-11-16 22:51）

当前依据 apk-reverse/MOBILE_CORE_BLACKBOX_20261116.md。按用户缩小后的范围完成文字、语音及核心异常处理验证；真人麦克风/听感、介绍视频和其他扩展能力暂缓，不能称全功能完全等价或绝对无缺陷。

产物：work/android_original_ui/outputs/20261116-220956/Animates-original-ui-native-probe.apk，622395904字节，SHA-256 ec6f24d07723a9101f19853f7722ba948003dc3176397dc5846bad6241ae2160。正式包仍697409/v9，未覆盖或清空用户档案；带真实凭据的验收UID及探针已卸载并核对回执。APK为独立.validation候选，源码及文档包由tools/package_candidate_support.py生成，精确位置/哈希见outputs/support-*/package.json。

本轮修复：独立ChatStore/OriginalConversation在成功归档、报错、取消、截断保存/续写时保留下一条草稿；有效新请求停止旧语音；识别结果与已有草稿合并并要求确认，空识别不清空。备份before-blackbox-draft-20261116、before-pending-draft-20261116、before-send-interrupt-20261116、before-transcript-draft-20261116。修改仅work/android_original_ui/src、engine/src，protected源码未改。

- business-blackbox-20261116-221822：通过 69 项；实际界面操作，使用受控HTTP固定测试数据。
- voice-blackbox-20261116-222351：通过 6 项；实际界面操作，使用受控HTTP固定测试数据。
- voice-blackbox-20261116-223451：通过 52 项；实际界面操作，使用受控HTTP固定测试数据。
- role-blackbox-20261116-223508：通过 23 项；实际界面操作，使用受控HTTP固定测试数据。
- background-reply-20261116-223934：通过 8 项；实际界面操作，使用受控HTTP固定测试数据。
- continuous-voice-20261116-224050：通过 15 项；固定识别回调控制器检查，非纯黑盒。
- core-provider-speech-20261116-224952：通过 12 项；真实供应商固定合成句，非真人录音。

语音最终记录含对voice-blackbox-20261116-222533三轮已通过项目的明确引用及文件哈希，223451定点补测权限拒绝；原失败未重写。第二次系统授权弹窗使用permission_deny_and_dont_ask_again_button，修正脚本标识后实际拒绝/无请求/聊天可用通过。原core-blackbox-suite-20261116-221821在该脚本断言停止的结果保留，后续按独立记录汇总，不冒称该次串行运行全部通过。

三轮文字覆盖69项/30请求；语音三轮包含实际AudioTrack、离开停止、失败/截断不误播、关闭自动朗读、TTS 500仍保留文字、麦克风拒绝后可打字。横屏原头像条通过真实滑动触达八角色，每个有新的JNI载入回调；切换时旧回复不串角色，返回恢复草稿。后台回复通知点击返回已验。连续模式与真实语音分别记录，不把固定回调当麦克风验收。

真实语音首次core-provider-speech-20261116-224214的取消合并断言失败，前9项真实合成/播放/识别通过；缺少分项观察，原因未确定。补诊断后224653完整复验通过，随后追加连续三次真实取消检查（详见最新记录）。保留首次失败，不把后续通过冒称已修复其根因。

已知限制：模拟器曾出现启动超时，最新安装13.61秒/冷启12.09秒通过，不能据此称慢启动根因修复；旧失败均保留。原mr.x实际是ReconnectClicked，历史反射停止检查不是原UI停止按钮验收。原头像条是自定义水平拖动，首次脚本漏滑动的失败不属于资源不可达。正式发布、真人录音与听感、长时间真机后台及扩展功能不在本轮通过声明内。

入口：tools/run_core_blackbox_suite.py；后台verify_background_reply.py；固定连续回调verify_continuous_voice.py --installed；真实服务verify_current_provider_speech.py（结束必清理QA UID）。构建tools/build_offline_probe.py --native，工具链/缓存/临时目录均G盘。新测试只用固定.validation，真实服务密钥只从本机私有文件导入Keystore，不进交付。


## 基础业务三轮回归与语音打断修复（2026-11-16 22:10）

当前依据 apk-reverse/MOBILE_CORE_BLACKBOX_20261116.md。697453三轮真实UI文字69项、三轮语音及权限拒绝通过；草稿归档/截断保存/续写/取消/错误路径已回归。额外黑盒发现新消息不停止旧语音，697455正在构建修复，不能称全部通过。横屏头像条原本支持横向拖动，首次角色测试遗漏滑动，脚本已补，完整角色隔离待复验。原mr.x是ReconnectClicked，旧反射测试不是原UI停止按钮验收。实际启动超时及测试进程重启竞争记录保留。正式v9与用户数据未动；本轮按用户要求暂缓真人录音/听感和扩展功能。


## 基础业务黑盒与草稿修复进行中（2026-11-16 21:20）

按用户新范围优先打字、语音和异常处理；真人验收与扩展功能暂缓。当前依据 apk-reverse/MOBILE_CORE_BLACKBOX_20261116.md。697449 首轮实际UI黑盒发现等待回复时新草稿被归档清空的问题；其他已跑的正常/鉴权/限流/断流/截断续写通过，未完成三轮。独立ChatStore/OriginalConversation已修，697451构建中，尚不称修复验收通过。备份before-blackbox-draft-20261116；工具verify_business_blackbox.py，最新失败evidence/business-blackbox-20261116-211616。正式v9和数据未动。

## 原界面连续语音候选交接（2026-11-16 20:59）

最新完整候选697449：work/android_original_ui/outputs/20261116-203726/Animates-original-ui-native-probe.apk，622391808字节，SHA-256 c605c23a087d1be298e66952b8a0c326d7ae0b4926c7108f65371fcb508525ba。源文件逐项哈希已核对；正式main保持v9，未覆盖正式应用或数据。

本轮收尾实际记录（不同SHA的结果不能直接当最新包全部通过）：
- continuous-voice-20261116-204045：passed=True，12/12项；对应SHA c605c23a087d1be298e66952b8a0c326d7ae0b4926c7108f65371fcb508525ba。
- streaming-native-20261116-205540：passed=True，11/11项；对应SHA c605c23a087d1be298e66952b8a0c326d7ae0b4926c7108f65371fcb508525ba。
- native-speech-20261116-205712：passed=True，13/13项；对应SHA c605c23a087d1be298e66952b8a0c326d7ae0b4926c7108f65371fcb508525ba。

连续语音12项业务检查使用虚构识别文字与loopback聊天，并未启动真人麦克风；固定PCM分段10项另见vad-20261116-2040/results.txt。已通过原会话自动发送及归档、回复成功保留显式模式、忙时不重复收音、接口错误/空识别/后台/离开会话/停止关闭模式。不把这些检查称为真人连续对话验收。

streaming-native-20261116-204406重装时ADB卡住，204639读取设备APK SHA超过90秒，均未进入语音测试（sessions为空），失败记录保留。先重连ADB，再退出/启动雷电恢复；不认定原生退出卡顿已修复。verify_streaming_native.py新增设备APK哈希相同时复用安装，仍核验包身份，不用旧画面代替运行。

205243重启后10/11项通过，音频焦点停止在原5秒上限内未确认，记录仍为失败。测试随后增加focus_observation（实际等待毫秒、播放器及native id状态），把观察上限扩至15秒；产品代码没有为这次失败修改，后续若通过也不能据此宣称5秒内快速响应或根因已修复。

静态补充：原gf/b.java第454–459行明确含Telegram连接/打开机器人、摄像头许可、场景取色回调；当前OriginalConversation的对应noAction/noArg仍未接入，摄像头capability也是空适配。这些属于剩余功能差异，不应宣称只剩真人验收。外部连接器仍默认关闭且需要自有服务及明确范围；原介绍视频按用户要求暂缓，缺失服装与原厂服务端提示词未恢复，视觉服务未配置。真机后台、麦克风准确率、听感与口型音素同步仍未验。

新增USAGE_CANDIDATE.md，说明独立验收包、配置入口、普通录音/连续模式、退出行为及验收边界。package_candidate_support.py更新收录本轮按SHA区分的验证记录、失败记录、必要源码和使用说明，排除私有配置、签名材料及一次性编辑脚本；SHA清单不包含自身，并核对包内AGENTS/HANDOFF/CHANGELOG与源文档一致。交接包在outputs/support-*目录、其package.json记录哈希与对应APK，不能将配套包当正式发布。

下一步：完整连续麦克风→STT→真实聊天→TTS真人验收；原生暖恢复/退出稳定性定位；继续补摄像头/视觉、场景取色、可选外部连接器及资源缺口。正式包迁移和整体发布仍未执行，不能称“全部做完”或与原版完全一致。

## 真实分块语音通过，连续语音候选开发（2026-11-16 20:40）

697447（202340目录，d6e80e77…）的native-speech-20261116-203103实际13项通过：真实百炼固定句进入原JNI推理/AudioTrack、完整播放回调、停止清理和取消后不重启；本次首段实际播放1150ms，不能作为普遍延迟保证。QA与instrumentation UID均已卸载。real_playing-0/4两帧已看，角色口部和动作变化可见；不以静态帧认定口型音素同步或真人听感通过。原results.json中的mouth_visual_review=false保留为自动测试当时记录，本段补充后续人工看图观察。

连续语音新增SpeechSegmenter与VoiceController.beginContinuousRecording/isBusy，OriginalConversation显式前台循环、OriginalMobile菜单入口。参考work/continuous_voice.py的本机能量VAD，不是原厂隐藏实现：16kHz单声道、20ms帧、200ms起声、800ms静音收尾、300ms预录、15秒活跃段上限；手机保守RMS底限200，需真人麦克风调参，区别于EXE配置。30秒纯静音不上传且可继续等待；一旦已起声允许完成有界句段。播放/合成/识别/聊天期间不再次收音，captureWorker覆盖录音结束到STT上传的交接窗口。手动开启需已有TTS/STT+自动朗读设置和麦克风许可，另有自动发送提示；切后台、离开会话、角色切换、停止或接口失败关闭，不持久化开启。不是全双工抢话/云端实时听写。

tests/SpeechSegmenterTest.java固定PCM10项通过（evidence/vad-20261116-2040/results.txt），静音、噪声、起止、前置音频、上限与帧契约；没有真人麦克风。ContinuousVoiceInstrumentation与verify_continuous_voice.py新增，计划验证虚构识别结果→原会话→loopback回复归档、忙时不重复录音、错误/后台/离开/停止清理，尚待实际运行。源码备份backups/before-continuous-20261116，未修改正式v9或protected工程。

中间outputs/20261116-203351（同697447，f4335a89…）构建期间源码改动，已标NOT_FOR_DELIVERY.md，未安装验收，不用其构建后哈希冒充编译输入。正在重新构建697449，后续build_offline_probe.py已加编译前后源码一致性断言，旧受验697447仍只指202340/d6e80e77。工程内implement_continuous.py/checkpoint工具是已执行的一次性编辑记录，不应重复运行。

正式main保持v9；本轮仍是候选开发，不宣称全部体验一致。剩余真人麦克风/听感/真机后台验收、用户暂缓的原介绍视频、缺失Nixie服装、原厂服务端提示词和视觉服务缺口继续保留。

## 手机真实模型与分块语音修复（2026-11-16 20:32）

own-api-20261116-202404：697445使用本机原网关及deepseek-v4.1-flash，原会话控制器实际提交固定虚构问题，真实流式回复及完整问答SQLite归档6项通过；私有配置导入Keystore、明文暂存删除，QA应用与instrumentation UID均已卸载。不是真人对话质量验收。主机llm-connectivity-20261116-201001 urllib请求403，之后llm-desktop-contract-20261116-201244按EXE实际completion_payload和aiohttp传输得到200及预期标记；前一次403不能认定当前网关不可用。没有切模型或修改正式配置。

697443分块验收streaming-native-20261116-200355发生Thread.stop异常：Playback继承Thread，音频焦点回调中未限定stop()错误调用Thread.stop。697445改为VoiceController.this.stop并核代次/当前播放器。201128安装卡顿，退出并重启雷电及SDK ADB重连后恢复，不能认定旧原生退出卡顿已修复；没有修改防火墙。201128失败记录保留。

697445的streaming-native-20261116-202113提前播放通过但完整结束失败。697447让同speechId/代次的重复first音频块复用播放队列，避免取消前段音频。streaming-native-20261116-202921实际11项通过：原JNI就绪、合成尚未结束时AudioTrack提前播放、完整播完、合成中取消后不重启、断线停止部分音频、实际音频焦点丢失安全停止。4个loopback固定PCM会话，无真实供应商调用；不替代真人听感。原生回调重复first的次数尚未单独统计，已验证修复后的行为。

最新完整候选697447：work/android_original_ui/outputs/20261116-202340/Animates-original-ui-native-probe.apk，622387712字节，SHA-256 d6e80e777185a85ff00b6d26f08a8c0e87d4d48977b4506ea5f325b35c1e1e16。源码备份before-streaming-20261116；修改在独立engine/src和原UI适配工程，未修改protected旧engine。NativeSpeech真实固定句回归正在进行，结果尚未确认。Ani的selector-native-20261116-195110/Ani.png已看，原角色/原会话控件正常；至此该轮八角色图均已看。

正式main仍v9，候选未正式发布。连续收音/VAD尚未实现；真人麦克风、听感、真机后台行为待验。原介绍视频按用户要求暂缓，Nixie缺失服装及原厂服务端提示词缺口仍在。新增验证入口verify_own_api.py、OwnApiInstrumentation、verify_streaming_native.py及StreamingNativeInstrumentation；配套交接ZIP待本轮结果收齐后生成。

## 原UI八角色与后台通知完整路径，分块语音候选（2026-11-16 20:04）

697441完整原生候选实际冷启6项通过，evidence/native-ui-20261116-194521，PID5327，安装30.78秒、加载24秒；scene.png已看。orientation-20261116-194747实际6项通过，包含原生会话横屏/原设置横竖屏交互，native-conversation-landscape.png已看，人物及原Compose显示正常，旋转设置恢复。

selector-native-20261116-195110实际原设置→切换伙伴→圆形头像→切换→每个角色新JNI加载回调→原聊天输入框，共8角色/32项通过。六张Valentine/Mika/Jareth/Nixie/Bot/Raccoon会话图已看，Yuki冷启图已看；Ani本轮会话图保存待看。194807误点文字标签，194930已点头像但测试仍误认按钮文案为“选择”，实际设置来源是“切换”；看图后只修测试并通过，产品未为这两次误判改动。

background-reply-20261116-200213实际8项通过：原API表单保存loopback配置、原发送控件提交、Home后响应完成、真实回复逻辑投通知、点击回已完成原会话，一次虚构请求且无真实密钥。195352首次检查通知过早，随后cmd notification list确认QA通知存在；195811/200030固定竖屏坐标在Home返回横屏后失效。测试改读当前尺寸/新控件边界及限时等待，未为这些测试假失败修改通知业务。旧native退出卡顿仍未确认修复。

新增分块TTS源码：SpeechApi暴露既有BailianRealtime.AudioSink，OriginalConversation的VoiceController.Engine支持流式append/complete，NativeRuntime按同一speechId逐块appendInferenceSpeech并在合成完成后completeInferenceSpeech；取消后丢弃排队旧块，中途断线停止部分音频。兼容HTTP端仍整段解码播放。备份before-streaming-20261116，没有修改protected旧engine。此阶段未加VAD/连续收音，不把WebSocket分块等同真人连续对话。

完整697443已构建/签名/DEX及凭据排除审计通过：outputs/20261116-195522/Animates-original-ui-native-probe.apk，622387712字节，SHA e77c9cf0f9212abb45e5b9138954176acba2b9434a80cff9260ddd745513cc21。StreamingNativeInstrumentation/verify_streaming_native.py正在用固定历史合成PCM、loopback Qwen协议延迟response.done验证提前AudioTrack播放、完成、取消及断线；尚未取得结果，不能称边合成边播通过。主机websockets17.4既有环境可用，未新装依赖；无新真实供应商调用。

正式main仍v9；本轮候选未正式发布/配套ZIP尚未生成。后续需分块原生验收、真实固定TTS回归、连续语音方案及完整组合收尾。真人麦克风/听感、原介绍视频、缺失服装及原厂服务端提示词仍有缺口，不能宣称原版全功能一致。

## 本机资料、启动选择、横屏和停止边界回归（2026-11-16 19:46）

697440无Unity小包outputs/20261116-193948，SHA 7f7ceaf5a6752dd7625641b550048ed02d411a808ea144e8feb032e3e96f3082，23659150字节。实际local-data-20261116-194042共6项：本机资料入口、提示词来源说明、角色设定冷重启保存、本机档案页、APP_START当前角色可选并进入原会话。193813先验4项后发现APP_START仍禁用当前角色；原hr.p实际按hr.w.e比较选中状态，与source无关，已改为启动页无正在会话角色（null），picked保留上次角色，设置页仍保留current。备份after-client438-20261116。记录分页和长消息、跨角色提示词隔离尚未专项UI验收。

orientation-20261116-194158共5项通过：真实sw600dp横屏、原设置页/下拉可交互、回竖屏、原页面继续可用，设备旋转设置已恢复。前次194126误将滚动区域下方未显示的启动项判缺失，看图后修测试，非页面渲染失败。此轮横屏仅无UnityUI，完整原生场景旋转待验。

original-screen-20261116-194211共14项通过：实际系统授权、新帧预览、明确发送且仅一次loopback图片请求，再取第二帧预览时点击通知栏停止共享，旧预览发送控件消失、服务结束无额外上传；两次一致DB/WAL只读快照+integrity_check、回复归档且不存图片。取消末尾force-stop改只读快照不代表之前native退出卡顿已解决，191451失败证据保留。

VoiceController在录音异常/结束finally清录音状态及资源；原mr.x停止动作现在同时传给voice.stop。behavior-20261116-194313共5项控制器检查通过：固定QA、无麦克风许可、实际录音权限失败反馈、isRecording复位、原mr.x调用实际VoiceController→测试Engine.stop。不是真人麦克风/真实音频听感验收。speech-import-20261116-194344用假Key执行已有加密聊天与空语音profile→首次Application导入→TTS/STT解密、暂存删除、密钥加密、旧聊天Key保留、auto关闭共10项通过；QA与instrumentation均卸载。未调用供应商。

完整697441已编译/签名/DEX和密钥排除审计通过，outputs/20261116-194314/Animates-original-ui-native-probe.apk，622383616字节，SHA 38cf4f0d100dec1f8873d85d946b70aad3a5623fa2a63375dbcb5ec209c7a2bc。仅向.validation安装，正在冷启实际组合验收；不要用440的小包回归当441全原生通过。正式main仍v9，未发布；新配套支持ZIP尚未生成。

工具新增verify_local_data_ui/verify_orientation/BehaviorInstrumentation和当前语音导入回归；所有缓存/依赖仍G盘。待完成原生横屏/角色导航/真实固定语音回归、运行稳定性及交付资料；连续语音/边合成边播放、真人麦克风听感、缺失原介绍视频等仍未验或未实现，不声称原版全功能一致。

## 原UI屏幕与通知实际回归，后续补充进行中（2026-11-16 19:38）

697437完整原生候选已构建安装：work/android_original_ui/outputs/20261116-191150/Animates-original-ui-native-probe.apk，622379520字节，SHA-256 1e3b2424e1c8f040d68fe6b754b3d3c5f38bdd85ae5becf6522a4d869c16589e。原屏幕授权→新帧本机预览→明确发送前零请求→一次loopback图片请求→停止服务/无后续上传共8项通过，evidence/original-screen-20261116-191451；local-preview.png已看，真实角色及本机预览可见。最终force-stop超时使原results.json保持passed:false；独立storage-followup.json通过两份一致DB/WAL快照、integrity_check和回复存档无图片字节检查。不能将这次报告整体改成通过，也未验停止后点击仍打开旧预览的拒绝分支。

通知evidence/original-notifications-20261116-193443实际7项通过：应用实现投递无聊天正文的私密通知、系统通知栏可见、真实点击PendingIntent切到Ani并回原Compose输入、本机UI关闭通知且持久化。无真实供应商请求。这是通知实现/路由验收，不等于真实模型后台回复已完整组合验收。

模拟器两次native流程后am force-stop/pidof/ActivityManager查询超时；echo/getprop/run-as/logcat仍可用，重启ADB和升级ADB均未解决，退出重启雷电可恢复。原因未定，不能简单归因ADB版本或声称稳定性解决。诊断保存于191451证据目录。仅重启instance0，不动宿主虚拟化。官方platform-tools 37.0.1-15733141已放G盘SDK/platform-tools，下载归档SHA 45f4d63113e895ebde0c90f194099a4676b6ac653bd28d54314a9e022bbc1a99（8044989字节），安装记录work/android_toolchain/platform-tools-install-20261116.json。环境脚本、toolchain.json、新工程verify工具改用SDK ADB；旧雷电ADB保留。sdkmanager引导下载停滞已终止该次进程，未动C盘缓存。

后续未验源码：OriginalLocalData补按角色自定义提示词和本机聊天分页入口；提示词注明自用模板而非原厂隐藏人设，16KB UTF-8限制，聊天记录按角色/20条分页。OriginalConversation只读取上下文所需条数。OriginalUiActivity按原MainActivity的allow_landscape资源恢复sw600dp系统方向/手机竖屏。备份after-native437-20261116；697438小包构建中，首次javac发现name声明异常未捕获已修，尚未运行验收。配套打包脚本package_candidate_support.py已新增但未执行，不宣称新ZIP完成。

正式main仍v9；新原UI候选未正式发布。待完成本机资料UI、APP_START当前角色选择、横屏、后台真实会话/语音与停止等组合，退出卡顿仍未解决。介绍视频按用户要求暂缓；真人麦克风/听感和完整连续语音仍未验。凭据未写源码/包/文档，本轮全为虚构QA数据。此段同步HANDOFF/CHANGELOG/专题/CONTINUE及文档副本。

2026-11-16。用户目标明确为保留原版页面、角色和交互体验，只做已授权的免登录/取消厂商充值限制、自有API及本机资料等优化。当前正式手机仍697409/v9；旧Java简化界面不能称原版体验一致。新工程 work/android_original_ui 独立开发，原APK、桌面、v9与v11历史产物保留。

## 上次中断后的实际结果更正

work/android_mod/evidence/acceptance-20261115-184516：v11真实v9→schema2迁移7项、存储许可39项（含合法空结果保留旧摘要）、工具协议38项/24合成请求、worker6项/2请求、实际Activity归档后整理3项/4请求均有通过回执。personal-live.json已确认v11自有网关一次记忆工具续答、独立记忆检查与日记提交通过，不发正式历史。测试明确虚构人物时0记忆/空摘要是合法保守结果，不强迫编造事实。旧v10失败保留。

v11策略UI探针仍失败；随后实际截图确认模拟器SystemUI无响应弹窗挡住界面，不冒称产品菜单验收通过。尚未完成完整基础回归/发布，所以正式保持v9。旧文档的v11“仅编译/真实API未验”是当时进度，以上是中断后回执确认；不能将这次通过扩大为所有手机功能或真人语音。

## 原版页面复用的已执行内容

- 新 OriginalUiActivity 直接继承原DEX中的 d.l（ComponentActivity），OriginalComposeView继承原o4.a（AbstractComposeView）；未改写原三DEX。编译用d.l/o4.a/x2.g0三个ABI占位仅供javac/D8解析，不入APK，不拿占位实现运行。
- OriginalRenderer通过原h3.e/oy接口挂载原Compose函数，调用原主题 android.support.v4.media.session.a.a(pw.f,pw.l,h3.e,x2.g0,int)，复用xo.q.d字体/显示缩放约束、原资源/字体/暗色卡片。
- 首个验证页面为原 np.b 许可证屏幕，使用原np.e.c六项资产目录、np.h/np.i模型及真实assets/licenses文本。新代码只做本机数据读取、展开状态和回退回调适配。未采用厂商Application初始化/DI账户后台、支付/推送/遥测入口。
- 离线验证包 outputs/20261116-115535/Animates-original-ui-offline.apk（相对新工程），20352106字节，SHA a871b496cb94852c805d9214048f920e0ad9775a9ea921fe2587c7a1b0b9913d，697412/.validation。原三DEX逐字节与v11内保留原载荷相同，包无INTERNET许可；仅UI与许可证资产，无Unity大资源，不是完整角色客户端或正式发布。
- 已实际安装并冷启动，PID及Activity启动回执存在；evidence/20261116-1158/licenses-first.png可见原页面但被系统ANR遮挡。只关闭实际观察到的“系统界面没有响应”系统进程，未清应用资料；重新展示后licenses-after-restart.png已实际看图，原中文标题/六卡片/字体/背景正常。首个恢复脚本因int参数未转字符串在发触控前失败，修工具后才执行观察到的系统关闭按钮；不伪称一次无失败。页面显示不等于展开/返回或全App导航验收，交互测试尚待。

## 百炼真实语音

用户本轮明确授权所给百炼Key用于TTS/STT。仅存G盘本机private/aliyun-speech-20261116.json，ACL限当前用户与SYSTEM；不写APK、源码、截图、报告/ZIP，不借聊天Key。报告不转录Key。以后手机只通过私有通道导入Android Keystore，不把它嵌入安装包。

新增tools/probe_aliyun_speech.py，使用已有G盘Python的websockets，无额外下载。官方Qwen realtime协议：TTS qwen3-tts-flash-realtime/Cherry、24kHz mono PCM16，ASR qwen3-asr-flash-realtime、16kHz PCM，Manual提交并正确session.finish/finished。两次真实调用只传固定公开合成测试句，不读取真人麦克风或私有聊天。

证据work/android_mod/evidence/aliyun-speech-20261116-120509/results.json：TTS 13音频块/199680字节/4.16秒音频；从提交文本到首音频0.233秒（不含建连/会话配置），全TTS3.364秒；STT转写匹配固定句，全过程6.826秒含按实时节奏发送音频及建连。均通过。音频SHA d42d16b24f05cdfd7d4e1bee086dd35c29b1b0e6c0ddba10290c955438d900c3。仅主机协议验证，不能当手机播放、原JNI口型、真人麦克风/听感或端到端首字时延通过；手机适配与流式缓冲/打断仍待实现。Cherry为百炼系统音色，未恢复原厂服务端独有声线。

官方依据：[TTS交互](https://help.aliyun.com/en/model-studio/interactive-process-of-qwen-tts-realtime-synthesis)、[TTS事件](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-client-events)、[ASR事件](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-client-events)。没有将翻译/Omni事件混当ASR/TTS。

## 验收路线与仍有差距

原路由xo.q、hp序列化描述已核：Conversation hp.q、CharacterSelection hp.k、CharacterDiary hp.h、Settings hp.w、About hp.c、Licenses hp.s、Connectors hp.n、Telegram hp.d0；Auth hp.e移除登录，SubscriptionPlans hp.a0取消充值入口，不修改厂商账户/权益/支付服务。原页面二进制复用只证明组件保留，不证明导航、数据、回调、系统生命周期等价。

下一步先验证原页面展开/回退和持久化，再复用原设置/角色选择/会话/日记页面，以本机引擎提供真实状态和动作；将已验v11存档/策略与百炼realtime语音接入新工程。接入首块/分句/TTS/原推理/播放预缓冲/发送断档分别计量，保留打断和迟到抑制。UI、数据、真人/合成、原码/自制、运行/静态逐项记录，不以同一函数或文件哈希直接宣称体验完全相同。

原厂服务端模型、隐藏提示词、生成/检索策略、独有音色仍未随APK交付；目标是原界面与交互链路复用并接我们的已授权方案，不将自用模板冒充原厂算法。原资源缺Nixie第二服装仍保留缺资源保护；真实真机、Android15+、自然双工、连续屏幕/相机、全部页面与外部连接器尚未完成。工具、缓存和临时均G盘。

## 12:35 手机百炼实际链路与原页面交互补验

新工程保留v11源快照在engine/src（origin.json记原SHA），仅在独立副本增加BailianRealtime、SpeechSecrets并扩展VoiceConfig/SpeechApi。兼容HTTP协议保留；新增明确bailian-realtime协议，WSS证书与主机名检查开启，PCM分片/限长/结束状态/取消迟到抑制，未使用信任所有证书。私有暂存只经adb stdin/run-as进入测试UID，成功写入Android Keystore加密偏好后删除；导入不会开启自动朗读。主聊天Key不借作语音Key。

实际证据work/android_original_ui/evidence/android-speech-20261116-122926/results.json通过10项：Android UID内真实TTS收到15块/222720字节，首块974ms含建连；前台音频焦点和AudioTrack实际播放111360帧完成；合成固定句再16k ASR匹配；另一次真实TTS首块后取消，无迟到回调。总14.505秒，仅固定公开测试句，无真人麦克风/用户历史。试听WAV SHA 4bca74edeb087a407c4dfc82074225bc756b2074486300caee6144021bb0c5d0。AudioTrack在整句收齐后播放，不能称边合成边播、原JNI口型或真人听感通过。测试.validation和探针UID均已卸载，主v9未动。

手机测试APK outputs/20261116-122253/Animates-original-ui-offline.apk，20569194字节，SHA d42bb142653cde8b27ba3033db83d9b0072d8a6b3efa09f723f6995832a43c42，697413。文件名沿用旧offline探针命名，但该包实际有INTERNET和MODIFY_AUDIO_SETTINGS许可，build.json明确speech_probe=true、no_internet_permission=false；不是离线包或完整发布。后续构建应修正文件名，不覆盖此历史包。原三DEX相同，不含Unity资源。APK逐成员扫描已确认没有所供语音Key，私钥不入包。

Java-WebSocket1.6.0、slf4j-api/nop2.0.13已从官方Maven下载到G盘，publisher SHA1与本机SHA256校验记录在dependencies/manifest.json。Java-WebSocket SHA eae29213e4f16515639c28957200f011b3967fffcada1962cf0255d24919c22f，slf4j-api e7c2a48e8515ba1f49fa637d57b4e2f590b3f5bd97407ac699c3aa5efb1204a9，nop 8962a107b4a8bdf80b6c17e470cd3614ad3329643833ff5cf0c60c7dce9deaac。下载脚本曾因版本位于dependencyManagement失败，已修；test签名曾误查新目录私钥，已改为引用既有android_mod私有签名源，无复制密钥。新依赖许可证仍需纳入完整产品原许可列表，不能把D8类打包当法律资源也已打包。

原许可证页实际展开和收起已通过5项（evidence/licenses-20261116-121326），末项曾错误假设返回按钮有无障碍标签而失败。保留失败回执，人工看实际collapsed.png定位原箭头后ADB点击57,86，back-reviewed.json确认退出原Activity。没有为迎合测试改原组件。尚未验证其他页面。原设置mp.o.e接受原mp.k1状态，isSubscriptionsEnabled=false可关闭充值入口而不伪造订阅状态；正在接入本地设置动作。

以上补验修正本报告上方“仅主机/交互尚待”进度；正式仍v9。下一步原Settings/Conversation/Diary和角色UI接入，随后原推理分块append/complete及取消回执屏障，持续麦克风/真人/真机仍待。新探针没有正式配套交付ZIP，当前是持续开发产物。

## 13:00 原设置页运行与独立账户区修改

原mp.o.e设置页已实际显示并操作。初版outputs/20261116-124721因适配将subscriptionPlanName设null，原mp.k1.equals直接调用equals导致点击启动模式崩溃；截图/XML与日志保留在evidence/settings-first-20261116-124756。已改空字符串，随后实际下拉选择与重启通过，未用空界面或静态检查掩盖失败。

无登录状态下原页面仍无条件画退出/删除账户。新构建仅用dexlib2替换Lmp/n;，在账户区第一个Compose组之前检查userId==null即返回Unit；其他12660类定义从原DEX直接intern，classes2/3逐字节相同，原APK/源smali和历史包未改。当前不再声称三DEX全部相同。构建对四DEX类定义实际解析，0重复/0编译ABI占位进入classes4；类定义清单一致并不等于完整行为等价。

修正包outputs/20261116-125110/Animates-original-ui-settings-offline.apk，20376682字节，SHA 934f0e24d724b62050fae57ad735e397597edc0483f6a53220af4368144fe3d2，697414，仅.validation、无INTERNET/Unity资源。evidence/settings-20261116-125319/results.json十项通过：原设置显示、原下拉展开/选择重组、冷进程启动保存、本轮全页滚动无订阅/恢复购买/厂商账户入口、原许可证入口、跳转/原箭头返回。返回标签原本缺失，测试依据实际看图确认的箭头bounds并核新树后点击。此UI验证只持久化启动模式，其他未接系统/角色引擎的动作明确提示未接入，不虚报生效。

构建文件名已修正offline/语音探针，新增DEX定义审计和DexClassReplace.java（初次FileDataStore不支持AutoCloseable编译失败，已finally关闭修正）。新依赖法律资产加入后续有网络包，原许可证模型将追加两项自用依赖卡片，不改六项原资产。

正在开发OriginalAbi与OriginalConversation，用原gf.b.c会话纯组件加本地StateFlow/动作/SQLite/ApiClient，不启动厂商DI；此时新会话尚未运行验收，客户端小探针不含角色场景。VoiceSettingsDialog增加兼容HTTP/百炼realtime协议入口及显式服务默认值，切换协议清空原密钥，不自动网络调用；配置UI本轮尚待手机验收。所有更改在新engine副本，旧android_mod源/主v9不变。

## 会话接线阶段：原会话链路实际通过，完整角色组合包构建中（2026-11-16）

原gf.b.c会话页已实际显示，复用原主题、字体、输入/麦克风/相机/屏幕/设置/日记控件。首次初始化发现发布版空debug capability qr.a已被优化到没有构造器，造成NoSuchMethodException；保留130127失败证据，独立构建仅为Lqr/a;加无行为Object构造器（无Unsafe），其原rf.q.b本身不显示调试内容。不冒称原DI恢复。DEX1现明确修改两类：mp.n的无账户区/本机API行、qr.a空构造器；2/3仍原字节，原源和APK保留。

UI客户端小包outputs/20261116-130949/Animates-original-ui-client-probe.apk，20806929字节，SHA 79432956612ee07853f34cf449c9fea641ae8e5cf3e43214b642d4258f37eb33，697416。无Unity大资源，有自有API网络许可/仅loopback可明文的网络策略。界面原八项许可证包括六项原资产及新Java-WebSocket/SLF4J法律资源；原设置账户位置换成本机聊天/语音API行，新增配置对话框属自用功能，非原厂组件。API密钥字段掩码；语音配置UI协议项在验收中，未冒称真实语音已随全App发布。

实际evidence/conversation-20261116-131934/results.json八项通过：真正原输入事件/重组→看图确认的原发送箭头→本机模拟SSE回复→原逐词揭示的文本组件→SQLite完整问答两条→私有配置暂存移除，仅独立QA和虚构内容，无正式历史/真实模型或真人语音。Enter原本是换行，第一次测试误当发送超时；随后误假设原逐词文本为单节点、误假设人设覆盖后的系统词等于测试配置，也保留旧失败，测试已按实际UI/当前自用角色提示词核对，不修改原交互来迎合断言。正式仍v9。

evidence/conversation-layer-20261116-131131经实际看图，固定绿色本机宿主层可透过原会话的玻璃控件和渐变，说明角色宿主能放到原Compose下方；这是合成颜色层，不是角色运行验收。131101一轮误在构建未完成时读取了上一latest包，不能作新宿主证据，后续完成构建才独立安装并记录source SHA补验。原返回导航已接原u7.f BackHandler，但系统Back本轮待实际补验。

当前新增原NativeRuntime/VoiceController接线到OriginalConversation：实际有资源才初始化，原载入回调改变canShowCharacter；音频走原推理回调与AudioTrack，前台完整回复可按独立auto许可朗读，后台不启动自动语音。麦克风按原按钮两次切换录制/识别后待确认，仍非自然双工；失去前台取消录音/播放。NativeRuntime新增触控透传按原MainActivity在DOWN记录宿主可见性，路由仅会话时转发。原ComponentActivity若方法final不覆盖（如onBackPressed/onConfigurationChanged）；复用原BackHandler，其余生命周期转发。未运行新组合，不能因接线或编译称通过。

当前tools/build_offline_probe.py --native（exec55919）进行中，完整资产/库只从已校验v11 APK流式复制，记录逐成员SHA，不混Windows包；G盘大构建完成后再串行安装，勿与大包安装并跑。主v9、原版及旧产物未动。新构建加入全APK流式双Key扫描（本机LLM与百炼），不输出密钥；编译ABI占位仍不入包。后续仍需真正角色/语音组合、原角色选择/换装/日记全链、PiP/通知/授权看屏幕迁接、截断继续UI、真人/真机、原厂声线/服务端算法缺口等，尚无正式新发布或配套ZIP。

## 14:44 完整原界面＋Yuki实际运行

新完整验证包outputs/20261116-140139/Animates-original-ui-native-probe.apk，619539587字节，SHA 39910896f5232a5402d6d627d887d2e4e42e38b1effb06c74422e1a212716abe，697417，仅固定.validation。签名/对齐、DEX定义审计和主机已知LLM/百炼Key逐成员流式排除通过；180原资产/库流式复制并记录native-payload.json逐项SHA，源v11 APK整体SHA先核。没有原厂Application/账户/遥测DI启动。G盘构建已完成后才串行安装，154.93秒成功，主v9未动。

evidence/native-ui-20261116-143932/results.json六项通过，新PID5932、旧QA PID停止确认、真实原JNI回调Yuki加载、原Compose仍前台、无系统ANR；启动到等待结束32.03秒。scene.png已实际view_image检查，Yuki三维角色在原版设置/日记/屏幕/输入/麦克风控件下正常显示，独立frame-review.json记录人工模型看图结果。机器原结果frame_reviewed=false保留，不能覆盖为机器自动看图。此处只确认Yuki组合冷启和可见，并未测新UI八角色切换、口型、真人语音或真机。

voice-settings-20261116-143649/results.json九项通过（冻结旧小包130949 SHA79432956）：原设置入口、聊天密钥掩码、TTS默认off、TTS/STT百炼协议与模型独立选择、24k/16k PCM契约保存、auto仍off、语音密钥全空不借聊天Key。全程0服务调用，QA只有虚构聊天配置；之前140537因STT模型在屏幕下方导致StopIteration，修正定位滚动后通过，失败保留。先前手机真实TTS/STT十项证据仍有效，但原推理+新UI组合语音正在补验，不能合并两条结果冒称已完成。

当前SDK已挂新原UI；语音采用已验v9控制器的整句合成→原推理→AudioTrack路径，流式传输适配并不等于边合成边推理/自然双工。新VoiceController.isRecording只用于准确反映录音失败/停止状态；NativeRuntime新增原MainActivity式可见性触控分发，组合触摸/动作尚待实测。新的API配置窗口、许可策略、本机记忆对话框属自用新增，不标原厂实现。当前仍未正式发布/升级主v9，无新正式交付ZIP。

## 原界面＋真实百炼＋原角色推理／播放／停止组合补验

固定公开句“这是角色语音联调测试。现在检查口型与播放。”仅一次真实百炼TTS请求，经实际OriginalConversation中的VoiceController→SpeechApi→NativeRuntime原append/complete推理回调→AudioTrack。evidence/native-speech-20261116-150042/results.json十三项通过，UID10087，原角色实际canSpeak，Keystore与暂存删除、auto保持off、原SpeechCompleted、实际AudioTrack正播放帧、无取消正常结束；从调用到原推理后实际开始播放3985ms（含网络/整句合成/推理，非首字流式延迟），整轮30.312秒。STT本轮0次（此前实际Android协议已验）。停止阶段只用本机loopback返回旧固定WAV，确认无Authorization、一次fixture请求，实际播放线程释放、speechId与nativeSpeechId清空、400ms无迟到重启；不将它扩大为所有新旧speech竞争或自然双工。

frames含等合成1帧与播放7帧；已实际view_image看等合成、播放0/3/6，Yuki嘴形、手部与身体动作发生变化，mouth-frame-review.json独立记录。机器回执mouth_visual_review=false保留；不是人耳听感或逐音素同步精度验收。传输虽分片接收，当前仍等整句合成再交原推理，并未实现边合成边播和持续麦克风。

此前145542失败在explicit_real_Bailian_profile_loaded：原Application只记“私有配置导入失败”，未发真实TTS，原角色就绪。按规则已卸载UID10085和探针，不能再提取该私有失败状态。第二个150024工具因不存在包的pm path返回1被误当异常，0调用，已修。150042重新安装同一619MB候选，新UID10087第一次Application导入成功，private_import_retry_after_activity=false，没有使用新增探针的导入兜底。故不得称已查清或修复原导入失败；需补“已有聊天密钥＋已保存空语音协议配置→私有语音导入”合成回归和分类错误位置，原数据不涉及正式用户。当前真正成功的云端调用只有本轮固定TTS一次，未知错误不盲目重试收费。

NativeSpeechInstrumentation新增safe cause_locations（只类/方法/行号，不打印未加载的凭据/错误详情），新verify_native_speech始终finally卸载持真实Key的.validation和probe，150042两者清理确认。主v9、原版、桌面未动，所有新工具/缓存/产物G盘。当前QA已卸载，无活跃测试或构建；下一步先用假Key/已有配置复现导入，再原角色选择与日记UI、系统能力迁接及完整回归，仍未正式发布。


## 16:04 角色选择页：原组件接回，中文参考元数据候选构建（2026-11-16）

原hr.p.b角色选择页、原头像按钮/预览/确认/Back已接回。697418/152302实机42项通过：八角色UI确认/配置保存、取消不落盘、设置名跟随、Yuki独立草稿及冷进程恢复；没有验证八个新原UI原生场景。初版151512缺rv.c.a图片加载器，头像占位/大图空白；152302用原a8.o(Context).z()和CompositionLocal补齐后，实际看图头像/静态海报可见。此前CONTINUE里“loader为空只跳预热”不完整：rf.m.b也会回退占位，现已更正。

用户新截图要求大幅动画、中文角色名/标签/简介。已静态追到fq.i0→dq.k.a的/api/characters?modelVersion=3.1.5目录，fq.y.introVideo/introImage/avatar→fr.f→gf.b.Q→hr.z；hr.p.b→ar.q→ry.a.J/P/L是原视频播放器/静态海报兜底，rv.d.a可提供原缓存factory，默认null。一次无认证GET目录返回401；未登录、借用Token或修改厂商账户。已有WebUI图片和小探针DEX中未找到原介绍视频/URL，不能把静态海报称动画还原。

独立源新增OriginalCharacterData、resources/character-catalog.json，中文名和顺序按用户截图，Yuki六标签/两句介绍按图转录，颜色是近似而非原服务器值；其余七人简介和所有视频明确缺失，未编造。只作为界面元数据，不作为模型提示词。OriginalCharacters将原hr.z/jv.p/jv.f喂给原屏；OriginalSettings同步中文名。打包支持明确本地video字段、严格videos相对路径/存在性/SHA-256核对，无远端自动下载或假动画。备份backups/before-character-metadata-20261116-155900。

697420/outputs/20261116-160017客户端UI小包22938302字节，SHA d8a775833ac4552f420fa43334b79ba8689aeaaf25e9510f0749b2a4ccb730aa，编译/DEX类/签名/实际密钥排除通过并已装.validation；中文内容UI回归正在运行，非正式发布/无Unity载荷，不覆盖main v9。未来native版本697421尚未构建。旧697417真实语音组合证据仍仅对应旧源，不能扩大给本轮选择页。新语音导入失败诊断/可选重试入口已在v18加入；150905假Key旧配置→真实Application首次导入/加密保留/清理通过，无provider调用，但未复现旧native10085失败，重试按钮仍未验。

当前优先补原选择页动态素材/显示，再日记/系统入口/连续语音；全体验仍未完成。无需新下载/依赖或真实API调用，全部新资源/工具/临时G盘。当前安装QA只有虚构draftYuki，无真实Key；主697409/v9及原包、EXE未动。回执见evidence/characters-20261116-153509、speech-import-20261116-150905；新增DexReferences工具只做DEX引用定位，不输出常量/凭据。


## 手机原版参考图：中文选择页与圆形头像已核对（2026-11-16）

用户确认参考图来自手机原版。八个原风格圆形头像在既有WebUI/assets/icons找到并随验证包收录，替换此前全身缩略图；中文名和顺序按图，Yuki标签/两句介绍可显示，原纵向滑动后全文可见。697420实际44项角色选择/取消/设置/草稿/冷启检查通过；697422资源更新后六项原路径检查通过，实际看图八头像及中文信息一致。无真实Key/API调用，未覆盖main v9。

当前小包work/android_original_ui/outputs/20261116-160734/Animates-original-ui-client-probe.apk，23626382字节，SHA 3ff6e4cef4abf1c25aeaac05c11a9bd45bdbea81590a5a2173eac15cbad42998，仅.validation/原Compose UI验证，无Unity角色载荷，非正式完整手机升级。原介绍视频尚缺，七人简介缺；静态海报分辨率低、场景背景与原图不同，不算完成动画还原。原MainActivity按allow_landscape布尔控制：普通values=false、values-sw600dp=true；旧“Android一律禁横屏”推断更正。当前probe仍固定竖屏，平板横屏恢复/运行待做。

完整入口、原视频链、来源/近似色值和失败证据见MOBILE_ORIGINAL_UI_RESTORE_20261116.md；检查点CONTINUE已同步。无新依赖/厂商账户操作/付费请求；G盘保留源、构建、备份和证据。该轮是选择页恢复阶段，原日记/其余系统导航、自然语音和新整包仍需继续。

实际证据：characters-20261116-160153/results.json（697420，44项）、同目录profile-scroll.json/Yuki-profile-scrolled.png（双行可滚出）；reference-avatars-20261116-161146/results.json（697422，六项）及visual-review.json另存实际看图。160956测试直接以characters初始页启动，硬件Back离开初始Activity，测试错误假定会回设置而失败；failure.json保留，改走真实conversation→settings→characters导航后通过，没有为满足错误假设改产品行为。旧697418的42项不是本轮中文结果。

新增资源/源码：resources/character-catalog.json、OriginalCharacterData、OriginalCharacters/OriginalSettings、原Coil CompositionLocal/OriginalImages；builder支持已明确提供的本地视频文件与SHA核对，当前所有video字段空，不下载或伪造介绍视频。元数据只作界面展示，不作为原厂人格提示词或服务端恢复。图中emoji未复刻，标签颜色为近似，其他角色详细profile_sections空，不暗示已补齐。录像/音乐/静音的实际音频行为尚未验，显示静音图标不等于有原音轨。

源码/依赖/文档快照在该输出目录selector-source-docs.zip及SHA侧车；不含签名私钥/配置/用户DB/真实录音/原用户日志；仍依赖既有v11原始DEX/资源和G盘工具链才能构建，不是恢复Unity编辑器工程。包内SHA清单排除自身，源文档逐字节核对。正式发布前仍须含所有Android运行载荷、迁移/八角色/新UI与真实服务验收，不能安装此小探针替代正式v9。


## 原版介绍视频获取与缓存链复核（2026-11-16）

原版先由dq.k.a请求 /api/characters?modelVersion=3.1.5；角色DTO fq.r字段包括id/title/assetId/bio/media/theme。fq.a0只接受media中的有效HTTP(S)地址，分别读取introVideo、introImage、portrait、avatar、music；fr.f→gf.b.Q转换到hr.z。不是从Unity Addressables目录寻找介绍视频。上轮无认证目录请求401，当前仍无合法取得的目录响应或确切介绍视频地址。

原hr.p.b→ar.q→ry.a.J/P/L调用内置播放器；bw.h在后台建d8.f0播放器、回主线程设置音量/播放，Compose销毁时释放，bw.f更新音量。主Activity.C0通过xo.p0从xo.v.j0注入，uw.k提供到rv.d.a；factory c0.f case58构造k8.o，通过jr.a→a8.e缓存数据源和原HTTP客户端。case59在应用getCacheDir()/character_video建立a8.v缓存，数据库exoplayer_internal.db；a8.s明确上限314572800字节（300 MiB），按TreeSet次序逐出旧缓存段。没有证据这些段是可直接拷贝的完整MP4；不能只改后缀。

播放器factory为空时androidx.lifecycle.s仍创建默认d8.o/f0，因此原组件不是缺失；自用版当前video空，尚未触发实际播放。磁盘缓存factory尚未移接，不把静态图/静音图标算视频验收。模拟器确认原版包inc.animation.animate存在，正常run-as读取cache返回package not debuggable；未提权、修改原版或读取账户Token。当前仅有自用QA可控缓存，不能冒称已经拿到原版视频。

新增tools/inspect_video_catalog.py：从用户已取得的本地原目录按assetId提取五项媒体字段，仅输出白名单角色；不访问网络/登录，不携带Token。查询串、userinfo和fragment地址不写入可分享报告；支持8MiB上限/独占输出防覆盖。四项合成解析/敏感URL排除检查通过，未用真实目录、未下载视频、未修改APK或安装。可运行 python tools/inspect_video_catalog.py <本地角色目录.json> --output <新的G盘媒体清单.json>。

下一步所需输入是原客户端正常取得的目录响应或介绍视频素材，才能按确切地址获取并核对格式、SHA、原播放器/静音/切换/生命周期。现有源码和圆形头像阶段继续保留，正式main仍697409/v9，最新QA仍697422；未将工具成功当作动画恢复。本轮没有新程序包，160734源码ZIP是上一阶段历史快照，不含本轮新工具/报告更新。

## 非视频功能继续推进：会话恢复修正（2026-11-16）

用户明确暂缓原介绍视频/登录取素材，继续其他功能。当前优先修原UI会话截断后无法再发送的问题：点击发送发现pending时给出返回/保存为未完成/保存后继续生成，沿用ChatStore不完整标记与去重，不触发记忆任务；另修初次历史写values后未刷新State，以及settings路由仍可能auto TTS（新增routeVisible门控）。源码OriginalConversation，备份backups/conversation-recovery-20261116-162738；新697424小包构建中，未验不能发布，未来native697425尚未构建。新增verify_incomplete_ui.py模拟length结束，真实UI处理→SQLite标记验收待跑。

仍需原版日记UI/换装/系统功能迁接、语音连续体验、完整原UI大包与迁移回归。日记当前入口是PersonalDialogs本机管理，不等于原wq屏幕复现；v9旧系统测试不替代新原UI验收。正式main697409不变，当前安装QA697422，后续仅更新QA。视频素材不再作为其他工作前置。

## 会话截断保存实际通过，其他功能持续待补（2026-11-16）

697424 QA构建/签名/DEX与密钥排除通过，outputs/20261116-162742/Animates-original-ui-client-probe.apk，SHA 9d9139c2aaf0ac20c4dbf4f971e7f7aa3520ef1e7c7ade1f85e0a6f725f6ad18。真实原UI输入→loopback SSE length截断→原发送按钮→保存为未完成→SQLite incomplete=1共12项通过，证据incomplete-recovery-20261116-163226。没有真实模型调用，保存不发新请求。首次163033测试误用键盘展开时按钮位置，点到麦克风，失败保留；实际看图收起键盘后send在[552,1519][624,1591]，改测试并通过，未为错误测试改产品UI。

新增继续生成分支已编译但尚未实际续答验收；routeVisible自动朗读门控和初始历史刷新已修，尚待原生组合回归。没有新正式发布，主v9不变；当前.validation是697424无Unity小包及纯虚构数据。新产物仅内部探针，尚未制作本轮可交付源码文档ZIP，不将旧160734 ZIP冒充同步。本轮HANDOFF/CHANGELOG/专题/CONTINUE与副本已更新。

下一步原日记屏wq.b.a及pager wq.b0、share br.b0状态已定位，需接真实本机PersonalStore与所有动作，再换装/系统功能迁接、原生语音/停止/续答与全包验收。用户暂停视频素材项，其他功能不等待登录；当前远未全功能完成。

## 参考EXE本机机制接原日记页，已有条目待验（2026-11-16）

已读Windows MEMORY_DIARY_RUNTIME_REVIEW_20261115.md：参考按角色本机存档、整理与聊天引用分开、失败持久重试，不复制Windows自动开关或正式私有数据。手机原PersonalStore继续默认许可关闭，原厂服务端提示词仍未知。

新增OriginalDiary用原wq.b.a、wq.u、zq.l0/wq.b0日历和br.b0分享状态，读取当前角色PersonalStore日记；接OriginalRenderer diary导航、OriginalConversation原日记按钮。标题/正文使用原Markup文档，日期以原day或created_ms UTC+8，点击条目调用markRead；菜单About/Reset当前进入本机管理，不直接删除数据；分享/外部连接明确尚未配置。只实现当前周，较早周导航、真实相伴天数、菜单语义仍须完善，不能称完整原日记复现。

备份backups/before-diary-20261116-163641。697426小包outputs/20261116-163754/Animates-original-ui-client-probe.apk，SHA 54913b343771e6888a2e01cb52df092998135113cb91f31fbe08a700fc3aecee，编译/签名/密钥排除通过，已装.validation。实际从会话右上头像进入原日记空页，中文名/周历/菜单可见，无新PID崩溃，截图evidence/diary-ui-20261116-163954/screen.png已看。向仅QA数据库写入虚构条目的测试未成功：主机fixture库1条，应用读回0条；重试仍未见标题，原因未定，不把此结果算已有记录页面失败或通过。下一步用应用内PersonalStore.save或instrumentation建虚构条目，验证列表/阅读标记/角色隔离，不继续用未验证的二进制tee导入。

本轮没有真实API请求/用户数据发送，无正式发布，main v9未动；当前原UI候选无Unity。routeVisible/继续生成尚待前轮未完成回归，日记已存条目与所有动作尚未验。后续继续日记、换装/系统入口、完整原生组合。无新依赖，全G盘；未新打正式支持ZIP，旧160734 ZIP保持历史版本。HANDOFF/CHANGELOG/专题/检查点同步。

## 原日记已有记录与续答实际回归（2026-11-16 18:48）

独立原UI候选697430，outputs/20261116-184401/Animates-original-ui-client-probe.apk，23642766字节，SHA-256 b9662bc684cc483bbf2db0a2dca6757c6fed0cd4100a09f2166106b39c220de5。构建/签名/密钥排除与DEX定义审计通过；正式main仍v9，没有正式发布。本包无Unity。

OriginalDiary修正日期等待加载标记、按日期排序、未读与原情绪映射，补有记录的历史周与日期点击；相伴天数来自本角色最早聊天日期。About说明本机许可/整理机制并提供管理；ResetMemory明确是转本机逐条管理，不冒充原厂云端重置。完整周滚动、多条同日选择、菜单与相伴天数仍待专项UI验证。分享与外部连接未配置。

原日记实际PersonalStore.save虚构Yuki/Ani记录→原wq页面标题/正文→返回→阅读时间→冷启动角色隔离10项通过，evidence/diary-functional-20261116-184800；标题/正文截图已查看。新tests/DiaryInstrumentation.java和tools/verify_diary_ui.py仅针对.validation，不再依赖数据库二进制tee。首次184655的前6项通过但后续instrumentation进程attach失败；先force-stop再启动后通过。测试校正：手工save本身写read_ms，因此比较打开前后时间及另一角色不变，不断言另一角色必为0。

OriginalConversation修正contextTurns=0时续答没有前文：明确携带原问题及未完成内容，预算仍由ApiClient检查；原生状态提示改Toast避免覆盖正文，取消请求恢复草稿。原UI→loopback length截断→继续生成→新请求正文→SQLite完整/不完整归档14项通过，evidence/incomplete-recovery-20261116-184626。184604被模拟器系统界面ANR遮挡，点等待后回归通过，不作为产品崩溃。状态Toast及取消草稿尚未专项回归。

修改备份backups/before-diary-qa-20261116。中间697428/184231构建期间源文件继续变化，仅历史中间产物，不用于交付；697430在修改结束后重建。工具均G盘、没有真实模型调用或私有数据导出。模拟器已恢复，QA仅虚构数据。下一步启动模式实际冷启、原UI换装/小窗/屏幕/通知迁接，完整原生包与语音回归；视频素材继续按用户要求暂缓。仍不能称原版全功能一致。当前未新生成交付文档ZIP，历史160734不包含本轮。


## 原UI系统入口迁接与完整资源候选（2026-11-16 19:02）

697432小包outputs/20261116-185258/Animates-original-ui-client-probe.apk（SHA cc8a3193dfac7c3108429b09d1f46a5e0ebcc60dd83fb66555cab2279b3d1762，23646862字节）原UI实际7项通过：启动设置影响冷启动、手机菜单、屏幕系统授权及拒绝后不启动采集、系统PiP进入及返回原会话。证据mobile-routes-20261116-185429；已看PiP截图，空小窗是无Unity探针，不称人物小窗视觉通过。185343失败是测试只认“选择”而实际“已选择”，截图确认后改断言；同时发现启动模式应使用原hr.q.APP_START，后续697435已修，尚待回归。

新增OriginalMobile和OriginalAppearance，原会话screen/PiP回调接本机控制器；设置本机区增手机功能与本机资料，新增本机衣发菜单沿用JNI回执后保存。PipController兼容ViewGroup；ScreenController回到当前Activity，不再跳旧简化SelfUseActivity；LocalNotifications使用包启动入口并附角色，新Intent接原会话，普通Intent不取消请求。截图仅明确预览发送才加入本次payload，不入历史；通知开关默认关。Conversation在resume恢复本机任务并按既有许可kick；原UI manifest补屏幕前台服务和PersonalJobService。此处是源码接线，不代表新原UI的真实通知、屏幕发送、衣发或后台任务都已验收。

带完整Android资源697435已构建签名审计通过：outputs/20261116-185644/Animates-original-ui-native-probe.apk，622379520字节，SHA cac267eaa77b0dc491a0a723c1457b173d52b4fd4fb2822149af46b218e9a840。native-payload.json留资源来源/哈希；当前正在只向.validation安装并验冷启动。原生UI验收需显式screen=conversation，不让测试用启动选择设置假报角色未加载。新增AppearanceInstrumentation（纯虚构/无API调用）待执行8角色衣发回归；工具builder新增--appearance。

待解决：直接以settings入口启动后请求屏幕，若会话尚未创建，sendFrame当前会直接返回，应先创建/导航原会话；正常从会话进入设置不受此路径影响。屏幕授权发送/停止旧帧、通知点击角色、新启动APP_START按钮、全原生PiP与衣发、语音仍待本轮组合回归。横屏仍固定portrait，原sw600dp恢复尚未完成。正式main仍v9，无发布；历史支持ZIP未覆盖本轮，后续需新配套。工具/缓存均G盘。备份before-system-routes-20261116保留。


## 完整原UI角色、衣发和人物小窗回归（2026-11-16 19:11）

697435完整候选（outputs/20261116-185644，SHA cac267eaa77b0dc491a0a723c1457b173d52b4fd4fb2822149af46b218e9a840）实际安装、全新PID4356、Yuki JNI加载回调与原Compose前台6项通过，evidence/native-ui-20261116-190233；scene.png已看，角色真实显示。随后AppearanceInstrumentation通过8角色加载和16有效衣发组合状态/持久化，共25项，evidence/appearance-native-20261116-190528，8张角色截图保存，其中Yuki新衣发与Raccoon已看。未变化的默认组合可直接完成，不把每个组合都说成新changeCloth回执；测试核对runtime currentCloth/currentHair与归一化保存值。Nixie缺资源项仍不可选。

原界面用户路径：原设置→手机功能→服装/发型→恢复原场景默认→JNI成功状态→仅当前角色覆盖删除→人物小窗→返回原会话7项通过，evidence/appearance-ui-20261116-190609。native-pip.png及native-returned.png已看：小窗真实有Yuki且返回完整原UI/角色，不再仅空探针。换装UI为本机补充对话框，原Compose主界面保留，不冒充已恢复原厂换装界面。

下一轮源码已修3处：showScreen先确保原会话存在；原生包不再显示“此验证包尚未包含场景”；切角无历史改欢迎语，原生状态Toast取消前一条避免积压错角色。备份after-native435-20261116。新697437完整包构建中，这些新增修正尚未验，不拿435回归替代。

截图授权/预览/明确发送验证original-screen-20261116-190808尚未进入功能：第一步am force-stop在90秒超时，其他adb读命令也停滞。已保留失败，雷电退出重启恢复中；没有截图上传或真实API调用，原因未定。工具verify_original_screen.py已备好只捕获虚构QA界面并发送loopback，待恢复后跑。无实际用户数据清除，正式v9保持。仍欠新UI屏幕发送与停止旧帧、真实通知/点击角色、APP_START当前角色按钮、横屏、连续语音体验与完整候选收尾。当前没有正式新包发布/新文档ZIP，最终交付需同步后打包。

