# Animates 项目更新记录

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

## 完整原UI角色、衣发和人物小窗回归（2026-11-16 19:11）

697435完整候选（outputs/20261116-185644，SHA cac267eaa77b0dc491a0a723c1457b173d52b4fd4fb2822149af46b218e9a840）实际安装、全新PID4356、Yuki JNI加载回调与原Compose前台6项通过，evidence/native-ui-20261116-190233；scene.png已看，角色真实显示。随后AppearanceInstrumentation通过8角色加载和16有效衣发组合状态/持久化，共25项，evidence/appearance-native-20261116-190528，8张角色截图保存，其中Yuki新衣发与Raccoon已看。未变化的默认组合可直接完成，不把每个组合都说成新changeCloth回执；测试核对runtime currentCloth/currentHair与归一化保存值。Nixie缺资源项仍不可选。

原界面用户路径：原设置→手机功能→服装/发型→恢复原场景默认→JNI成功状态→仅当前角色覆盖删除→人物小窗→返回原会话7项通过，evidence/appearance-ui-20261116-190609。native-pip.png及native-returned.png已看：小窗真实有Yuki且返回完整原UI/角色，不再仅空探针。换装UI为本机补充对话框，原Compose主界面保留，不冒充已恢复原厂换装界面。

下一轮源码已修3处：showScreen先确保原会话存在；原生包不再显示“此验证包尚未包含场景”；切角无历史改欢迎语，原生状态Toast取消前一条避免积压错角色。备份after-native435-20261116。新697437完整包构建中，这些新增修正尚未验，不拿435回归替代。

截图授权/预览/明确发送验证original-screen-20261116-190808尚未进入功能：第一步am force-stop在90秒超时，其他adb读命令也停滞。已保留失败，雷电退出重启恢复中；没有截图上传或真实API调用，原因未定。工具verify_original_screen.py已备好只捕获虚构QA界面并发送loopback，待恢复后跑。无实际用户数据清除，正式v9保持。仍欠新UI屏幕发送与停止旧帧、真实通知/点击角色、APP_START当前角色按钮、横屏、连续语音体验与完整候选收尾。当前没有正式新包发布/新文档ZIP，最终交付需同步后打包。


## 原UI系统入口迁接与完整资源候选（2026-11-16 19:02）

697432小包outputs/20261116-185258/Animates-original-ui-client-probe.apk（SHA cc8a3193dfac7c3108429b09d1f46a5e0ebcc60dd83fb66555cab2279b3d1762，23646862字节）原UI实际7项通过：启动设置影响冷启动、手机菜单、屏幕系统授权及拒绝后不启动采集、系统PiP进入及返回原会话。证据mobile-routes-20261116-185429；已看PiP截图，空小窗是无Unity探针，不称人物小窗视觉通过。185343失败是测试只认“选择”而实际“已选择”，截图确认后改断言；同时发现启动模式应使用原hr.q.APP_START，后续697435已修，尚待回归。

新增OriginalMobile和OriginalAppearance，原会话screen/PiP回调接本机控制器；设置本机区增手机功能与本机资料，新增本机衣发菜单沿用JNI回执后保存。PipController兼容ViewGroup；ScreenController回到当前Activity，不再跳旧简化SelfUseActivity；LocalNotifications使用包启动入口并附角色，新Intent接原会话，普通Intent不取消请求。截图仅明确预览发送才加入本次payload，不入历史；通知开关默认关。Conversation在resume恢复本机任务并按既有许可kick；原UI manifest补屏幕前台服务和PersonalJobService。此处是源码接线，不代表新原UI的真实通知、屏幕发送、衣发或后台任务都已验收。

带完整Android资源697435已构建签名审计通过：outputs/20261116-185644/Animates-original-ui-native-probe.apk，622379520字节，SHA cac267eaa77b0dc491a0a723c1457b173d52b4fd4fb2822149af46b218e9a840。native-payload.json留资源来源/哈希；当前正在只向.validation安装并验冷启动。原生UI验收需显式screen=conversation，不让测试用启动选择设置假报角色未加载。新增AppearanceInstrumentation（纯虚构/无API调用）待执行8角色衣发回归；工具builder新增--appearance。

待解决：直接以settings入口启动后请求屏幕，若会话尚未创建，sendFrame当前会直接返回，应先创建/导航原会话；正常从会话进入设置不受此路径影响。屏幕授权发送/停止旧帧、通知点击角色、新启动APP_START按钮、全原生PiP与衣发、语音仍待本轮组合回归。横屏仍固定portrait，原sw600dp恢复尚未完成。正式main仍v9，无发布；历史支持ZIP未覆盖本轮，后续需新配套。工具/缓存均G盘。备份before-system-routes-20261116保留。


## 原日记已有记录与续答实际回归（2026-11-16 18:48）

独立原UI候选697430，outputs/20261116-184401/Animates-original-ui-client-probe.apk，23642766字节，SHA-256 b9662bc684cc483bbf2db0a2dca6757c6fed0cd4100a09f2166106b39c220de5。构建/签名/密钥排除与DEX定义审计通过；正式main仍v9，没有正式发布。本包无Unity。

OriginalDiary修正日期等待加载标记、按日期排序、未读与原情绪映射，补有记录的历史周与日期点击；相伴天数来自本角色最早聊天日期。About说明本机许可/整理机制并提供管理；ResetMemory明确是转本机逐条管理，不冒充原厂云端重置。完整周滚动、多条同日选择、菜单与相伴天数仍待专项UI验证。分享与外部连接未配置。

原日记实际PersonalStore.save虚构Yuki/Ani记录→原wq页面标题/正文→返回→阅读时间→冷启动角色隔离10项通过，evidence/diary-functional-20261116-184800；标题/正文截图已查看。新tests/DiaryInstrumentation.java和tools/verify_diary_ui.py仅针对.validation，不再依赖数据库二进制tee。首次184655的前6项通过但后续instrumentation进程attach失败；先force-stop再启动后通过。测试校正：手工save本身写read_ms，因此比较打开前后时间及另一角色不变，不断言另一角色必为0。

OriginalConversation修正contextTurns=0时续答没有前文：明确携带原问题及未完成内容，预算仍由ApiClient检查；原生状态提示改Toast避免覆盖正文，取消请求恢复草稿。原UI→loopback length截断→继续生成→新请求正文→SQLite完整/不完整归档14项通过，evidence/incomplete-recovery-20261116-184626。184604被模拟器系统界面ANR遮挡，点等待后回归通过，不作为产品崩溃。状态Toast及取消草稿尚未专项回归。

修改备份backups/before-diary-qa-20261116。中间697428/184231构建期间源文件继续变化，仅历史中间产物，不用于交付；697430在修改结束后重建。工具均G盘、没有真实模型调用或私有数据导出。模拟器已恢复，QA仅虚构数据。下一步启动模式实际冷启、原UI换装/小窗/屏幕/通知迁接，完整原生包与语音回归；视频素材继续按用户要求暂缓。仍不能称原版全功能一致。当前未新生成交付文档ZIP，历史160734不包含本轮。


## 参考EXE本机机制接原日记页，已有条目待验（2026-11-16）

已读Windows MEMORY_DIARY_RUNTIME_REVIEW_20261115.md：参考按角色本机存档、整理与聊天引用分开、失败持久重试，不复制Windows自动开关或正式私有数据。手机原PersonalStore继续默认许可关闭，原厂服务端提示词仍未知。

新增OriginalDiary用原wq.b.a、wq.u、zq.l0/wq.b0日历和br.b0分享状态，读取当前角色PersonalStore日记；接OriginalRenderer diary导航、OriginalConversation原日记按钮。标题/正文使用原Markup文档，日期以原day或created_ms UTC+8，点击条目调用markRead；菜单About/Reset当前进入本机管理，不直接删除数据；分享/外部连接明确尚未配置。只实现当前周，较早周导航、真实相伴天数、菜单语义仍须完善，不能称完整原日记复现。

备份backups/before-diary-20261116-163641。697426小包outputs/20261116-163754/Animates-original-ui-client-probe.apk，SHA 54913b343771e6888a2e01cb52df092998135113cb91f31fbe08a700fc3aecee，编译/签名/密钥排除通过，已装.validation。实际从会话右上头像进入原日记空页，中文名/周历/菜单可见，无新PID崩溃，截图evidence/diary-ui-20261116-163954/screen.png已看。向仅QA数据库写入虚构条目的测试未成功：主机fixture库1条，应用读回0条；重试仍未见标题，原因未定，不把此结果算已有记录页面失败或通过。下一步用应用内PersonalStore.save或instrumentation建虚构条目，验证列表/阅读标记/角色隔离，不继续用未验证的二进制tee导入。

本轮没有真实API请求/用户数据发送，无正式发布，main v9未动；当前原UI候选无Unity。routeVisible/继续生成尚待前轮未完成回归，日记已存条目与所有动作尚未验。后续继续日记、换装/系统入口、完整原生组合。无新依赖，全G盘；未新打正式支持ZIP，旧160734 ZIP保持历史版本。HANDOFF/CHANGELOG/专题/检查点同步。


## 会话截断保存实际通过，其他功能持续待补（2026-11-16）

697424 QA构建/签名/DEX与密钥排除通过，outputs/20261116-162742/Animates-original-ui-client-probe.apk，SHA 9d9139c2aaf0ac20c4dbf4f971e7f7aa3520ef1e7c7ade1f85e0a6f725f6ad18。真实原UI输入→loopback SSE length截断→原发送按钮→保存为未完成→SQLite incomplete=1共12项通过，证据incomplete-recovery-20261116-163226。没有真实模型调用，保存不发新请求。首次163033测试误用键盘展开时按钮位置，点到麦克风，失败保留；实际看图收起键盘后send在[552,1519][624,1591]，改测试并通过，未为错误测试改产品UI。

新增继续生成分支已编译但尚未实际续答验收；routeVisible自动朗读门控和初始历史刷新已修，尚待原生组合回归。没有新正式发布，主v9不变；当前.validation是697424无Unity小包及纯虚构数据。新产物仅内部探针，尚未制作本轮可交付源码文档ZIP，不将旧160734 ZIP冒充同步。本轮HANDOFF/CHANGELOG/专题/CONTINUE与副本已更新。

下一步原日记屏wq.b.a及pager wq.b0、share br.b0状态已定位，需接真实本机PersonalStore与所有动作，再换装/系统功能迁接、原生语音/停止/续答与全包验收。用户暂停视频素材项，其他功能不等待登录；当前远未全功能完成。


## 非视频功能继续推进：会话恢复修正（2026-11-16）

用户明确暂缓原介绍视频/登录取素材，继续其他功能。当前优先修原UI会话截断后无法再发送的问题：点击发送发现pending时给出返回/保存为未完成/保存后继续生成，沿用ChatStore不完整标记与去重，不触发记忆任务；另修初次历史写values后未刷新State，以及settings路由仍可能auto TTS（新增routeVisible门控）。源码OriginalConversation，备份backups/conversation-recovery-20261116-162738；新697424小包构建中，未验不能发布，未来native697425尚未构建。新增verify_incomplete_ui.py模拟length结束，真实UI处理→SQLite标记验收待跑。

仍需原版日记UI/换装/系统功能迁接、语音连续体验、完整原UI大包与迁移回归。日记当前入口是PersonalDialogs本机管理，不等于原wq屏幕复现；v9旧系统测试不替代新原UI验收。正式main697409不变，当前安装QA697422，后续仅更新QA。视频素材不再作为其他工作前置。


## 原版介绍视频获取与缓存链复核（2026-11-16）

原版先由dq.k.a请求 /api/characters?modelVersion=3.1.5；角色DTO fq.r字段包括id/title/assetId/bio/media/theme。fq.a0只接受media中的有效HTTP(S)地址，分别读取introVideo、introImage、portrait、avatar、music；fr.f→gf.b.Q转换到hr.z。不是从Unity Addressables目录寻找介绍视频。上轮无认证目录请求401，当前仍无合法取得的目录响应或确切介绍视频地址。

原hr.p.b→ar.q→ry.a.J/P/L调用内置播放器；bw.h在后台建d8.f0播放器、回主线程设置音量/播放，Compose销毁时释放，bw.f更新音量。主Activity.C0通过xo.p0从xo.v.j0注入，uw.k提供到rv.d.a；factory c0.f case58构造k8.o，通过jr.a→a8.e缓存数据源和原HTTP客户端。case59在应用getCacheDir()/character_video建立a8.v缓存，数据库exoplayer_internal.db；a8.s明确上限314572800字节（300 MiB），按TreeSet次序逐出旧缓存段。没有证据这些段是可直接拷贝的完整MP4；不能只改后缀。

播放器factory为空时androidx.lifecycle.s仍创建默认d8.o/f0，因此原组件不是缺失；自用版当前video空，尚未触发实际播放。磁盘缓存factory尚未移接，不把静态图/静音图标算视频验收。模拟器确认原版包inc.animation.animate存在，正常run-as读取cache返回package not debuggable；未提权、修改原版或读取账户Token。当前仅有自用QA可控缓存，不能冒称已经拿到原版视频。

新增tools/inspect_video_catalog.py：从用户已取得的本地原目录按assetId提取五项媒体字段，仅输出白名单角色；不访问网络/登录，不携带Token。查询串、userinfo和fragment地址不写入可分享报告；支持8MiB上限/独占输出防覆盖。四项合成解析/敏感URL排除检查通过，未用真实目录、未下载视频、未修改APK或安装。可运行 python tools/inspect_video_catalog.py <本地角色目录.json> --output <新的G盘媒体清单.json>。

下一步所需输入是原客户端正常取得的目录响应或介绍视频素材，才能按确切地址获取并核对格式、SHA、原播放器/静音/切换/生命周期。现有源码和圆形头像阶段继续保留，正式main仍697409/v9，最新QA仍697422；未将工具成功当作动画恢复。本轮没有新程序包，160734源码ZIP是上一阶段历史快照，不含本轮新工具/报告更新。


## 手机原版参考图：中文选择页与圆形头像已核对（2026-11-16）

用户确认参考图来自手机原版。八个原风格圆形头像在既有WebUI/assets/icons找到并随验证包收录，替换此前全身缩略图；中文名和顺序按图，Yuki标签/两句介绍可显示，原纵向滑动后全文可见。697420实际44项角色选择/取消/设置/草稿/冷启检查通过；697422资源更新后六项原路径检查通过，实际看图八头像及中文信息一致。无真实Key/API调用，未覆盖main v9。

当前小包work/android_original_ui/outputs/20261116-160734/Animates-original-ui-client-probe.apk，23626382字节，SHA 3ff6e4cef4abf1c25aeaac05c11a9bd45bdbea81590a5a2173eac15cbad42998，仅.validation/原Compose UI验证，无Unity角色载荷，非正式完整手机升级。原介绍视频尚缺，七人简介缺；静态海报分辨率低、场景背景与原图不同，不算完成动画还原。原MainActivity按allow_landscape布尔控制：普通values=false、values-sw600dp=true；旧“Android一律禁横屏”推断更正。当前probe仍固定竖屏，平板横屏恢复/运行待做。

完整入口、原视频链、来源/近似色值和失败证据见MOBILE_ORIGINAL_UI_RESTORE_20261116.md；检查点CONTINUE已同步。无新依赖/厂商账户操作/付费请求；G盘保留源、构建、备份和证据。该轮是选择页恢复阶段，原日记/其余系统导航、自然语音和新整包仍需继续。


## 16:04 手机版选择页补中文参考数据，原动画仍缺素材（2026-11-16）

原角色选择UI的八角色预览/确认/取消、设置与草稿持久化已通过；初版图片占位由原Coil CompositionLocal修复，当前仍静态海报，不能称动画恢复。按用户原版截图补中文名/顺序及Yuki标签简介；原视频代码已定位，但介绍目录无认证GET401，本地未找到视频/确切地址，未借Token/账户。697420小包160017 SHA d8a77583…已构建安装.validation，中文UI回归进行中，无Unity/无真实Key，不发布或覆盖main v9。新源、假Key导入回归和限制见MOBILE_ORIGINAL_UI_RESTORE_20261116.md；后续先动态选择页再日记，不能以小包编译代替完整验收。


## 当前Windows：麦克风默认跟随角色，并支持拖动固定（2026-11-16）

当前依据：[麦克风位置修正](reverse/00-report/MIC_BADGE_PLACEMENT_20261116.md)，接续上轮语音UI报告。修复小图标未接拖动事件、每帧被拉回的问题。默认贴角色旁边并跟随；按住左键移动超过5像素复用原window-drag，拖动后固定并在本机保存自选位置。普通点击展开，拖动不误展开；展开再收起回到自选位置，工作区限制避免越界。

PS5构建、JS语法、16项合成DOM、15动作及3取消契约通过；12项真实原生窗口/合成活动检查通过，新增完成位移接受、不回弹及折叠回原位三项。当前DPI2图标128×128物理像素，测试位置移动并恢复，未写测试偏好/启麦克风/调用模型。实际鼠标手感、跨DPI和拖动后重启恢复待人工确认，不以探针代替。

已重启并确认boot/本地WebSocket，日志client-20261116-154201.log。当前辅助DLL645f6c6a…，输入JS缓存3bbced169baa；Assembly-CSharp不变。备份work/mic-drag-backup-20261116-153706，源码/测试/恢复和完整哈希见专题；启动work/start_mod.ps1。用户选择保持DeepSeek，本轮无推理恢复新证据，不改API/Key/系统网络或Android，无新依赖/下载。根文档、专题、功能清单和副本docs同步；outputs/20261116/mic-drag为带文档/验证的增量包，不是完整安装器。

## 百炼→原角色推理→实际播放／停止组合十三项通过（2026-11-16）

独立697417 QA使用固定公开句一次真实TTS，实际原JNI完成及AudioTrack播放结束、loopback固定WAV停止链通过；3985ms含整句合成/原推理后开播。已看帧序列确认口型及手/身动作变化，未做人耳/真人麦克风/逐音素或双工验收。UID10087/probe已卸载，主v9未动。145542曾旧配置导入失败且未调用云TTS，fresh UID成功未用retry，根因仍需假Key迁移回归，未宣称已修。专题与检查点已同步；当前没有正式新发布。


## 当前Windows：语音小图标与日记窗口已更新；聊天网关仍失败（2026-11-16）

当前依据：[实时语音动作与窗口报告](reverse/00-report/CONTINUOUS_VOICE_UI_20261116.md)。连续语音禁用phone/typing兜底，有原倾听状态则复用，否则自然待机加一次短暂原疑问粒子提示。按用户新反馈，“正在听/听到”彻底折叠成可展开的麦克风图标，草稿保留；模型错误优先显示。名字入口原日记支持收起后恢复、最大化/还原，收起是隐藏原窗口。

PS5编译、15项动作契约、3项取消契约、12项新DOM及6项既有DOM通过；9项真实原生窗口/合成活动探针通过，Ani未启手机，图标96×96/展开720×144物理像素，6次切换横向偏差0，日记最大化/还原和隐藏重开通过。不是真人连续对话或全部角色视觉验收；用户确认不再拿手机，最终图标/日记人工效果仍待确认。

无回复尚未恢复：最终识别观察到331ms成功，但原DeepSeek实际原生短测试5157ms连接失败；独立POST5219ms连接重置。模型目录曾200不能证明推理恢复。用户明确选择保持DeepSeek等待网关恢复，聊天地址/模型/Key和语音配置未改；未切百炼或改系统网络。当前功能清单已更正旧“聊天通过”结论。下一步网关恢复后复核正文→TTS→原客户端；不以目录200或UI通过代替。

入口work/native-settings的LocalActivity/LocalRuntime/LocalWindowActions、local-input/local-diary及原页面引用；备份work/voice-ui-backup-20261116-130304。辅助DLL20e5b57c…，Assembly-CSharp仍18bb1e2b…；启动work/start_mod.ps1，原日志client-20261116-134238.log。无新依赖/资源/Android修改。专题列完整哈希、失败证据、构建/恢复和验证边界；outputs/20261116/voice-ui下为带一致文档/校验的增量包，不是完整安装器，不含配置/Key/DB/原始对话。

## 完整原界面＋Yuki实际冷启动通过（2026-11-16）

697417原UI完整验证包（仅.validation）SHA39910896f5232a5402d6d627d887d2e4e42e38b1effb06c74422e1a212716abe，619539587字节；源资产/库180项与双Key排除、签名/DEX检查通过。实际串行安装154.93秒，PID5932有原JNI Yuki加载回调；scene.png已实际看图，角色在原Compose会话控件下显示。九项独立语音协议配置UI也通过，无服务调用。新组合口型/AudioTrack、八角色新UI导航与其余完整链路仍待，主v9不变，无正式新发布。实际证据、失败与下一步已同步MOBILE_ORIGINAL_UI_RESTORE_20261116.md及新工程CONTINUE。


## 原会话输入／发送／存档阶段八项实际通过（2026-11-16）

独立697416小包用原gf.b.c会话页、原逐词字幕和输入按钮，经真实UI事件与本机模拟SSE完成八项，SQLite两条完整归档，无正式历史/真实模型。原debug占位qr.a缺构造器已在独立DEX补空构造，现DEX1改mp.n/qr.a两类；原2/3相同。包130949 SHA79432956612ee07853f34cf449c9fea641ae8e5cf3e43214b642d4258f37eb33，尚无Unity。原UI下宿主颜色层已实际透出。完整--native组合构建中（exec55919），NativeRuntime/VoiceController新接线未运行验收，勿并发大包安装；正式仍v9。专题MOBILE_ORIGINAL_UI_RESTORE_20261116.md及新工程检查点已同步，仍属持续开发，未正式交付新包。


## 13:00 原版设置页十项实际交互通过（2026-11-16）

原mp.o.e设置页在独立无网络QA中完成下拉/持久化/全页入口与许可证往返十项；首次空字段崩溃已修，失败证据保留。无登录账户区只替换原Lmp/n;添加null userId早退，DEX1已变、2/3相同，新增类无重复/ABI占位。包125110/697414 SHA 934f0e24d724b62050fae57ad735e397597edc0483f6a53220af4368144fe3d2；不是完整客户端。OriginalConversation/原StateFlow与语音协议入口开发中，尚未运行验收；正式仍v9。修改入口、回执和构建失败修正见MOBILE_ORIGINAL_UI_RESTORE_20261116.md及新工程检查点，暂无新正式发布/文档ZIP。


## 2026-11-16 — 语音连贯性四方案实验与融合/动态缓冲部署

- 用户要求比较全套延迟与非LLM词语检测，多实验再选择。新增speech_words（jieba0.42.1词典/HMM=False/6字右上下文），修改speech_buffer合短开场、词界兜底、单位/ASCII句点等保护；保留legacy/words/hybrid可选。Engine按已备PCM时长起播、事件唤醒/有界队列/取消保留；Settings/原API语音设置增加策略、音频储备和推荐/完整旧参数回退。
- 72组固定输入/方案、共288回放，修改前buffer独立逐段/时点一致；预标注极端词语切断旧/固定加延迟36、词语/融合0，分段153/153/159/123，短段24/24/6/6。含特制硬边界，不能当线上发生率；时序统计标明近似模拟。9次真实Engine/WS+固定PCM：首段足够时等待201→0ms，短首段/950ms停顿断档299ms→未报告；1.8s停顿仍700ms。
- 真实百炼TTS14次、无新增LLM/STT实验调用：8次波形样本（保守裁剪最多省10ms，未将speech_edges接入生产）、4次旧/新实际分句A/B、2次固定本机模型+真实TTS+原PCM帧。最后40帧188160字节、audio_sent/bailian、合短句1次、首段2560ms/等待0、未报告发送断档；965ms不当实际LLM响应速度。A/B供用户试听，不冒称已人工听过/更自然。
- 125项完整回归197.387秒、JS语法/6项既有DOM通过；测试中固定缓冲用例显式legacy以隔离变量。新增jieba0.42.1到G盘bridge_env及requirements，pip来自已有G盘asr环境（bridge_env无pip，初次失败后纠正）；所有TEMP/TMP/PIP缓存/字典缓存G盘。100字符边界约0.152ms，启动预热，不需GPU/神经模型。
- 正式配置hybrid/1200ms储备/最多等900ms/文字等待450ms，其他字段逐项不变。重启8976/18081/诊断6、1原客户端，日志client-20261116-124354.log，页面缓存25a038051d57；两原DLL/资源、Key、LLM/STT/记忆日记/分享与Android不改。源码/旧页面/依赖/旧参数备份work/speech-flow-backup-20261116-122417。
- 同步新SPEECH_FLOW_EXPERIMENTS专题、AGENTS当前依据、HANDOFF、本记录、功能清单及副本docs。新增4类实验、live/deployment验证、打包工具；outputs/20261116/speech-flow时间戳增量ZIP含同步文档/安全证据/原buffer/固定合成A/B音频/离线wheel及自排除SHA清单，不含配置/密钥/用户DB/真人录音/原用户日志，不覆盖历史，不是独立安装器。
- 未验/下一步：用户听感、口型可视、未知词/多语言、长时/长模型卡顿、角色播放缓冲；当前逐段会话，非整轮持久双向TTS。不能预测未生成字符，不能将限定0切词或mock断档改善称全场景无卡顿。可原设置恢复legacy、reserve0、最多等待450后保存。

## 12:35 手机百炼真实链路与原页面交互补验（2026-11-16）

原版UI新工程的Android UID内百炼真实TTS/STT、前台AudioTrack播放、首块后取消及Keystore导入十项通过；固定合成句、未读真人麦克风/用户历史。QA与探针UID已卸载，主v9未变。原许可证页展开/收起与实际返回回调通过，错误标签假设失败保留。新增独立engine快照/实时传输适配，依赖均G盘校验；原JNI口型、真人听感、边合成边播放、全原导航尚待。当前依据[原版UI与语音恢复](apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md)及[新工程检查点](work/android_original_ui/CONTINUE_20261116.md)。697413仅20MB语音探针，旧offline文件名与网络许可差异已在报告明确，非正式发布，无新交付ZIP。


## 2026-11-16 — Windows百炼实时TTS与千问ASR接入

- 按用户授权将百炼Key仅写本机TTS/STT配置，启用qwen3-tts-flash-realtime/Cherry及qwen3-asr-flash；北京入口实际可用，不复用为聊天Key，不嵌入源码/日志/包或导入手机。聊天/记忆/日记/分享及其他非语音配置逐项不变，未改厂商账号/原基线/Android。
- 新bailian_speech.py使用已有aiohttp，TTS专用WS/commit/PCM24kHz/结束确认和取消关闭；STT WAV Data URI音频输入chat/completions，分块响应/截断/大小与错误校验。修改Engine/Settings增加明确来源和参数校验，原设置JS增加来源/预填/提示；逐句收齐再走原音频链，临时微软字幕与TTS回退保留，更换模型清除旧回退冷却。功能清单同步。
- 固定文本TTS1240ms生成3680ms音频，ASR521ms正确识别；原PTT和连续VAD两链真实ASR/TTS+固定测试回复通过，均禁用微软回退。119项完整回归112.085秒，最后增加异常结束保护后6项相关回归1.187秒通过；JS语法/6项既有DOM契约通过，非原窗口可视验收。
- 实际原客户端经既有聊天入口提交1条明确标注不需记忆的固定测试，正式档案保留该轮，未触发记忆；现有LLM首字2684ms/TTS881ms/首音频3566ms/audio_sent且实际provider=bailian。正式配置与连接核对通过：10588/18081/诊断6、1客户端，日志client-20261116-121354.log，JS缓存6cc7d4287e7a，两个原DLL哈希不变。本轮4TTS+3ASR请求及1既有LLM请求，不创建音色/训练/购买充值；无新依赖/模型下载，新增文件全G盘。
- 新test_bailian_speech及四类verify工具、打包工具；备份work/bailian-backup-20261116-120425含私有配置不交付。同步AGENTS状态、HANDOFF、本记录、新BAILIAN_SPEECH专题与副本docs，outputs/20261116/bailian-speech时间戳增量包包含代码/原页面/同步文档/安全元数据、自排除清单及ZIP哈希，无配置/密钥/用户DB/录音/原日志，不覆盖历史包，不是独立安装器。
- 未验证/下一步：真人麦克风准确率、听感及口型画面、长时/多地域/其他模型、云端实时听写/全双工、语气情绪指令映射；音色克隆尚需录音与绑定模型的voice ID。Android独立语音仍未在本轮接入，不以Windows通过替代。

## 原版体验恢复进行中：原Compose页面已显示，百炼主机语音已实测（2026-11-16）

当前依据：[原版界面与语音持续恢复](apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md)。用户要求保留原版体验，只做已授权自用优化；旧Java简化界面不能算一致。新 work/android_original_ui 已保留原三DEX，通过原ComponentActivity/AbstractComposeView和原主题实际显示许可证页，六项真实许可证资产；无网络的小包仅UI验证，不含角色大资源/不是完整App。原会话、角色选择、日记、设置和全部交互仍需逐项接入验收。

上次中断后v11记忆/日记自有API回执确已通过（仅虚构资料），迁移/39存储/38工具等通过；策略UI曾被SystemUI ANR挡住，未完整发布，正式仍v9。用户现已提供并授权百炼Key做TTS/STT，主机真实24k合成→16k识别固定句通过；Key仅G盘私有配置/ACL保护，未进产物，手机流式/口型/真人听感未验。详细源入口、产物SHA、实际证据、限制和下一步见专题及新工程CONTINUE_20261116.md。

## 手机版记忆日记逻辑已补充，v11候选待设备回归（2026-11-15）

当前依据：[本机连续性候选与验证](apk-reverse/MOBILE_PERSONAL_CANDIDATE_20261115.md)。正式仍697409/v9；新697411/v11已构建签名、未部署。v10独立QA通过存档迁移、许可/摘要版本/编辑冲突、工具一次续答、实际Activity归档后整理、独立任务/日记等限定检查及30次合成请求；自有API工具和日记成功，记忆空可靠结果被非空校验拒绝。v11已修合法空检查并保留旧摘要，编译通过，运行回归未完成。

候选APK `work/android_mod/outputs/20261115-184439/Animates-selfuse-release.apk`，SHA `738bfd2bf20b47f6b9214684ee10305843f59b1bca17ae750985885c0f11f22c`；同目录v11-candidate-support.zip为候选源码文档快照，非正式验收交付。模拟器虚拟机退出/ADB缺失阻塞后续，只清过独立测试UID虚构资料，未覆盖正式包/原配置/聊天。明确下一步先重建QA v9→v11迁移、合成及实际自有模型复核，再部署；所有工具/临时G盘，原包/桌面/旧交付保留。

独立TTS/STT API入口已在正式v9可配置；真实服务及真人听感仍未验。默认自动整理和资料发送全关，不发送正式历史。详细源入口、来源、检查、失败、资源和构建条件见专题与CONTINUE_20261115.md。

## 18:47 当前：v11修正空可靠结果，构建通过，等待独立回归

- 正式手机仍v9（697409），未覆盖正式API/资料；v10（697410，SHA686a1546...）为保留候选。v10独立QA运行：schema1→2迁移7检查、存储/许可37、工具协议38/24合成请求、任务6、实际Activity聊天→工具→归档→后台3、策略UI节点与截图通过，总30合成请求。证据evidence/acceptance-20261115-181252及personal-protocol-summary.json。
- 当前自有模型实际一次记忆工具+续答成功，独立日记一次生成；记忆任务返回{summary:"",memories:[]}，由于测试输入明确虚构，模型未把虚构偏好当真实用户事实。原v10非空摘要校验拒绝，此项失败保留；结构诊断只记类型/长度确认空结果，不保存密钥/私人资料。不是接口不通，也不能把失败标成功。
- 修到v11：允许空摘要+空记忆作为合法无可靠新资料，保留已有摘要，不编造条目，任务进度完成；非空记忆仍须有摘要。新增回归覆盖旧摘要保留。修改前backups/candidate-v10-20261115-1841。源冻结，构建outputs/20261115-184439/Animates-selfuse-release.apk，619431334字节，SHA738bfd2bf20b47f6b9214684ee10305843f59b1bca17ae750985885c0f11f22c；主应用未部署，v11运行未验。
- v11 validation构建中exec27486（protected v9），日志build/v11-validation-console.txt；完成后不要重复构建。原v10 QA已pm clear（只虚构测试数据及临时API），降级安装v9 -r -d时ADB断开且返回1，当前未确认安装状态。不可直接seed/安装11前假定是v9。先等当前host大构建结束，恢复ADB再读真实版本；必要时只卸载QA并重装v9/seed，再11同签名升级测试。main9和原版/桌面勿动。
- 模拟器曾系统服务挂起，已仅重启本实例及项目ADB服务；18:31恢复后所有上述合成/实际API测试可跑。两次主机大包构建同时安装619MB QA均遇断联，可能资源竞争，仅相关未证实。之后主机大构建与VM安装串行。最新ADB只有127.0.0.1:5555 offline/emulator-5554暂缺。不要因此修改系统安全/虚拟化配置。用户当前不方便还原窗口，允许先逻辑验证；computer-use激活窗口两次超时，停止桌面输入。后续实际Android截图重试成功且已看personal-policy.png（均off、无真实Key/资料），无需再要求用户。
- 最新probe evidence/usability-instrumentation-20261115-184244；PersonalChecks包含memoryseed(headless v9)、memorymigration、personalstore(含v11空结果)、memoryprotocol、personalworker、personalchat、personalui、memorylive、memoryinspect。UsabilityInstrumentation对store/protocol/live不启动Unity；personalchat/ui启动真实Activity。verify_personal.py含30合成请求及reasoning/tool pending ack/实际UI双许可验证；verify_personal_live.py本机导入自有配置，仅虚构人物不送main历史。v11 clone后重建9→11存档，运行这两工具，再基础core13/适当档案草稿/生命周期检查。
- 最终交付前继续同步根三文档和新专题/副本；旧v7/v9配套包不覆盖，新的v11需独立源码文档ZIP/哈希。若模拟器不能恢复，只能标候选未验，不能更新main或把全链称通过。真实TTS/STT仍未提供，原v9已有独立入口/加密/模拟协议与实际JNI音频通过；真人服务和听感不在此次结果。

## 18:10 当前：v10本机记忆/日记候选已构建，正式手机仍v9

- 用户最新选择优先自有TTS/STT API、先补配置入口；该入口已在已验收v9中，真实服务仍未配置/未验真人听感。正在继续按EXE自用方案补本机连续性，非原厂服务端恢复。
- v10 697410候选 outputs/20261115-180759/Animates-selfuse-release.apk，619431334字节，SHA 686a15468645c3139a10fe977aae7887c9ff783bd530f2ea2b6c6036f00cc0c7。编译/签名/对齐/原成员保真通过，运行、迁移、门控、真实模型尚未验收，未发布/未覆盖正式v9。
- 新 PersonalPolicy/PersonalStore/MemoryConversation/PersonalTasks/PersonalJobService/PersonalDialogs；ChatStore升schema2并私有备份v1，原聊天不裁剪；仅本轮完整成功存档原子排队、一个记忆工具一次续答；按角色记忆/日记/滚动摘要、双许可及摘要版本批准、独立任务和有限重试、UTC+8非准点JobScheduler。默认自动/发送全关，后台生成输入明确是完整对话及前滚动摘要；不自动导入桌面私人资料。
- 修改前可恢复源 backups/verified-v9-20261115-1735。正式仍v9 outputs/20261115-165317，已交付源码文档ZIP不动。v10 validation构建进行中（exec93244），protected release指v9；准备仅synthetic的v9→10测试库迁移，不操作正式用户数据。下一步先测试，失败保留；再同步结论/新发布源码文档包，不将候选当通过。

## 当前手机版：系统小窗、通知和授权看屏幕已更新（2026-11-15）

当前依据：[手机系统功能与重建验收](apk-reverse/MOBILE_SYSTEM_FEATURES_20261115.md)。697409/v9同签名更新，原API/显示历史哈希保持。系统PiP角色显示/返回、小窗原推理+实际音频/停止、私密本机通知及点击回角色、授权取新帧/预览/明确发送合成链通过；当前自有聊天模型实际识别固定图红绿蓝顺序，无私人历史。Mika原生重建超时已按原SDK状态流先卸载再加载，八角色重建/草稿/外观回执通过。

APK `work/android_mod/outputs/20261115-165317/Animates-selfuse-release.apk`，SHA `35cba42645e8d042135d6f12bf7a5efbc1976ea109670f06cb6e4ae676290b8f`；同目录`Animates-android-selfuse-v9-support.zip`含根三文档/专题/源码/回执，校验自排除。原版四split/桌面/旧包保留，新增工具/缓存/临时全G盘。真实语音服务/真人听感、真机/Android15+、持续屏幕与相机/自然双工、长期记忆日记/工具任务仍未完成；投影中小窗原生层可能白块，详见专题，不能扩大为所有App和系统撤销都已验收。测试UID与探针已清理。

主要改动入口为上述专题所列Java、Manifest构建和测试工具。基础语音API/存档/换装规则延续MOBILE_USABILITY_VOICE，Nixie第二服装仍缺资源禁用。后续继续本机连续性和独立模型配置，不依赖厂商账户/充值服务。

## 手机版系统功能开发中（2026-11-15 16:36）

正式包仍为已验收v7；v7 APK及源码文档包已完成，见下方当前交付。工作源正在开发v8：系统画中画、默认关闭的本机回复通知、系统授权屏幕取新帧/本机预览/明确发送当前聊天模型。仅Java编译/构建进行中，尚无新能力运行验收，不称可用或已发布。详细入口、边界、失败与下一步见 work/android_mod/CONTINUE_20261115.md；原版与桌面保留，所有工具/产物/临时仍G盘。

## 当前手机版：自用流程、换装与语音API入口已更新（2026-11-15）

当前依据：[自用流程与语音验收](apk-reverse/MOBILE_USABILITY_VOICE_20261115.md)，优先于下方旧调查及“持续开发进行中”的候选状态。1.7.2-selfuse.7/697407已同签名更新，现有配置/聊天保留。换装16组合、完整SQLite档案/一次迁移、角色人设、截断继续/保存、普通Intent保持请求、私有进程重启保留资料已验证；独立TTS/STT API配置入口、密钥加密、兼容协议和原推理+AudioTrack播放/停止以合成服务验收。真实语音服务尚未配置，真人麦克风/听感未验，不称真实TTS/STT通过。

APK `work/android_mod/outputs/20261115-160308/Animates-selfuse-release.apk`，SHA-256 `acb6f0654d450115957bd3e57e8a06c2d17da885a6c38bc25aa59bdb40d32129`，同目录配套`Animates-android-selfuse-v7-support.zip`（根三文档/专题/源码/验收回执）。原版四split、桌面和旧包保留，新增产物/工具/临时全G盘。Nixie曾加载慢/暖恢复失败，旧失败保留，提供保留资料的冷重启兜底；PiP/屏幕/通知/长期记忆日记/工具任务/完整原UI仍待继续，详见专题和开发检查点。

主要修改入口：work/android_mod/src/local/animates/selfuse 的 ApiClient、ChatStore、WardrobeCatalog、SelfUseActivity、NativeRuntime、RecoveryActivity、VoiceConfig、VoiceSettingsDialog、SpeechApi、VoiceController；assets/selfuse/wardrobe.json、tools/build.py/build_validation.py及对应验收/交付工具。v7另补草稿保存；tests/UsabilityInstrumentation.java覆盖真实JNI和UI。专题列出实际验证、限制和下一步。另有next-system/PipController、LocalNotifications、ScreenCaptureService暂存源码初步编译，未接入v7 APK、未运行验收，不算已完成系统能力，详情next-system/README.md。

## 手机版持续开发进行中（2026-11-15）

用户已授权继续按自用方式补齐；最新选择为自有TTS/STT API优先、先补配置入口。现用正式包仍697403/v3，未覆盖用户数据。候选697404已实际通过基础13项、新Intent保持请求、截断待处理/续答、SQLite完整档案、16换装组合及Ani冷恢复；真实Nixie曾停滞且暖重试未恢复，后续冷启成功，需保留恢复兜底。候选697405已编译签名，新增独立语音API设置/客户端/原推理音频回调和私有进程重启入口，正在生成独立验收包，尚未当作已验收/已发布。

完整进度、候选哈希、证据、失败与下一步见 [开发检查点](work/android_mod/CONTINUE_20261115.md)。最终交付前需将实际验收结论、根三文档、专题与新源码文档ZIP同步；未提供真实TTS/STT服务，不能把本机合成接口或零音频推理当真实语音通过。所有本轮工具、临时文件、依赖和产物均G盘；原版、桌面和正式自用包资料保留。

## 2026-11-15 — 手机版换装盘点与业务边界审查（未修改产品）

当前调查依据：[手机换装与业务复核](apk-reverse/MOBILE_WARDROBE_BUSINESS_REVIEW_20261115.md)。v3八角色默认加载通过不能扩大成换装通过。本轮实际解出最终15个Android包的8集合/20个Outfit对象：登记13衣服，找到12衣服＋8独立发型；Nixie第二件仅登记未找到对应对象，其余匹配。当前Java界面/NativeRuntime未接changeCloth/changeHair、换装回执或外观持久化；所有组合仍未穿戴验收。

新增B1已用已安装APK实际ApiClient在Android app_process＋本机合成服务复现：SSE/JSON的finish_reason=length均回complete，UI源码随后按普通完整轮保存/报完成，未提示截断。B2静态确认onNewIntent无条件取消当前请求/清partial，不恢复已提交问题；不是所有后台返回必然中断，该UI场景未实测。R1场景失败只改提示、不清加载标志/无超时重试，是否无后续复位回调而卡住仍待故障注入。三项均未修复，不因此前19项/八角色验收而称逻辑无问题。

当前提示词仅通用陪伴模板＋角色名、最多30轮本机历史/默认6轮上下文，无角色专属人设恢复、长期记忆日记或手机语音/PiP/屏幕通知等。建议先修B1/B2、验证R1，再接原JNI换装及保存恢复，Nixie缺项继续禁用。原APK仍697403/v3、哈希不变；本轮无用户应用/配置/聊天操作、真实模型/厂商请求、APK重建或安装。仅新增audit_mobile_wardrobe.py、probe_business_edges.py、文档整理脚本和调查证据；临时reverse/设备探针清理，全部主机产物G盘。

资源回执work/android_mod/evidence/wardrobe-business-audit-20261115-135336/wardrobe.json（相关解析失败0），探测work/android_mod/evidence/business-edge-probe-20261115-135515/results.json（4合成控制/截断项）；根三文档/本专题/当前资源与验收指针/副本docs同步，独立调查ZIP outputs/20261115/mobile-wardrobe-business-review/20261115-135902。不覆盖旧APK和旧ZIP，不将尚未修复写成已完成。

## 2026-11-15 — 八角色Android资源补齐、本地目录与离线运行验收

最新依据：[手机版角色资源与验收](apk-reverse/MOBILE_CHARACTER_RESOURCES_20261115.md)，优先于下方v2“另六角色缺资源”的历史结论。根bundles九包确为Windows64，未直接混装；改按原Android catalog中的确切九URL取得对应Android/6000.3.18f1资源，共277106854字节，SHA/平台/长度及CAB依赖闭合通过。全部下载/缓存/临时/证据均G盘。

自用副本将九个bundle放入assets/aa/Android，二进制catalog仅改九条路径前缀链、重算hash并关闭启动catalog远端更新；原场景GUID/依赖/CRC/接口保持。CharacterCatalog自动识别，八项现在可选。build.py 697403/1.7.2-selfuse.3，新工具inspect_mobile_catalog/prepare_character_resources/verify_bundled_characters/document_character_release/package_character_release，build_validation新增仅验收去INTERNET，finalize版本检查取构建记录。备份work/android_mod/backups/characters-20261115-132526。

独立无INTERNET验收包与正式四DEX、native/assets一致：八角色两轮连续切换及逐图默认形象检查通过，Ani换PID离线冷启/新原生回调通过；无筛选资源错误。正式包已同签名覆盖，配置/Key遮蔽非空/同角色显示历史哈希保留，关闭调试/原四包哈希通过，验收UID已卸载。未用用户历史发模型请求，本轮无API调用；不重测或扩大v2聊天验收。

APK work/android_mod/outputs/20261115-133601/Animates-selfuse-release.apk，619271516字节，SHA-256 bf391c23e448eb9d9c9e6684b49c8a91cfa92b435b0e46e55be8a8bb3fdad5eb。原未改运行成员170个保真，catalog/settings三成员有意更改逐项记哈希，新九bundle SHA核对；签名/对齐通过。同目录配套v3源码文档ZIP、说明及哈希清单，根三文档/专题/副本docs同步。依赖和构建方式见专题；原始包/桌面/旧APK和ZIP保留。下载断流/WinError32文件句柄/脚本语法检查失败与修正记录在专题。配套包首次整理在创建ZIP前发生资源清单变量名错误，修正后重新打包，未改变APK。

真机、全部外观组合、长时内存/性能未验。v2首启超50秒历史观察保留；语音/PiP/屏幕/通知/记忆日记/完整原UI未因本轮完成，下一步手机语音链。

## 2026-11-15 — 手机版实际验收、六缺资源角色卡住修复与v2更新

- 先实核原版四split及既有自用APK安装哈希，全匹配；独立.validation包与release四DEX逐字节、174运行成员CRC/长度/存储一致，用虚构对话做串行UI/HTTP。新增build_validation.py、acceptance.py、finalize_acceptance.py、package_acceptance.py；G盘所有产物/临时文件，无新依赖下载。
- 旧版Yuki/Nixie载入，Bot/Raccoon/Jareth/Ani/Mika/Valentine均20秒加载超时、选回Yuki10秒不恢复，重启才恢复。备份后新增CharacterCatalog.java，修改SelfUseActivity/NativeRuntime为随包场景清单、缺资源说明/禁无效加载及旧选择回落，不删除角色/历史、不改厂商权益。未补齐另六资源；下载缓存注册仍待做。本地保护不是永久角色权益限制。
- 修正版按同名最新结果20场景19通过，首启超过50秒窗口的一项性能观察保留。API合成覆盖中文流/JSON、上下文完整轮、四思考字段组合、401/402/429/503、坏流/EOF、302、字节预算、取消及切角隔离、配置和Key；资源保护/旧偏好恢复、后台/Activity重建/新PID冷启/旋转通过。清除验收数据后的实际启动到截图14.0秒（整项16.47秒）；两次真实自有API和短期上下文通过，不冒充长期记忆或所有供应商思考模式。
- 验收问题保留：旧UI文件可能缓存，两项早期恢复通过作废后用唯一文件/新PID重测；启动期PID查询、停止后立即启动的新进程remove task/failed to attach，等停止完成后恢复通过；run-as拒绝在stderr造成首轮断言失败，补核退出码/stderr通过。相关失败不删改，不标一次全过，未改系统安全设置；测试用模拟器销毁Activity/旋转设置复原。
- v2完整JDK21/平台36/BuildTools36.1/Apktool编译签名对齐通过，versionCode697402，APK outputs/20261115-124659/Animates-selfuse-release.apk（相对work/android_mod），368341200字节，SHA-256 3f268354d54ed1db21d18100a0689bf3c802c2cde472ef16fd70d208e8b35b1e。原173成员/31存储契约保持，正式包已同签名覆盖；原有对话/配置/Key遮蔽和非空保持，关闭调试/run-as拒绝/无Key嵌入/原四包哈希通过。验收UID及临时凭据已卸载，reverse移除；没有向模型发送用户原历史。
- 同步AGENTS/HANDOFF、本记录、新MOBILE_ACCEPTANCE、第一阶段/规格/迁移/工具/STATUS/README指针及副本docs；新APK旁配套v2源码文档ZIP、README、摘要及自排除哈希，逐字节核根文档，排除Key/配置/私钥/用户历史/原日志，不覆盖历史包。语音/小窗/屏幕/通知/记忆日记/完整原UI与六角色资源仍未完成，下一步手机TTS→原推理播放/停止链。

## 2026-11-15 — 原手机版记忆卡、日记接口和上下文分工深入核查

- 新MOBILE_MEMORY_DIARY_CONTEXT专题，补读Java失败方法对应sr/w、mr/t0、ap/g、jb/e的smali。确认记忆卡来自onboarding.card facts/summary，fact标签仅用于正文/高亮；编辑后按stepId及修改状态转发，出站DTO为onboarding.bio_confirm(stepId/edited/facts)。引导事实编辑不能冒充原厂通用长期记忆算法；15000ms是UI关闭延迟，summary不当作全局滚动摘要。
- 日记静态核对GET角色diary/v2分页、GET diary/summary带tz、POST diary/read带ids，以及正文/表情/配图/已读/日期、未读/当前想法/相伴天数返回字段。未确认正文编辑或手机本地生成任务，纠正此前笼统“日记/记忆编辑”；原厂生成时机/阈值/提示词仍未知。
- 原上下文核对协商characterId/sessionId与返回wsUrl/token/sessionId、RTVI当前content；远端会话服务负责该链模型上下文，具体轮数/压缩/检索/保留期限未恢复。Room schema仅telegram_bots是限定范围观察，不等于无其他缓存。与自用手机默认6轮/24000字节、存最近30轮、尚无记忆日记队列明确区分。
- 同步HANDOFF、本记录、新专题、手机规格/迁移报告/STATUS/README及副本docs。安全证据memory-diary-context-20261115/review.json记录源哈希和限定结论，时间戳配套文档ZIP在outputs/20261115/mobile-memory-context，检查根文档一致、ZIP与自排除哈希；不覆盖此前APK/文档包。
- 仅静态调查，无API/账号/用户DB/密钥访问、模型调用、权限或自动开关变化、产品源码/配置/二进制改动、重启/新运行验收/依赖下载。后续需自行补会话上下文、长期记忆及日记后端，再接原界面；EXE自用机制不标原厂。

## 2026-11-15 — 对照EXE改造记录，核定手机可迁移能力与缺口

- 只读复核最新HANDOFF/功能清单、真实日记记忆、主动接话、换装/完整性记录与手机原JNI/PiP/音频类、自用Java/Manifest。新MOBILE_DESKTOP_PORTABILITY_20261115逐项区分桌面已测、可迁移机制、手机需重做和未完成事项；未把桌面全双工/屏幕理解/搜索/控制或外部平台适配列成已成熟成果。
- 新静态发现：手机每角色最多60消息/正常30轮，无完整长期存档；正文API未接tool_calls/记忆队列；自用Manifest尚无麦克风/相机/通知/PiP/前台服务注册。衣服/发型/背景有JNI，检查的Java桥/启动配置无公开发色入口；不据此否定底层所有可能。未改产品，也未将历史运行回执写成本轮重测。
- 规划优先手机语音动画/停止/PTT、小窗/后台/基础通知、授权看屏幕/相机、完整存档与主动记忆/每日补做/角色通知、外观扩展。核Google官方MediaProjection授权、前台服务、通知与WorkManager时间约束；手机不能照搬Windows键鼠空闲、TTS/Mono补丁或20秒后台轮询。建议不自动开启任务，不迁移Windows私有资料/许可。
- 修正手机版规格仍将EXE记忆/日记描述为关闭/仅模拟的过时段落，依据11-15真实运行复核。同步HANDOFF、本记录、对照报告、规格、STATUS/README、第一阶段报告指针与两处docs；证据desktop-mobile-review-20261115/review.json含源哈希/既有回执引用，时间戳文档ZIP在outputs/20261115/android-desktop-review，根文档一致性与ZIP校验实际核对，哈希清单排除自身。
- 无模型请求/发通知/采集/系统权限变动、下载、重启或产品代码/配置/二进制改变，无新APK；现有预览及历史发布包保留。下一步按对照表实施并逐项真机/模拟器验收。

## 2026-11-15 — Android独立自用入口、自有API与G盘完整工具

- 用户授权Luna下载JDK21.0.13、SDK平台36 r02/命令行23.0/BuildTools36.1.0到work/android_toolchain，官方哈希一致、许可经用户明确接受；进程PATH/SDK/Android用户目录/缓存/TEMP均G盘，不改全局环境。sdkmanager23转交新CLI引导未完成，unknown不当版本通过；javac/平台/D8/验签/对齐有实测。
- 新work/android_mod独立工程：本地Application/Activity、API配置/聊天、原角色运行适配、构建及验证脚本。保留原三DEX/Unity/IL2CPP/AnimationCPP/ARM64及模型资产，合并split保留模型不压缩契约，不冒充完整反编译工程重编。修复apktool.ps1参数转发并留备份；自用入口不启动厂商登录/购买/权益判断，不写厂商账户/余额/订单。原包与桌面不变。
- Chat Completions SSE/JSON、按地址模型思考协议、上下文UTF8字节预算、输出/温度、取消和迟到抑制、角色历史隔离。Key仅从现有LLM字段经ADB stdin授权导入，Android Keystore加密并删暂存；不入APK/源码/交接包，不复制桌面日记/记忆或连接器凭据。提示是自用通用提示，不标原厂。
- 真正javac/D8/资源/签名及173成员CRC长度、31存储契约通过；原包并存。Yuki/Nixie原回调/渲染/切角历史、合成API五项和真实deepseek-v4.1-flash回复通过。关闭调试包的原生设置保存、密钥遮蔽、冷重启恢复、无Key嵌入及真实API再次回复通过；新SDK36.1实际class转DEX/验签/对齐通过。语音/麦克风/小窗/看屏幕/通知、完整原UI及另六角色未完成/验收。
- 过程问题保留：下载超时改顺序、平台双层目录纠正、GBK输出异常、同密码文件重复读取EOF、首次历史不存在解析、UI自动化服务冲突；修正后再验。安装incremental拒绝后streamed成功，后续明确禁incremental。真实API曾503，发布阶段另一次HTTP失败未保存码，最终再请求成功，不声称长期稳定。
- 预览APK work/android_mod/outputs/20261115-111915/Animates-selfuse-release.apk，368337104字节，SHA-256 93d2cb71b070ecf080db7612981009abe2eec0ff1b0859b95b5f8d3e0c94d505，debuggable=false；同目录提供文档/源码ZIP、说明/验证摘要/自排除清单，不覆盖历史包。同步AGENTS/HANDOFF、本记录、新ANDROID_SELF_USE_PHASE1、工具/规格/STATUS/README/原包运行指针及副本docs。下一步手机TTS及原推理/播放/打断，再做PiP/屏幕/通知。

## 2026-11-15 — 日记记忆真实模型调试、正式开关及后台补做

- 开始实查两个自动开关关闭，正式库仅11月14日一轮对话、无生成记录/任务。依据允许LLM调用启用llm_memory_enabled/diary_daily_enabled，时间保持02:00 UTC+8；include_local_context和summary_send_to_api不变，条目/摘要聊天发送许可不扩大。
- 修改conversation_archive/local_reflection/bridge_engine/bridge_http：共享完整JSON/单围栏解析、空allowed不领取旧任务、后台启动避让打字/PTT/VAD/识别/队列/回复/播放、安全HTTP/超时/预算/JSON错误分类。原设置“查看整理状态”新增真实开关、请求、时间、忙碌及失败提示；源/部署JS一致，HTML缓存18aa3ca47be6。client_features同步，新增隔离真实模型/积压诊断/只读部署验证和打包工具。
- 两轮虚构资料各5次真实供应商请求通过；最终沿用现配模型/系统提示词，14项检查含工具主动发起、一次续答、真实memory_tick、日记02时边界/不重复、默认本机及获批摘要回用。112项全量回归160.677秒通过；最后诊断修改后相关26项66.662秒通过。JS语法和6项既有DOM模拟通过，不当成原窗口可视验收。
- 正式日记任务前两次失败，额外单次实际资料诊断返回HTTP503；原队列第三次自动重试成功，11月14日日记1篇、发送许可0，原v2与编辑API读同条目。最终重启done=1，无pending/running/failed；没有正式模型记忆请求，未造假填充记忆。桥接31352/18081/诊断6、1客户端，日志client-20261115-111602.log；DLL、原基线、Android不改，无新依赖/下载。
- 更新MEMORY_DIARY_RUNTIME_REVIEW新专题、旧策略当前依据指针、HANDOFF、本记录、功能清单及副本docs。源/DB/旧页面/开关备份work/memory-debug-backup-20261115-105808；私有DB/配置/原日志不打包。outputs/20261115/memory-review时间戳增量ZIP含同步文档、安全验证摘要、自排除SHA清单与ZIP哈希，不覆盖历史包，不是独立安装器。
- 下一步持续观察真实聊天时模型选择与总结质量；当前仅正文完全相同去重，语义冲突/相关检索/摘要编辑、其他模型与思考模式兼容未验收。已有摘要聊天发送仍需逐版本批准，网关短时503不能承诺消除，后台在途请求不随新输入撤回。

规则：新记录放在最前面；每次有代码、配置、依赖、资源、产物或结论更新，同步本文件与 HANDOFF.md。

## 2026-11-15 — 官方当前Windows安装包独立下载、解包与Nixie复核

- 官方downloads.animates.ai/windows/win/releases.win.json最高Full版本1.1.2；独立下载427939400字节Animates-official.exe，Valid/Animation Inc签名。SHA-256 cc5dae6fb76a86305f2c7e38e6447b925ef158d0405c0694ca4c218e5df1f753，与原始安装包相同；内嵌nupkg SHA-256 628b10a041d2dce28f7ee77bda7613959f88a91a0be660b83f456feb0dbaaf1c匹配官方feed，全部ZIP成员CRC通过。
- 在新work/windows-release-audit-20261115-102439/extracted静态提取6个bundle与设置/catalog，在线/包内/现用catalog一致，仍指向20261028121557。Nixie第二衣服仍仅注册而无实际Outfit对象；没有新资源可补，不改现用缺项禁用或伪造成功。限定公开win通道，不断言其他平台/内测无资源。
- 新download_latest_windows.py/audit_latest_windows.py使用G盘唯一目录、4连接Range/ETag和完整哈希校验、路径限定提取、MonoBehaviour及25受保护文件比对。下载在work/download_cache/windows-official-20261115-102439；证据同独立audit目录。完成后清理仅本任务24个重复临时分段，现用25文件哈希不变，未安装/运行官方程序、重启现用版或新增依赖。
- 记录官网入口Cloudflare/HEAD及浏览器工具未完成情况；终端独立浏览器启动被自动审批以blocked by policy拒绝后未执行，最终公开普通GET安全完成，无用户审批遗留。
- 新WINDOWS_LATEST_RESOURCE_AUDIT专题，更新HANDOFF、本记录和上轮调查当前指针，副本docs同步；官方安装包旁配套本轮文档ZIP/安全摘要和自排除清单/ZIP哈希，不改原EXE签名、现用改造版或历史自用包。后续仅在有新官方对应Windows资源/映射时再补Nixie。

## 2026-11-15 — 雷电安装完成、原APK启动及G盘改造工具准备

- 雷电14.0.36.0实际安装在G:\LDPlayer14，签名有效；Android14/API34、启动完成、Houdini及ADB实测。官方完整安装包745,648,616字节，SHA-256 0e6f986a01d85b934675da80b82e84c80419ff8c614173d4ef6998c4c6731f93，源/项目缓存一致。先前下载/窗口失败作为历史，未重启正在进行的下载。
- 原四split重核哈希与原XAPK基线一致，install-multiple返回Success/39.189秒；MainActivity冷启动11323ms，ARM64 Unity6000.3.18f1/IL2CPP初始化、登录页截图已取得。Google Play许可服务缺失报错，仍需Google/Apple登录；未登录/付费/修改APK。角色场景、TTS/动画/麦克风/听感和视觉/通知未验收，AudioTrack日志不代替语音通过。
- 工具审计发现旧apktool.jar损坏，保留原件；Luna下载官方3.0.3至G盘缓存并独立补入work/android_toolchain，SHA-256 dbf930b076c6b9be08d57c449cacefc3bdd6b71ebd59b3066fc0e1f5b14f9423，CRC及Java版本检查通过。既有JADX/smali/baksmali/AAPT2/D8/apksigner版本核对、四原包zipalign检查有据。完整JDK、SDK平台/命令行与Gradle工程尚未补齐，不称新增模块编译链完成。
- 用户再次明确工具/缓存不占C盘；新增项目级Use-AndroidToolchain.ps1、apktool.ps1及路径JSON，将SDK、Android用户目录、Gradle/pip缓存、TEMP/TMP/Java和Apktool framework默认路径放G盘。包装脚本版本与G盘环境断言通过；未全局改环境、未安装Ghidra/Frida/NDK/Unity编辑器。
- 新LDPLAYER14_RUNTIME_VALIDATION_20261115和MOBILE_TOOLCHAIN_READINESS_20261115，同步HANDOFF、本记录、安装历史当前指针、手机版规格、STATUS/README/初查及工作副本docs。证据work/android-runtime-20261115含安装/启动/原包保真/工具/截图和筛选日志；无新Animates包，不改桌面/原APK/Hyper-V/安全设置。后续在独立Android副本补本地入口与自有API，再验实时角色和语音链。

## 2026-11-15 — 官网下载与原Addressables资源链调查

- 检查官方Animates/Animation主页客户端入口与Press Kit，未找到可核验独立服装/模型下载页；Press Kit列表未核实。Windows下载网页工具识别为二进制，本机HEAD403；Mac HEAD200，不把单个探针失败当作官方入口不存在。
- 追踪原角色配置接口/主题ID、OutfitCollection映射、IdToAssetStorage缓存/AssetReference.LoadAssetAsync、原PutOn及Addressables目录hash选择/URL改写。实际只读MoveNext IL补证异步壳，未向厂商角色接口发送本地或其他账户凭据。
- 依据原settings.json确定路径，无认证获取CDN hash32字节与catalog12073字节均HTTP200；远端catalog与本机完全一致，SHA-256 b3264914659a12a8907c5f8e88729f54b17b2c596b71da670029d823d703008c。G盘work/download_cache/official-resource-audit保存小目录，不覆盖客户端/下载bundle。当前目录不能补Nixie，最新版安装器是否有不同目录未核，结论不扩大。
- 新OFFICIAL_RESOURCE_PIPELINE专题、HANDOFF、本记录及副本docs同步，证据outputs/20261115/official-resource-review/20261115-101532/review.json和本机CDN/IL元数据。无产品代码/配置/依赖修改、账户/模型请求、重启或新程序包；历史ZIP保留。后续按官方较新Windows发行版的实际目录继续核缺项。

## 2026-11-15 — 原客户端设置衣服/发型/发色选择与持久恢复

- 原设置新增“服装 / 发型”和角色页入口，服装/发型下拉、发色/应用勾选、应用保存/恢复默认/刷新；原宿主中继到本地wardrobe GET/POST。新增wardrobe.py/wardrobe_catalog.json及LocalWardrobe.cs，修改HTTP/LocalRuntime/设置JS/构建脚本与功能清单，部署辅助DLL和原WebUI。
- Unity主线程调用原LoadAndPutOn/ChangeHairColor，复用原渲染/骨骼/布料；默认源对象加入原缓存，按角色独立PlayerPrefs保存/恢复。部分发型缺原调色绑定时，只对确认支持_BaseColor的hair材质补接原OutfitColorController；不碰混合非头发材质。ID/角色/缺项/颜色严格校验，匹配实际状态才成功，失败尝试回退、超时按ID取消，不返回空成功。
- 108项回归/168.771秒、6项DOM宿主检查、8角色26项原生衣服/发型/颜色检查通过，6个头发角色材质色值读回通过；Ani切到Mika再切回及实际全重启保存恢复通过，最后默认外观。原设置可视自动化仍不可用，未把DOM模拟当实际布局验收。3项旧取消契约和背景IL检查通过，无关功能不扩大验收。
- Nixie第二套未找到实际对象/运行时Addressables位置；场景bundle与原解包哈希一致，补包目录无Nixie文件。现仅缺项标识/禁用，未下载、伪造或跨平台替代；默认款已实测。
- 辅助DLL SHA-256 a94ede3772bf814639ea5d096e3bf3f493f2d3924ad0761d52db25270e2a1ef7；Assembly-CSharp保持18bb1e2b48b1a1f51ba50871f0c03a264ea4beb322f72ea28bd2bb81574f08e5。备份work/wardrobe-backup-20261115-094116，缓存版本3821f59b8ca0，最终日志client-20261115-100055.log，18081诊断6、Ani连接正常。无新依赖/模型下载/新增模型请求，不改原基线、Android或NoOp遥测。
- 同步WARDROBE_IMPLEMENTATION、旧核查指针、HANDOFF、本记录、功能清单与副本docs；outputs/20261115/wardrobe新增时间戳增量ZIP，附文档、安全摘要/使用说明及自排除清单/ZIP哈希，不含密钥/业务配置/用户DB/原日志，不覆盖历史发布。不是完整独立安装器。

## 2026-11-15 — 雷电完整安装程序已在G盘下载，修正目录长度观察

- 用户确认许可通过、下载约一半；实查中文版安装器PID2580与G:\LDPlayer14\ldinst_1400003600.exe.part0，09:44共享读句柄364,871,680字节、09:45:50增至486,735,872字节，确认当前下载持续进行。目录枚举大小会滞后，旧空目录/0字节及准备页不作为当前停滞结论。
- 新只读watch_install.ps1按30秒记录进程/文件/模拟器及ADB存在状态，download_active.json保存共享句柄证据；不读取下载内容、不终止安装器、不另开重复下载或再次索要已授权安装许可。
- 同步HANDOFF、LDPLAYER14_INSTALL_20261115、本记录与手机版规格/STATUS当前指针及副本docs。实际安装、Android启动、角色/语音仍待完成后验收；未改产品/原APK/Hyper-V/安全设置，无新发布包。

## 2026-11-15 — G盘雷电安装续查与官方国际版启动器

- 按用户指示继续安装到G:\LDPlayer14；实查目录为空，未有模拟器/ADB/APK运行。中文版Normal启动能显示准备环境页，但未进入目录设置；两种官方窗口控制入口后续捕获其他应用画面，未在不匹配画面输入/点击。
- Luna下载官网直接链接的国际版LDPlayer14 Beta在线启动器，3,410,920字节，JUST OKAY LIMITED/Authenticode Valid，SHA-256 c4a25aed615d2e5d00b0cf7f4a8610be6c996531aea0b1e41066881c757ce7ab；主代理再次验签。启动因Windows许可阶段返回用户取消而未完成，不标为已运行/安装。最后一轮官方源调查未取得14离线完整包。
- 新start-international-installer-on-g.cmd仅设置本进程G盘TEMP/TMP并可见启动；下载元数据与work/android-runtime-20261115证据保留。无产品代码/配置/原APK/Hyper-V/安全设置修改，无新Animates包。
- 同步HANDOFF、本记录、新LDPLAYER14_INSTALL_20261115、旧运行报告当前指针、手机版规格/STATUS与工作副本docs；文档/证据检查不代替实际安装、角色或语音验收。下一步为可操作管理员安装界面完成G盘安装后继续ADB基线与原包测试。

## 2026-11-15 — Windows服装、发型与原主题入口核查

- 原代码确认CharacterOutfitsController/OutfitCollection的独立衣服/头发与发色链，原设置CompanionPane有条件显示万圣节主题开关，通过原主题配置及PlayerPrefs工作；未将底层类等同于当前可用衣柜。
- 新只读work/audit_outfits.py使用已有审计Python/UnityPy，扫描实际部署bundle，8集合注册13衣服/8发型（含默认），匹配12衣服/8发型，读取错误0；Nixie第二套仅见注册未匹配对象。实际本机/api/characters八角色均无theme，当前换装入口缺配置/选择适配；未验收换装画面。
- 新OUTFIT_AUDIT专题、HANDOFF、本记录及client_features同步到副本docs；证据outputs/20261115/outfit-audit/20261115-092321/inventory.json含资源/源码核查范围与bundle哈希。功能清单原文件另存独立outfit-audit-backup时间戳目录。
- 无DLL/业务配置/依赖修改、下载、模型调用或客户端重启，无新程序发布包，不改历史ZIP/原包基线。下一步沿用原设置/穿戴链实现本地选择并验证实际服装/发型/保存，Nixie缺资源另核。

## 2026-11-14 — 主动接话实际调试、取消状态遗漏与原背景越界修复

- 新测试先复现取消返回成功却未终止主动任务、busy误报；HTTP取消/清空现统一停止链，手动整理避让主动任务。新verify_followup_runtime.py对真正客户端执行有界测试并finally恢复原接话配置。
- 原客户端切换PiP/角色/透明时触发背景卸载列表旧索引越界，停FadingOut；新增patch_background_reuse.ps1重排原8条IL，先移除复用背景再原切换，校验结构/分支/栈并备份。新Assembly-CSharp SHA-256 18bb1e2b48b1a1f51ba50871f0c03a264ea4beb322f72ea28bd2bb81574f08e5；备份work/followup-debug-backup-20261114-212939，未改基线/Android/辅助DLL/NoOp遥测。
- 修复三个旧语音smoke初始化/main保护及G盘时间戳输出。第一次全量103项含旧脚本导入错误；最终102项/101.394秒通过，另本机STT/连续/live smoke直接执行通过、导入不执行验证通过。发现旧脚本重生成两份11-13 JSON后已保存新结果，并从11-13 15:00交接ZIP恢复归档版本，恢复来源/哈希留证，不修改历史ZIP。
- 真实普通与主动回复都进入原Unity音频推理，OnRealtimeAudioDone分别1.710/9.549秒；首音频5952/5398ms、首句TTS164/72ms，真人听感/打断未验收。8次原生角色/视图切换均Steady，新日志无所查三类异常；最终Ani/透明，1连接。主动开关恢复false/30秒/1次；本轮测试输入保留在当前角色存档，无新发送许可或外部连接器。日志client-20261114-214008.log。
- 同步HANDOFF、本记录、FOLLOWUP_DEBUG专题及原实现入口、功能清单和副本docs；outputs/20261114/followup-debug新增配套文档ZIP、安全摘要和哈希，排除私有日志/正文/配置/密钥/DB，不是新安装器。Windows自动化未列出原透明窗，未做可视控件/扬声器及真人麦克风验收；其他产品缺口仍保留。

## 2026-11-14 — 按用户要求创建G盘根目录雷电安装文件夹

- 已创建G:\LDPlayer14并将雷电安装目标更新为该路径；旧work/tools/LDPlayer14计划保留历史说明，不移动任何已安装程序或镜像。
- 用户确认能看到安装界面；当前目标目录为空，原目标/卸载注册项/模拟器进程均未发现，因此安装完成仍待核实。保留原APK与桌面运行环境，角色/语音尚未测试。
- 同步HANDOFF、本记录、LDPLAYER14_RUNTIME专题和工作副本docs；本轮只创建目录与更新交接，不发布新包。

## 2026-11-14 — 原链路主动接话部署及真实Token有界验证

- 新followup调度复用原typing/语音WebSocket/字幕/情绪及原中断方法。原设置API/语音增加默认关闭、30秒安静等待及每轮1次（可调）许可；仅成功用户轮后启动，失败/跳过/取消计次，新连接不问候。Windows只取最后输入时间，无法取到时暂停，不读取输入内容。
- 新followup.py/test_followup.py/verify_followup_live.py/verify_followup_native.ps1；改engine/http/settings、continuous_voice、conversation_archive、LocalActivity.cs、原设置JS和client_features。主动任务不伪造用户、不触发记忆工具，正文合并原用户轮；已摘要旧轮追加回补未实现。主线程按响应ID中断原音频，不影响新回复。
- 实际100项回归、node语法、PS5辅助DLL编译和3项隔离反射契约通过。真实密钥仅从本机配置读取，固定隔离对话2个请求：普通回复首流片段2745ms/正文3757ms、首句TTS569ms、首音频4613ms、55包；主动请求2668ms选择跳过，无字幕/音频。未上传用户记录、未开无人值守调用，未验收真人主动发声/自然打断/回声控制。
- 身份核对停止/重启，客户端日志client-20261114-204818.log，18081诊断6、两次采样1连接。辅助DLL SHA-256 af2f55748dcbff48dfc820ce17e90386d3ef5fbe3ccab62b4095ccb6e74ef960；备份work/followup-backup-20261114-203116。UI缓存版本263fbf2771cd。无新依赖/下载，不改基线、Android、Assembly-CSharp或遥测契约。
- 新FOLLOWUP_IMPLEMENTATION专题、HANDOFF及本记录同步到副本docs；原设计报告加现实现入口，历史调查结论保留。outputs/20261114/followup提供新时间戳文档ZIP、安全验证摘要及哈希，不含密钥/配置/DB/私有日志，不是新客户端安装器。下一步开启后的真人原角色播放与输入中断验收。

## 2026-11-14 — 雷电安装器隐藏窗口与管理员工具权限阻塞

- 用户已通过两次Windows管理员许可；首次Hidden启动参数使窗口隐藏，Normal重启复用旧单实例。Computer Use刷新绑定后仍报failed to activate captured window；普通权限Stop-Process被拒绝，管理员Task Manager也提示完整性级别高于helper。未继续盲操作，不把阻塞说成用户尚未授权。
- 已请求用户手动结束本轮旧安装器PID2080并完成G盘自定义安装。新增work/download_cache/ldplayer14/start-installer-on-g.cmd，只为本进程设置G盘TEMP/TMP并可见启动原验签安装器；新增证据installer_window_blocker.json与test_plan.json。
- 同步运行专题、HANDOFF、本记录、手机版规格/STATUS状态指针及副本。安装/安卓启动/APK安装/角色/语音仍未完成，未改产品、Hyper-V或安全设置。Luna继续查官方完整包下载路线，无新发布包。

## 2026-11-14 — 雷电14官方下载与安装前检查（等待Windows许可）

- 用户授权G盘安装和原APK角色/语音测试，Luna下载官方在线安装器并留下载元数据；文件1,594,848字节、版本14.0.30.0、Authenticode Valid（JUST OKAY LIMITED），SHA-256见新apk-reverse/LDPLAYER14_RUNTIME_20261114.md。完整包候选下载未完成，部分文件隔离为.incomplete，未运行。
- 实查G盘NTFS/约144GiB可用、16GB内存、GTX950 2GB及HypervisorPresent；原四split与原XAPK成员哈希一致。新证据目录work/android-runtime-20261114-203102。安装器TEMP/TMP指向G盘，计划安装work/tools/LDPlayer14；启动停在Windows管理员许可，已请求用户手动操作，安装未完成。
- 同步HANDOFF、本记录、新运行专题、手机版规格及Android STATUS入口与工作副本docs。无产品代码/配置/资源/依赖安装或原APK修改，不改Hyper-V/安全设置，无新发布包。后续许可通过再验模拟器启动、ARM64、安装和角色/语音；当前均未通过运行验收。





## 2026-11-14 — 原Windows主动接话链与通知设计深入追踪

- 找到原typing-signal/msg明确说明服务端follow-up chain与打字活动暂停/重新启动，追踪Pipecat服务端消息→音频/情绪→原字幕中继。区分客户端设计注释、接收能力与未恢复的服务器算法，不冒称完整主动功能已验收。
- 确认原引导问候有本地helloClip实现；托盘实际路径维护图标/点击/tooltip，无所见Toast/气球投递；账户socket推送主要为额度/权益，不等同于角色消息。
- 新WINDOWS_PROACTIVE_DESIGN专题，同步HANDOFF、本记录和副本docs；补充上一轮主动性线索结论，不覆盖历史报告/ZIP。纯静态调查，无代码修改、通知或模型调用，不运行无关构建/测试。


## 2026-11-14 — 雷电模拟器测试路线核对

- 在手机版规格补充雷电14候选测试环境：核对本包Manifest最低API30/Android11与雷电官方Android14说明、ADB/命令行开发文档；雷电9/Android9不满足原包最低系统要求。
- 明确ARM64库/Unity/原生推理/画中画兼容性尚待实测，模拟器屏幕捕获仅针对安卓虚拟屏幕；手机音频、相机、锁屏省电和推送另做真机验收。未下载安装模拟器、修改系统/虚拟化或执行产品改造。
- 同步MOBILE_SELF_USE_SPEC、HANDOFF、本记录及work/mod_workspace/docs副本；验证仅文档副本一致，无新包或运行验收。

## 2026-11-14 — 原客户端主动消息与通知静态核对

- 读取原Windows日记未读hook/角色头部及Android角色推送扩展/通知工厂，区分应用内角标、系统状态通知、角色推送和LLM主动消息。确认手机接收路由，不冒称已恢复主动生成服务；Windows未找到完整主动调度。
- 新PROACTIVE_NOTIFICATION_AUDIT专题，同步HANDOFF、本记录和副本docs。纯调查，未发消息/通知、未调用模型、未改运行程序或Android源码；不重跑无关测试，不覆盖历史ZIP。


## 2026-11-14 — 手机版功能核查与独立自用规格

- 新增apk-reverse/MOBILE_SELF_USE_SPEC_20261114.md，记录用户确认的免厂商登录、取消饥饿/充值及订阅门槛、自有API、应用内交流/人物小窗/看屏幕/通知目标，并给出逐项适配与实机验收范围。
- 静态核对小窗为2:3系统画中画；屏幕捕获/截图帧已有客户端链，授权发起入口与视觉理解仍待核全；通知分会话控制、屏幕共享、厂商角色推送。已有余额/每日每小时用量/权益门控，未在Java与英文文案发现独立饥饿机制。接口/文案/关键词不当作启用或运行证明。
- 新增05-evidence/mobile_feature_index_20261114.json和mobile_feature_review_20261114.json：索引13,454个Java，保存31个关键源码哈希/非敏感标记及42条筛选UI文案；未收集账户/密钥/用户数据库内容。桌面经验引用更新到11-14最新记忆/日记/视觉专题。
- 同步HANDOFF、本记录、apk-reverse/STATUS和README、旧SELF_USE_ASSESSMENT补充当前依据，以及work/mod_workspace/docs副本；本轮产物是文档和证据，无新包/依赖/代码/配置/资源修改，不覆盖原XAPK和历史归档。
- 验证仅限文档引用文件与行号范围、证据源哈希、交接副本一致性；无手机安装/运行、麦克风/画中画/相机/屏幕/通知或真实API验收。下一步独立Android副本先验原生基线，再实施免登录与自有交流；通知主动触发和最终运行架构尚待确定。

## 2026-11-14 — 按用户规则拆分LLM主动记忆/每日定时日记、默认LLM图片路由

- 记忆改为标准request_memory_summary工具触发，流式/非流式工具续答，成功本轮后排队，后台只写记忆/摘要；无普通正文触发，无任意工具/参数，后台不宣告工具。日记独立每日时间默认02:00 UTC+8处理前一天，持久进度/积压补做；不写记忆。旧按轮/空闲运行停用。
- 图片总许可保留，默认交当前聊天LLM；独立视觉地址/模型配齐后覆盖，不借用聊天密钥，部分配置明确校验；不自动开摄像头。
- 新memory_tool/test_memory_policy，改engine/archive/model_protocol/settings、原设置/功能清单及两条受影响旧断言。87项最终回归、JS语法、源/部署一致通过；全部生成验证虚构资料/本机假HTTP，无真实模型请求或Token消耗。真实提供方、思考工具兼容及内容质量仍待验收。
- 新MEMORY_DIARY_VISION_POLICY专题，同步HANDOFF、本记录及副本docs；新独立文档ZIP/验证元数据/SHA256在outputs/20261114/memory-policy。按身份部署重启、连接恢复，新开关保持关；备份memory-policy-backup-20261114-200441，含私有数据库快照不入交付。原安装器/解包/DLL/Android未动，无新下载。旧专题/旧ZIP保留为历史。


## 2026-11-14 — 无Token持久整理、日记归档与摘要许可验证

- 新本地会话存档和恢复、持久队列/空闲及跨日触发、限次失败重试/重启回收、滚动摘要/按日日记/精确记忆去重；完整JSON验证后事务提交。自用方案，不冒称原memorizer。
- 原设置增加自动模式、状态/重试、摘要预览/逐版本批准；摘要聊天还需总许可与开关，更新即撤销批准；日记追加撤销单条许可，旧按轮自动与新模式不并发。重置清理对应角色任务防复活。
- 82项最终回归、JS语法、部署资源一致通过；虚构资料/隔离数据库/127.0.0.1假模型HTTP整链，无真实API请求或付费。真实DB迁移前私有备份，按身份重启、实际客户端连接；自动整理和摘要聊天开关仍关。
- 改bridge_engine/http/settings、local_reflection、原生JS、功能清单；新conversation_archive和测试。同步HANDOFF、本记录、新MEMORY_PIPELINE专题及副本docs，日期/来源/验证摘要和SHA256文档ZIP在outputs/20261114/memory-pipeline，不含配置/数据库/令牌/真实用户对话。原安装器/基线/DLL/Android未动，无新下载。
- 未验证：真实模型输出质量/费用/延迟、真人界面使用；未完成语义去重/冲突更正、相关性检索、摘要编辑和存档清理。恢复目录memory-pipeline-backup-20261114-193936；后续有Token再做受控模型验证。


## 2026-11-14 — Android资产与EXE自用方案对照初查

- 只读核对Android Manifest、Java/JNI、Pipecat序列化/WS、角色配置与随包bundle，并参考桌面bridge_protocol/engine、model_protocol、语音缓冲、预算和本地存储；新增apk-reverse/SELF_USE_ASSESSMENT_20261114.md及05-evidence/self_use_review_20261114.json，列明来源、复用边界和后续最小验证顺序。
- 静态确认音频/消息字段子集及部分事件对应，不能照搬Mono补丁；8角色配置不证明全部离线，6个随包Android bundle的角色项仅见Yuki/Nixie，其他catalog依赖未核全。Android明文策略和桌面loopback地址使手机不能直接沿用现配置；未选择或实施最终手机架构。
- 实际运行门控20/20；明确其多项读取旧JSON/日志，非全流程复验。另行实际apksigner验证4个signed split均退出0，重算已签XAPK SHA-256与历史7482effb...38685一致。重数失败JSON为字体4+PlayerSettings1+MonoBehaviour2，更正STATUS字体旧计数3；原因未逐对象复验。README不再声称已可安装，跨平台同名类型不作语义等价证明。
- 同步HANDOFF、本记录、apk-reverse/STATUS与README，以及work/mod_workspace/docs交接文档/新报告。没有改产品执行代码、配置、依赖或二进制，无新下载、模型调用、安装、连接器外发或新发布包/ZIP，不覆盖历史交付。
- 下一步（未执行）：独立Android工作副本与设备启动验收、随包角色/原生推理、Java会话→WS→JNI最小链，再接自有API与原生设置；手机独立运行目标、完整语音/打断、其余角色资源、模型明文及服务端提示词均未验收。



## 2026-11-13 — 记忆/日记自动化与上下文状态再次澄清

- 只读local_reflection、local_store、Session、上下文预算及非敏感配置：自动整理当前关闭；现触发为可选按轮数，不是原版定时/主动记忆。原memorizer服务端触发仍未恢复。
- 明确缺口：持久整理任务/重启补偿/失败重试、语义去重合并、相关记忆检索与滚动摘要；Session历史内存、预算仅裁剪。用户双重发送许可未改，未读真实日记正文，未调用模型或改配置。
- 新MEMORY_AUTOMATION_STATUS专题，同步HANDOFF、本记录及副本docs；没有新代码/新测试/新安装包，既有模拟回归不等于自动机制完整或真实整理质量验收。


## 2026-11-13 — 自然分句/语音预缓冲、WS心跳、文本输入预算及SnowLuma可行性

- 新speech_buffer保留待取模型流任务，不因等待超时取消上游；自然句/逗号优先，450ms可调文字等待与首段PCM预缓冲，完整短回复提前播放。修复断档后突发补发，增加缓冲/断档计时并对齐字幕情绪。原设置增加参数和诊断，保持原窗口；真人听感未验收。
- 原Unity WS增加30秒heartbeat和最近收帧时间，保留应用ping/pong。按身份重启后原Ani连接、3秒帧增量和独立探针传输/应用pong通过；不当作完整播放或长期监控。
- 更正成本结论：没有语义摘要压缩；原6轮和输出256并非输入上限。新context_budget在统一模型边界限制24000 UTF-8文本字节，删除最旧完整轮次，必需提示/当前输入超限前置报错，不新增摘要请求、不启用自动整理；不等于精确Token/价格或图像预算。
- 只读SnowLuma2.4.2源码，找到send_private_msg与X-Signature实现；提取纯HMAC函数固定虚构载荷测试一致。原设置注明客户端accessToken签名与服务端Token分别配置；未读账号配置/登录/实发，不复用其他项目密钥。
- 改bridge_engine/http/settings、原生JS和功能清单；新增speech_buffer、context_budget、test_speech_buffer及两项复核脚本。74项回归、JS语法通过；模拟340ms停顿断档154→0ms，付出约346ms预缓冲；长停顿仍断档。200ms模拟模型+真实本机TTS首音频339/226ms，短回复额外缓冲0。未新增真实网关测量。
- 同步AGENTS、HANDOFF、本记录、新SPEECH_BUFFER_CONTEXT专题及副本docs；新时间戳文档/元数据ZIP与SHA256在outputs/20261113/character-recovery，含验证范围/缺口，不含密钥/配置/数据库/真实用户日志。恢复speech-buffer-backup-20261113-190058，原基线/DLL/Android未动，无新下载。后续真人长回复调参和真实平台验收；高级既有缺口不标完成。


## 2026-11-13 — Android/XAPK 全量逆向（独立目录 apk-reverse/）

- 新目录 `apk-reverse/`，与桌面端 `reverse/`、`work/` 物理隔离，互不覆盖；交叉引用只以只读报告形式存在（`tools/09_cross_reference_desktop.py`）。桌面端源码、配置、桥接本轮未改动。
- 目标 `Animates_1.7.2_APKPure.xapk`：4 个 split，Unity 6000.3.18f1 + IL2CPP + ARM64，包名 inc.animation.animate，versionCode 6974。
- 托管代码：Cpp2IL 识别 metadata v39，104 个程序集 `dll_il_recovery`；dnSpy 逐类型反编译 **9,607 个 .cs**（0 失败）；按类型清单双向核对 missing 0 / extra 0（枚举 14,488 类型，含 4,738 嵌套）。方法级：**10,433 个 ISIL 文件、87,050 个方法**的 ARM64 反汇编。
- Java/dex：jadx 13,454 个 .java（含资源与 AndroidManifest）；baksmali 13,988 个 .smali；smali 重新汇编后三个 dex 的类描述符集合与每类成员计数**完全一致**（唯一差异 5 条 R8 构建元数据字符串，非程序字符串）。
- Unity 资源：13,871 个对象导出，仅 7 个失败且全部定向解释。关键修复：用 Cpp2IL 程序集生成 TypeTree 才能读 IL2CPP 的 MonoBehaviour（1,774 个，原 2,017 个失败）；合并 `globalgamemanagers.assets.split0..7`（恢复 660 个）；按 `m_StreamData` 从内嵌 `.resS` 挖流式贴图（RG16 等）。
- 重打包：`fidelity` 与 `modified` 两种模式均通过逐成员校验（missing/extra/differing 全 0；modified 仅 3 个 dex 不同）；用 build-tools 35 `zipalign -f -p 4` 保持 STORED 属性与对齐；本地 RSA-2048 签名后 4 个 split 全部 `apksigner verify` 通过，产出 `07-rebuild/Animates_1.7.2_signed.xapk`。
- 模型载荷（models.apk，164 MB）：证明是**全局位置密钥流**加密，不是每文件随机 IV——10 个 .model 共享同一 12 字节密文前缀，c2/c5 的 XOR 在 flatbuffer 头部大面积为 0（前 4.9 KB 有 1,833 字节连续为 0）。用 c2/c5 播种的多时间垫做**预测检验**：对齐解密零字节命中 2.3%–22.5%，随机基线 0.39%，平移对照 ≤0.57%，**32/32 全部胜出**。已解出密钥流 1,122,286 字节（5.63%），部分明文在 `06-models/partial-plaintext/`；剩余需从 `libAnimationCPP.so` 提取生成器（入口已定位到 0x5cec0/0x5d94c/0x488b4 调用链）。
- 未完成并已写入 `apk-reverse/STATUS.md`：方法体仍为 `throw null`（60,483/60,530，Cpp2IL 无 ARM64→IL 后端，逻辑以 ISIL 形式存在）；无真机/模拟器安装运行验证（本机无 adb）；厂商签名不可继承；未做 apktool 全量 `res/` 回编译。
- Unity 资源覆盖度补了独立对账：`check_export_reconciliation.py` 枚举 93 个容器的 env.objects，断言 **13,878 枚举 = 13,871 写入 + 7 失败**，无未对账文件；另修正同名组件覆盖缺陷（4 个 `Bloom` 曾互相覆盖，现按 path_id 消歧，1,774 个对象 = 1,774 个文件）。
- 验收门 `apk-reverse/tools/verify_apk.py` → 20/20 PASS；文档 `apk-reverse/STATUS.md`、`apk-reverse/README.md`。

## 2026-11-13 — 全量功能分组、8角色5视图实测、记忆重置与私聊连接器

- 真实首轮TTS约989ms后增加桥接启动预热；隔离200ms模型整链首音频345/211ms，无额外网络调用。保留原local-response-benchmark历史，新增prewarmed独立证据，基准脚本后续使用时间戳文件名避免覆盖旧验收。

- 新26组功能总表及原设置功能核对页，按真实验收/保留/适配/缺失分开；角色8角逐一初始化、5视图原过渡Steady与窗口尺寸实测，恢复原角色视图；操作等待原生回执，修正仅模式变量变化的过早成功。
- Telegram自有Bot私聊轮询/白名单/独立上下文/持久偏移及原managed-bots状态和深链接口；QQ OneBot签名HTTP事件/白名单/去重/私聊发送回执，新增原窗口连接器配置。默认关闭，无真实平台外发，真实账号/群聊/多媒体未验收；失败不盲目重试，存在崩溃丢回复窗口，已写明。
- 原重置记忆计数与删除端点接本地软删除、版本快照及对应角色会话清理，保留日记模板；保留原确认弹窗，未对真实用户数据执行重置。未知接口501，杜绝空JSON假成功。新API/连接器不回显密钥、不读桌面对话或私有记录。
- 修改bridge_engine/http/settings、local_store、native helper/JS/CSS；新增native_control、telegram_connector、onebot_connector、client_features、两组测试、真实原生复核与文档脚本。65项mock回归、JS语法及11项IL通过；按身份部署重启。恢复feature-closure-backup-20261113-171904，原基线未动，无新下载。
- 同步AGENTS、HANDOFF、本记录、新CLIENT_FEATURES_CLOSURE专题及副本docs；新文档/元数据ZIP与SHA256位于outputs/20261113/character-recovery，不含配置/数据库/原始日志，非完整安装器。真实模型两条复测首字6069/1628ms、首音频7071/1654ms，实际模型选择excitement并在Unity执行。新增读取网关模型列表。早先连接失败后本轮已恢复，不保证稳定；剩余视频/视觉/自然打断/搜索/电脑控制/独立安装和真实平台连接不标完成。


## 2026-11-13 — 真实延迟定位、本机低延迟语音与原生语义特效

- 最终启动发现bridge_runtime.ps1仍要求旧诊断版本5；备份后同步到6，再次真实启动并连接成功，修正本轮版本兼容遗漏。
- 真实API请求在连接阶段失败；直连、局部代理及保留TLS的真实IP测试均未取到模型响应。最后网关和ASR地址均连接超时，早期ASR401表明链路波动；不把Fake-IP本身当故障、不改全局网络、不伪造模型速度。
- 新常驻本机微软TTS，内存PCM，现配置切windows，保留Edge音色可切回。独立短句冷534ms、热11/9ms；200ms模拟模型+真实语音+原协议整链首音频1300/216ms，仅证明本地链路。在线失败60秒兜底、配置变化重试、3秒连接与模型8秒连接限制，原设置显示实际来源和网络错误。
- 恢复原effect.start，角色白名单/同次LLM内部情绪标记/流式剥离/语音段对齐，无额外分类请求。原设置新增开关与特效预览；真实Ani三种特效进入Unity活动列表后清空；不宣称全部角色或模型语义质量已验收。
- 改bridge_engine/http/settings、WindowsLiveSTT、原生helper与JS；新expression_stream/character_effects、WindowsTTS、独立编译、整链基准与测试。修复重复关闭导致识别子进程回收被取消；最终57项回归无泄漏警告，JS语法及11项IL通过，按身份重启。恢复目录runtime-depth-backup-20261113-162744，原基线不动。
- 同步HANDOFF、本记录、新专题RUNTIME_DEPTH_LATENCY及副本docs；新文档/元数据证据ZIP和SHA256位于outputs/20261113/character-recovery。配置/数据库/原始日志不打包，无新模型或依赖下载；不是完整安装器。下一步实际网关恢复后真人提速与情绪验收、用户补云端ASR密钥；视觉/视频/QQ/Telegram/搜索/电脑控制未完成。


## 2026-11-13 — 云端识别准备、分段耗时、口语过滤及18项功能核对

- 用户云端优先，密钥晚些自行填写。核对官方SenseVoiceSmall免费价格及转录协议，在原设置新增一键预填；准备Azure短音频REST/16kHz单声道/错误处理。当前配置仍Windows，不复用聊天密钥或擅自付费。可选本机临时字幕+云端最终识别，修复临时结果跳过云端的问题。
- 现场既有三次成功对话首字4.2–4.9s、首音频8.1–11.3s；发现播放反压混入模型完成计时并修复。新增首句、TTS请求自身、合成总耗时、音频时长及松开后识别计时，原设置可查看；首段14→8字。两次独立Edge测试连接失败，未完成提速真人验收。
- 全局提示词保留原文追加口语约束；新增conversation_text清理字幕/TTS的Markdown标记、链接URL、emoji及可识别动作旁白，保护跨分段标记，保留普通括号事实。不是完整Markdown渲染器。原音频动画推理保留；语义情绪/气泡对应未验证，不伪称已接完整。
- 原菜单/设置/协议与现场反馈分层核对18项：8项基本路径已确认、6项部分/待验收、4项关键链未完成；不是原版等价覆盖率。Windows透明窗口未被UI工具列出，没有假称已点遍界面。细项见SPEECH_LATENCY_FEATURES_20261113。
- 本地基准环境在G盘，sherpa-onnx/core2.0.1、psutil7.2.2已装；下载与其他依赖不完整，已停止，不作RTF/CPU/精度结论。发现pip默认C盘缓存后，确认归属的18文件共21594137字节及6个临时目录已迁移G盘；安装脚本固定PIP_CACHE_DIR/TEMP/TMP到G盘，AGENTS和gitignore同步。
- 修改bridge_engine/http/settings、native JS、实际本地配置（不打包），新增conversation_text、test_speech_quality、隔离安装/文档脚本。源码及部署资源有speech-speed-backup-*，未动DLL和基线。53项mock回归与node语法通过，客户端/桥接核对身份重启并重新连接；云端密钥/准确率、新版首响、语义情绪和高级功能未验收。
- 同步AGENTS/HANDOFF/CHANGELOG、专题与副本docs；独立文档/证据ZIP及SHA256在outputs/20261113/character-recovery，不覆盖历史包。下一步用户填云端密钥，按新计时现场比较，再处理高级链缺口。

## 2026-11-13 — 原版提示词优先，复核日记/记忆触发证据

- 按用户要求在 AGENTS 中固定“有证据的原版提示词/流程优先”，自制模板须标明来源；不将界面文案、示例或服务器输出当提示词。现有六轮整理明确为替代实现，默认关闭，本轮不修改当前配置。
- 核对 diary.ts、useDiary.ts、记忆卡 App/markers、PipecatConversationController 和 AccountService；有服务端 memorizer/conversation flush 线索及引导记忆卡确认流程，没有恢复服务端调度或生成模板。不能从时区、天数或30秒缓存推出每日生成，也不能确认 LLM 主动写长期记忆。Android 1.7.2 不完整方法仅作旁证。
- 有界检索导出文本（Windows2633、Android31文件）未命中所列提示词/生成关键字，非全部二进制与服务端排除证明。范围、限制、证据路径和下一步见 ORIGINAL_PROMPTS_FLOW_20261113.md。
- 用户最新确认原绿色连续麦克风有字幕且自动回复；更正此前待验收结论。识别准确率、长时稳定性、自然打断仍未验收，半双工限制保留。
- 影响文件：AGENTS、HANDOFF、CHANGELOG、MODEL_MEMORY_AUDIT 增补及新专题；同步 work/mod_workspace/docs。纯调查/文档，没有运行逻辑修改、重启或新增付费调用，不重建 DLL、不重跑48项测试。新增 outputs/20261113/character-recovery/Animates_original_prompt_audit_docs_*.zip 及 SHA256，不覆盖历史包；下一步取得可溯源服务端实现后再接入原模板/触发。

## 2026-11-13 — 接原连续语音开关，复用日记并补自有记忆整理

- 用户确认PTT临时字幕可见但准确率不足；原绿色连续麦克风无识别。查明原持续PCM被PTT桥接忽略。原helper同步开关/静音/重连，补本地20ms能量分句、预录/停顿、实时识别、原speaking事件及字幕窗保留；角色发声期间暂停识别，半双工/真人未验收。API页可调VAD参数。
- 真实合成整链发现静音覆盖RMS导致有临时字仍被拒绝，改用本段音量快照。原二进制PCM→VAD→实际Windows STT→一次mock回复通过；没有真人音频/网络模型调用。
- 找到原WebUI diary.ts关于服务端memorizer/relay.ts注释，纠正“总结完整在客户端”假设；原云端LLM/STT/TTS/视觉型号未确证，Whisper订阅词不作识别器证据。MODEL_MEMORY_AUDIT记录来源/缺口。
- 接本地原日记read/summary、已读/想法/日期统计；新增local_reflection自有整理，当前会话手动或默认关闭的自动生成（6轮），默认仅存本机、角色隔离/去重/JSON验证原子保存。日记/记忆模板开放编辑；不读取既有记录发模型，仍保留双发送许可。不是恢复原厂memorizer，也不是完整长期记忆/配图。
- 修改continuous_voice.py、local_reflection.py、local_store.py、bridge_engine/http/settings.py、native helper/页面、patch/verify与测试。DLL/WebUI和SQLite有本机恢复快照，未改出厂基线。修正补丁只匹配call而非分支目标，新增全方法IL栈检查，未跳过校验。
- 48项本地回归、10项隔离原生契约、11项IL检查通过。连续整链合成通过；用户现场连续语音、整理入口/质量待反馈。无额外自动付费请求。同步HANDOFF、CHANGELOG、专题、副本docs与新文档ZIP/哈希；没有新完整安装器。

## 2026-11-13 — 保留原语音输入窗，接入本机实时字幕

- 用户确认打字与等待动作均正常；新的反馈是松开后输入窗隐藏，识别结果不可见。本轮仅修改HandlePTTInput长按释放路径：SendHideInput→原SendShowInput(text)，保持原窗口与关闭行为。
- 新增WindowsLiveSTT与C#可定位PCM流，在原音频到达时本机异步识别；临时字幕只预览，松开最终正文只提交一次，失败/空值回退整段识别。原输入区500ms刷新、长句换行/滚动。可选API识别未改成流式。
- 修改bridge_engine.py、windows_stt.ps1、新windows_stt_live.cs/windows_live_stt.py、LocalActivity.cs、patch/verify脚本、local-input.js与测试。DLL保留interaction-fix-backup-*，仅重启核对身份的改造进程，出厂基线不动。
- 34项mock回归、6项隔离原生契约、10项IL检查通过；真实合成音频按时分块，结束前9次临时字幕、首条约2024ms，最终识别正确；没有访问真人麦克风/网络，没有额外自动付费请求。新窗口保留/真人流式仍待用户核对。
- 同步HANDOFF、CHANGELOG、VOICE_FEEDBACK专题与副本docs；outputs/20261113/character-recovery提供新文档证据ZIP和SHA256。没有发布完整新安装器。下一步核对原窗字幕与其他PTT入口，其余未实现功能保持原结论。

## 2026-11-13 — 分离打字与等待动作，补偿低音量识别

- 按最新用户反馈更正：仅说话有动作，文字输入及发送后等待尚未通过。typing.stop改发独立local.typing，不再覆盖local.activity；原生检查自有参数被自动复位后补触发，优先已有listening/phone，保留原动画控制器和语音接管。
- Windows STT加入最高24倍受限音量补偿，近静音不放大；正常合成和降低20倍音量均实测得到相同中文识别。部署后一次现场录音recognized，后续audio_sent，原生动作状态链完整；内容准确性及实际听感待用户确认。不伪造正文、不额外自动付费调用模型。
- 修改LocalActivity.cs、bridge_http.py、bridge_engine.py及回归/合成/契约测试，更新证据打包脚本。保留interaction-fix-backup-*二进制；仅重启核对身份的改造客户端及桥接。
- 33项Python回归、5项隔离动作状态检查、9项IL检查通过。隔离契约不代表Unity视觉验收；真人语音、文字等待动作和各视图仍待现场核对。
- 同步HANDOFF、CHANGELOG、INTERACTION_STATE专题与副本docs，发布outputs/20261113/character-recovery内带哈希文档证据ZIP；没有完整新安装器。下一步核对实际文字动作及原麦克风输入。

## 2026-11-13 — 独立调查 Z60 Ultra 手机备份恢复可行性

- 输入为 H:/Z60Ultra_userdata_raw、公开媒体备份及同盘旧归档，只读检查；未连接/刷写手机，未修改原始镜像或 Animates/REA 产品代码。
- 公开备份双方各可读取 2,802 文件/449,055,821 字节；2,573 图片实际解码，另存 39 张去重大图，核对为主题/壁纸/预览资源。未恢复个人相机照片、文档或记事本。
- 两份 64 MiB metadata 全文件哈希一致，识别历史 inode/目录项及密钥封装；实际解开 A/B vendor_boot ramdisk，fstab 明示 FBE、metadata encryption 和 wrappedkey_v0。未验证旧 blob 与 userdata 匹配或恢复出厂后原机可用。
- 分布抽样中5个JPEG短签名进一步解码均失败；顺序扫描最后保存前9.26GB（3.88%）后停止，未完成全盘哈希/carving。短签名不是有效文件证据。8.68GB救援.7z无法直接打开，8MiB分布样本全零，不断言全文件为空。
- 影响文件/产物：outputs/20261113/z60-recovery 下报告、只读分析脚本、JSON/CSV、图片核对页及隔离 tools；lz4 4.4.5、Pillow 13.0.0、7-Zip 26.06 均仅位于独立工具目录。同步根 HANDOFF、本记录和独立报告；因本任务独立于产品，没有同步客户端内 docs，没有产品发布包。
- 下一步：用户确认原机恢复出厂或格式化过；保全原机，评估旧硬件密钥与系统环境。即使 metadata 层恢复，CE 凭据仍可能阻断。当前没有已验证的离线解密成功方案。完整范围与证据见 outputs/20261113/z60-recovery/RECOVERY_REVIEW_20261113.md。

## 2026-11-13 — 修复真实模型切换与连接恢复，清点8角色并接入本机识别

- 用户确认此前窗口缩放/最大化正常；本轮再确认模型真正切换和文字回复。
- 清点 CharactersBuildConfig、catalog、bundle，确认8个Windows64角色，CAB依赖清点无缺失；9个补充bundle保真复制到副本，原件保留。新增 audit_characters.py、stage_character_bundles.py 和静态清点证据。
- 修复此前停用Sentry造成的运行回归：PerformanceTracerProvider改用原NoOpPerformanceTracer，避免场景/语音/中断抛错。实际Ani场景初始化通过，用户真正模型切换通过。
- 增加原客户端内LocalRuntime：Addressables本地映射、桥接按需启动/健康/重连、空角色目录刷新、实际场景快照；不安装全局任务。直开EXE和停止桥接后的自动恢复均实测通过；stop/reload核对原生进程归属。
- 加“角色 / 视图”入口，使用原CHARACTER_CHANGED/SET_VIEW_MODE；用户先反馈未见新选项，改为内容哈希资源URL。右键四角加亮、菜单关闭后保留8秒，沿用原缩放/保存链。最新入口/拖拽待验收。
- 用户授权传统微软STT；检测到本机zh-CN识别器，新增windows_stt.ps1和配置选项，已启用，无需API。合成中文音频实际识别成功998ms，不访问麦克风/网络；真人完整链待验收。原输入窗加入连接/识别提示。
- 验证：28项本地回归通过，JS语法、DLL补丁/IL检查及运行证据；用户现场文字请求使用自有API，没有代理额外付费模型验收。新证据/文档包 outputs/20261113/character-recovery；无新完整安装器。
- 同步AGENTS、HANDOFF、RECOVERY_REVIEW、CHANGELOG、副本docs；下一步真人STT/视图/四角验收及未完成的连接器/视觉功能。

## 2026-11-13 — 独立调查 Z60 Ultra 手机备份恢复可行性

- 输入：H:/Z60Ultra_userdata_raw、公开媒体备份及 2026-08-20 归档，只读检查；未连接/刷写手机，未修改原始镜像或 Animates/REA 产品代码。
- 实际验证：公开备份双方均可读取 2,802 文件/449,055,821 字节；2,573 图片全部解码，另存 39 张去重大图，核对为主题/壁纸/预览资源。无个人相机照片、常见文档或记事本数据库恢复结果。
- 两份 64 MiB metadata 完整哈希一致，识别历史 inode/目录项及密钥封装；实际解开 A/B vendor_boot ramdisk，fstab 明示 FBE、metadata encryption 和 wrappedkey_v0。未证明 blob 与原 userdata 匹配或恢复出厂后原机可用。避免把 SPOR 旧文件名误判成 Keymaster 文件缺失。
- userdata 分布抽样、5 个 JPEG 短签名进一步解码均失败；另顺序扫描最后保存前 9.26 GB（3.88%）后停止，未完成全盘哈希/文件 carving。短签名计数不等于有效文件。8.68 GB 救援 .7z 无法直接打开，8 MiB 分布样本全零，不能断言全文件为空。
- 影响文件/产物：outputs/20261113/z60-recovery 下报告、只读分析脚本、JSON/CSV、图片核对页和独立 tools；新增隔离依赖 lz4 4.4.5、Pillow 13.0.0，7-Zip 26.06 仅解包本地。同步 HANDOFF 与本记录；未修改客户端内 docs，本任务与产品交接范围独立。没有产品发布包。
- 未验证/下一步：用户确认原机恢复出厂或格式化过；需保全原机，评估旧硬件密钥可用性和匹配系统环境；CE 凭据仍可能阻断。当前无可验证离线解密成功方案。详情及验证依据见 outputs/20261113/z60-recovery/RECOVERY_REVIEW_20261113.md。

## 2026-11-13 — 原设置集成、窗口操作、思考参数与媒体适配准备

- 发现单独重载桥接后角色未自动恢复连接，已通过精确重启恢复；API 页增加调用原 RECONNECT_NOW 的“重连角色”，按钮现场效果待验收。
- 撤销自动打开独立浏览器的产品路径，原 settings WebView 增加 API/语音、提示词、日记、记忆底部入口，走原 nativeApiFetch；用户确认选项卡及配置读取正常。
- 拆分桥接为 settings/protocol/engine/http 和 local_store，加入流式模型→分句 TTS→有序音频队列、取消、错误与时延。SQLite 手工日记/记忆、角色提示词和双许可过滤落地；原 diary 路由读同一数据。
- 对照原缩放/WindowControls：增加原设置标题区人物 +/-、收起/恢复，复用原 OnResizeEnd；HandleChannel 扩展原生窗口收起、工作区最大化/还原。新增 LocalWindowActions.cs、patch_window_actions.ps1，修改副本 DLL，保留 window-fix-backup-20261113。效果待用户验收。
- 模型档案按基础地址＋模型隔离，区分 DeepSeek thinking 与 reasoning_effort 兼容协议，增加预算和空正文错误；当前 DeepSeek 设为不思考，其他模型不继承。
- 用户暂无视觉/STT 服务，先准备独立地址/模型/密钥/开关，默认关闭；PTT WAV multipart 和按轮附图适配，本轮仅 localhost mock。未配置讲话时增加解释性提示、无正文/超预算记录，新增无正文/密钥的输入统计。
- 先前关闭选定更新/特性轮询/遥测初始化，禁启动远程 catalog 更新；不是完整厂商网络移除。Yuki/Nixie 本地目录已准备，实际切换未验收。
- 修复 Windows PowerShell 读取无 BOM UTF-8 配置失败，改显式 UTF-8 并隐藏异常正文。修复前诊断曾回显凭据，建议用户轮换；不将凭据装包。
- 验证：25 项本地测试通过，JS 语法通过，Windows PowerShell 5 helper 编译/补丁和精确客户端重启、boot/WebSocket 通过。无新增付费模型测试。没有完成窗口现场/真实 STT/视频/字幕/打断验收。
- 更新 AGENTS、HANDOFF、专题 NATIVE_REBUILD_20261113；旧 HANDOFF 存历史，不覆盖旧包。同步副本 docs，证据与文档包位于 outputs/20261113/native-rebuild；没有发布新完整安装器。
- 下一步：原窗口与文字回复验收，继续视频接口/角色/连接器迁移；QQ/Telegram、搜索、电脑控制尚未实现。

## 2026-11-12 — 修复启动误报、文字协议与语音转换（声音已通，字幕未显示）

- 实际启动并核对 `work/mod_workspace/Animates.exe`；用户确认角色和右键打开的文字输入框可见。原先“全部实际可用”的表述证据不足，以本条及专题复核为准。
- 发现客户端真正发送的是二进制帧内 `send-text/data.content`；旧 `bridge_server.py` 全部忽略二进制输入。补齐 Message 帧解码和文字转发。
- 用户发送后日志实际出现文字接收和 LLM 回复；后续 ffmpeg 转换实际超时。最终改用进程内 miniaudio（线程解码），移除该桥接对 ffmpeg 的转换依赖；添加超时、处理阶段与不含正文/密钥的 `/health`。默认关闭自动问候，避免把固定问候当成模型成功。
- 新增 `work/start_mod.ps1`、根目录 `启动Animates自用版.cmd`，更新副本启动 BAT；核对服务身份、DLL/配置端口一致、客户端路径、启动状态与 WebSocket，超时明确失败。新增范围受限的 stop 脚本，替换按名称/端口杀进程的 BAT。
- 旧 18080 桥接无响应且终止后仍被系统列为监听；未修改其他应用/系统设置。使用空闲 18081，同步改造副本 Config.Runtime.dll、配置和补丁脚本端口；原出厂基线保留。
- 相关原件已备份到本地 `work/startup-fix-backup-20261112/`；包含本地配置，已加入忽略列表，禁止装入交接包。配置密钥未输出。
- 验证：`work/test_bridge_protocol.py` **5/5 通过**（模拟模型/TTS）；PowerShell 启停脚本语法通过；此前启动器实测核对并复用现有改造进程、连接本地桥接，端口迁移后的运行结果见专题报告。
- 实际语音验证：Edge-TTS→miniaudio 生成 89,856 字节 PCM，24kHz/16-bit/单声道；用户随后确认文字发送后“没有字幕，有声音”。回复声音已通，字幕仍未显示，动作同步未做视觉验收。
- 新增依赖：miniaudio 1.73、cffi 2.1.1、pycparser 3.12，已记录 `work/bridge-requirements.txt`。补齐启动 PID 图像路径延迟出现时的身份等待，停止脚本按 UTC ticks 比较创建时间，避免 JSON 日期格式差异误判。
- 未验证/未完成：字幕显示、口型/动作同步视觉验收、麦克风 STT、服务端完整打断、完整停启及安装包。没有重新制作可发布的产品二进制包。
- 同步根文档、`work/mod_workspace/docs/` 和本轮配套文档包；专题：`reverse/00-report/STARTUP_VERIFICATION_20261112.md`。
- 根目录一键 CMD 已实际执行通过并复用现有改造进程；修复其 Windows PowerShell 环境缺少 Get-FileHash 的问题，改用 .NET SHA-256。完整退出/冷启动循环仍未为测试执行。

## 2026-11-12 — 完成去登录与直连 DeepSeek-V4.1-Flash 改造，产出一键启动版本

- **独立副本与补丁落地**：
  - 严格保持 `work/extracted/` 出厂基线不变，在独立工作目录 `work/mod_workspace/` 中操作。
  - 编写并执行 `work/patch_dlls.ps1`，利用 `dnlib` 对程序集进行精确二进制修改：
    1. `Config.Runtime.dll`：`BuildConfig.ApplyOverrides` 中 API BaseUrl 修改为 `http://127.0.0.1:18080`；
    2. `Assembly-CSharp.dll`：`LoginService.get_HasStoredAuth` 强制返回 `true`；
    3. `Assembly-CSharp.dll`：`LoginService.get_IsOnboardingComplete` 强制返回 `true`；
    4. `Assembly-CSharp.dll`：`LoginService.LoadAuth` 默认注入 `("local_bypass_token", "local_user")`；
    5. `Assembly-CSharp.dll`：`WindowsUIController.HandleAuthInvalidated` 清空，避免任何 401 踢回登录窗逻辑。
  - 通过反汇编 CIL 指令对补丁后 DLL 进行了 100% 验证比对。
- **本地 Bridge 协议与模型服务**：
  - 搭建独立 Python 运行环境 `work/bridge_env/`（内置 `aiohttp`、`websockets`、`edge-tts`）。
  - 实现 `work/bridge_server.py`，监听独立端口 `18080`：
    1. 响应 `/api/voice/session` 返回本地会话凭据与 WebSocket 地址；
    2. WebSocket 服务端对接 Unity，建立 Pipecat 二进制帧协议兼容层（包含 Protobuf Varint/Length-delimited 帧序列化，已通过客户端 `Deserialize` 反向比对通过）；
    3. 串接 `https://api.example.com` 的 `deepseek-v4.1-flash` 大模型，配合 Edge-TTS 与 `ffmpeg` 实时生成 16kHz 16-bit Mono PCM 音频流驱动角色动画。
- **一键运行与交付**：
  - 生成 `work/mod_workspace/启动Animates自用版.bat`，一键拉起本地 Bridge 守护与客户端主程序，跳过登录界面直接进入桌面桌宠模式；
  - 配套提供 `停止桥接服务.bat`。
- **未验证事项**：当前尚未执行图形桌面环境下的真人交互长对话、打断手感与摄像头预览测试。
- **下一步**：双击体验桌宠运行，根据交互表现微调对话提示词与 TTS 语速。

## 2026-11-12 — 验证自有 DeepSeek API 连通性，明确对接模型

- **实际验证通过**：
  - 测试 `https://api.example.com` 网关，列出支持模型清单：`['deepseek-flash', 'deepseek-v4-pro', 'deepseek-v4.1-flash']`。
  - 针对用户指定的 `deepseek-v4.1-flash`（ds4.1f）完成对话实际调用测试，耗时 < 3s，正常输出中文回复。
- **凭据合规与安全**：
  - 严格遵守 `AGENTS.md` 规则，API 密钥脱敏为 `sk-...cbf4`，不写入公开文档、版本库与交付包，仅供本地 Bridge 服务读取。
- **下一步**：按《去登录与自有 API 路线复核》规划，在独立工作副本中准备可复跑的 DLL 补丁脚本与第一阶段独立端口协议桩。

## 2026-11-12 — 独立复核去登录与自有 API 方案，补充实施约束

- 新增 `reverse/00-report/DIRECT_API_PLAN_REVIEW_20261112.md` 并同步 HANDOFF：明确当前仍是静态分析，未交付免登录 DLL 或真实 API 闭环。
- 对照源码发现：启动无条件初始化 Electron UI；仅固定认证判定不补齐 token；401 经 SessionService、ConversationController、UI 回调处理；音频处理依赖响应 ID 和状态。补充跨层改造及分阶段验收要求。
- 实测本机 127.0.0.1:8000 已被 PID 15692 监听，不能作为 Bridge 的静默默认回落目标。
- 限定验证范围：仅源码阅读与端口查询，未改 DLL、未启动客户端、未调用 LLM/TTS、未新建安装包；原基线与历史交接 ZIP 保留。新报告不在旧 ZIP 内，当前以根文档和本轮报告为准。
- 下一步：在副本中验证可复跑补丁，先完成冷启动、独立端口握手和固定音频/动画链，再接真实模型与 TTS。

## 2026-11-12 — 明确自用去登录与仅直连 API 改造路线，完成代码改造点定位

- **决策确定**：根据用户指令，自用版本确定**彻底移除登录系统**，客户端**仅支持直连自定义 API 端点**，不再保留厂商登录与账户绑定逻辑。
- **静态代码改造点精确定位**：
  1. `LoginService.cs`：`HasStoredAuth` 与 `IsOnboardingComplete` 强制为真，避免启动调用 Electron 弹出登录窗。
  2. `WindowsUIController.cs`：开机默认常驻 `AppData.UIMode.Compact`，跳过 `Hidden` 登录遮罩。
  3. `PipecatSessionService.cs`：解除 401 Unauthorized 清空 Auth 踢回登录窗逻辑。
  4. `BuildConfig.cs`（`Config.Runtime.dll`）：重定向 API BaseUrl，预留外置配置文件（如 `config.json`）读取逻辑，实现无侵入指向本地 Bridge / 自定义服务端。
- **环境清点**：确认本地存在可用的 Python 3.14 (`G:\Hermes\tools\python-3.14.9+20261021-win32-x64\python.exe`)、`uv`、`node`、`ffmpeg` 以及 `dnspy-worker` 逆向工具集，完全满足 DLL 补丁和本地服务编写需求。
- **验证情况**：基于反编译 C# 静态链路分析；尚未修改二进制 DLL，保留 `work/extracted/` 出厂基线。
- **下一步**：建立独立工作目录，制作去登录与 API 重定向的测试 DLL 副本，并搭建本地最小 API/Pipecat 协议响应桩。

## 2026-11-12 — 建立交接与文档同步规则

- 新增根目录 `AGENTS.md`，要求每轮更新同步交接文档、记录验证范围，新发布包携带文档或配套文档 ZIP。
- 新增 `HANDOFF.md`，汇总自用 API/多模型目标、当前文件、已验证事实、模型与音色、情绪/打断代码、工具环境、缺口和下一步。
- 汇总此前本次聊天中已实际完成的复核：552 个原包/解包/新 EXE 文件一致；客户端 ZIP 文件比对一致；新 EXE 为 NotSigned。
- 补充工具使用限制：`repack.py` build 未传播内部 verify 失败返回码，旧 roundtrip 脚本主要打印结果；不据进程退出 0 认定通过。
- 配套交付 `outputs/20261112/Animates_handoff_docs_20261112.zip`；含当前三份根文档、完整性复核报告及必要验证摘要。既有二进制保持原样。
- 验证：本轮检查文档引用目标存在、文档包与源文件内容一致；结果写入同目录 `handoff-docs-verification.json`。
- 未验证：安装、启动、登录、真实会话、动画推理、打断效果、离线运行；本轮没有实施自有 API 改造。
- 下一步：先完成自有模型/TTS 音频进入现有动画入口的最小验证。

## 2026-11-12 — 前期复核与资源补查（汇总此前执行）

- 生成 `reverse/00-report/COMPLETENESS_REVIEW_20261112.md`，修正旧报告对版本、源码可编译性、模型解码和安装验收的过强结论。
- 新增 `reverse/06-rebuild/audit_delivery.py`；生成原包/解包/重封装逐文件哈希证据、客户端文件 ZIP 和摘要。
- 新生成 `reverse/06-rebuild/Animates_repacked_20261112.exe`，552 个载荷文件校验一致，未安装；签名检查 NotSigned。
- `outputs/20261112/Animates_client_files_20261112.zip` 包含原客户端与已有 9 个补充 bundle；未完成离线资源注册。
- 新增 `work/inspect_ani_audio.py`；为补查在 `work/audit-python-lib` 安装 UnityPy（本地分析用，非产品依赖）。两个 Ani bundle 的 AudioClip 都为 0，证据见 `outputs/20261112/ani-audio/inventory.json`。
- 查看情绪枚举、音频驱动动画和连续模式打断代码；只形成静态观察，没有声称功能现场通过。
- 未完成：主程序集和前端完整构建、Unity 工程恢复、原 Ani TTS 音色恢复、独立后台与自定义 API/多模型接入。
