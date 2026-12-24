# Animates 自用改造交接与现状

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


## 当前Windows：语音分句/预读与动态缓冲已实验并更新（2026-11-16）

当前依据：[连贯性实验与选择](reverse/00-report/SPEECH_FLOW_EXPERIMENTS_20261116.md)。采用融合：完整分句优先、短开场合并、词典词界兜底和6字符尾窗；按实际已备音频起播，目标1200ms、最多等900ms，文字等待仍450ms。音频足够不再固定多等450ms；无LLM分词/额外摘要调用，不修改语速或裁剪波形。原API/语音页可填推荐参数或完整回退legacy/reserve0/固定450后保存。

每种方案72组固定输入（共288次）比较：旧/加长固定延迟的已标注切词均36，词语/融合0；分段总数旧153、激进词语159、融合123，短段24→6。这是含极端用例的固定回放，不是线上错误率。近似串行时序模拟另标范围；9次真实桥接/固定PCM中，长首段额外等待201→0ms，200ms首段/950ms后文停顿的报告断档299ms→未报告，1.8秒长停顿仍有700ms，不能宣称全部不卡。

14次真实百炼TTS实验（无新增LLM/STT）：8次波形测量不支持裁剪（最多省10ms），4次实际旧/新分句A/B音频供试听，2次新策略固定模型→真实TTS→原PCM帧通过（40帧188160字节，首段2560ms、等待0，未报告断档）。965ms首音频来自固定文本发生器，不当真实LLM指标；人工听感/口型/所有未知词仍未验。125项完整回归197.387秒、JS语法及6项既有DOM契约通过。

新增speech_words使用jieba==0.42.1、HMM=False，平均约0.152ms/100字符边界检测，一次初始化预热；依赖/字典/缓存全G，无GPU/新模型下载。修改speech_buffer/Engine/Settings/原设置/依赖清单，实验工具与恢复见专题；其他配置及两原DLL不变，不改Android。备份work/speech-flow-backup-20261116-122417，启动work/start_mod.ps1；部署8976/18081/诊断6、1客户端，client-20261116-124354.log，JS缓存25a038051d57。规则/交接/变更/专题/功能清单及副本docs同步，outputs/20261116/speech-flow为带固定试听音频/离线wheel的增量代码与文档包，不是完整安装器，不含用户录音/Key/DB。

## 12:35 手机百炼真实链路与原页面交互补验（2026-11-16）

原版UI新工程的Android UID内百炼真实TTS/STT、前台AudioTrack播放、首块后取消及Keystore导入十项通过；固定合成句、未读真人麦克风/用户历史。QA与探针UID已卸载，主v9未变。原许可证页展开/收起与实际返回回调通过，错误标签假设失败保留。新增独立engine快照/实时传输适配，依赖均G盘校验；原JNI口型、真人听感、边合成边播放、全原导航尚待。当前依据[原版UI与语音恢复](apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md)及[新工程检查点](work/android_original_ui/CONTINUE_20261116.md)。697413仅20MB语音探针，旧offline文件名与网络许可差异已在报告明确，非正式发布，无新交付ZIP。


## 当前Windows：百炼TTS/STT已接入并真实验证（2026-11-16）

依据：[百炼语音接入报告](reverse/00-report/BAILIAN_SPEECH_20261116.md)。现用TTS为qwen3-tts-flash-realtime、Cherry系统音色，STT为qwen3-asr-flash，均启用、北京域名已实际可用；Key仅本机tts_api_key/stt_api_key，聊天模型/Key及其他非语音配置逐项核对不变。未克隆音色，未改Android/厂商账户或原基线。

原设置“API/语音”已增加百炼来源、预填配置和协议提示。TTS使用专用WebSocket接收24kHz PCM，仍逐句收齐后沿用原缓冲/音频帧/角色链；语速暂为模型原速0，不把首个云端包等同扬声器已播放。STT使用音频输入chat/completions，停顿/松开后返回最终文本；原微软临时字幕和TTS失败60秒回退保留，状态区分实际provider。更换模型也退出旧回退冷却。

固定文本真实TTS1240ms/音频3680ms，真实ASR521ms识别正确；原PTT/连续VAD→真实ASR→固定测试回复→真实TTS→原PCM帧两链通过，禁止微软回退。119项完整回归112.085秒、最终6项相关保护回归1.187秒、JS语法及6项既有DOM契约通过。实际客户端另提交1条标注接口测试的固定请求（正式档案有该测试轮、不触发记忆），现有LLM首字2684ms、TTS881ms、首音频发送3566ms、audio_sent且实际provider=bailian；不把固定LLM协议测试计时当真实对话延迟。

部署桥接10588/18081/诊断6、1原客户端连接，日志client-20261116-121354.log，页面缓存6cc7d4287e7a；DLL/资源/Android不改，无新SDK/依赖/模型下载。真人麦克风/听感/口型可视、云端实时听写/全双工、长时稳定性和音色克隆尚未验。修改入口bailian_speech/Engine/Settings/原设置JS，备份work/bailian-backup-20261116-120425（含私有配置，不交付），启动work/start_mod.ps1；测试证据和恢复见专题。源、规则/交接/变更、专题及副本docs同步，outputs/20261116/bailian-speech为无密钥的时间戳增量源码/页面/文档包，不是完整安装器。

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

## 当前手机复核：换装未接UI，截断回复与重入取消问题待修（2026-11-15）

当前调查依据：[手机换装与业务复核](apk-reverse/MOBILE_WARDROBE_BUSINESS_REVIEW_20261115.md)。v3八角色默认加载通过不能扩大成换装通过。本轮实际解出最终15个Android包的8集合/20个Outfit对象：登记13衣服，找到12衣服＋8独立发型；Nixie第二件仅登记未找到对应对象，其余匹配。当前Java界面/NativeRuntime未接changeCloth/changeHair、换装回执或外观持久化；所有组合仍未穿戴验收。

新增B1已用已安装APK实际ApiClient在Android app_process＋本机合成服务复现：SSE/JSON的finish_reason=length均回complete，UI源码随后按普通完整轮保存/报完成，未提示截断。B2静态确认onNewIntent无条件取消当前请求/清partial，不恢复已提交问题；不是所有后台返回必然中断，该UI场景未实测。R1场景失败只改提示、不清加载标志/无超时重试，是否无后续复位回调而卡住仍待故障注入。三项均未修复，不因此前19项/八角色验收而称逻辑无问题。

当前提示词仅通用陪伴模板＋角色名、最多30轮本机历史/默认6轮上下文，无角色专属人设恢复、长期记忆日记或手机语音/PiP/屏幕通知等。建议先修B1/B2、验证R1，再接原JNI换装及保存恢复，Nixie缺项继续禁用。原APK仍697403/v3、哈希不变；本轮无用户应用/配置/聊天操作、真实模型/厂商请求、APK重建或安装。仅新增audit_mobile_wardrobe.py、probe_business_edges.py、文档整理脚本和调查证据；临时reverse/设备探针清理，全部主机产物G盘。

资源回执work/android_mod/evidence/wardrobe-business-audit-20261115-135336/wardrobe.json（相关解析失败0），探测work/android_mod/evidence/business-edge-probe-20261115-135515/results.json（4合成控制/截断项）；根三文档/本专题/当前资源与验收指针/副本docs同步，独立调查ZIP outputs/20261115/mobile-wardrobe-business-review/20261115-135902。不覆盖旧APK和旧ZIP，不将尚未修复写成已完成。

## 当前手机：八角色Android资源随包并通过离线加载（2026-11-15）

最新依据：[手机版角色资源与验收](apk-reverse/MOBILE_CHARACTER_RESOURCES_20261115.md)，优先于下方v2“另六角色缺资源”的历史结论。根bundles九包确为Windows64，未直接混装；改按原Android catalog中的确切九URL取得对应Android/6000.3.18f1资源，共277106854字节，SHA/平台/长度及CAB依赖闭合通过。全部下载/缓存/临时/证据均G盘。

自用副本将九个bundle放入assets/aa/Android，二进制catalog仅改九条路径前缀链、重算hash并关闭启动catalog远端更新；原场景GUID/依赖/CRC/接口保持。CharacterCatalog自动识别，八项现在可选。build.py 697403/1.7.2-selfuse.3，新工具inspect_mobile_catalog/prepare_character_resources/verify_bundled_characters/document_character_release/package_character_release，build_validation新增仅验收去INTERNET，finalize版本检查取构建记录。备份work/android_mod/backups/characters-20261115-132526。

独立无INTERNET验收包与正式四DEX、native/assets一致：八角色两轮连续切换及逐图默认形象检查通过，Ani换PID离线冷启/新原生回调通过；无筛选资源错误。正式包已同签名覆盖，配置/Key遮蔽非空/同角色显示历史哈希保留，关闭调试/原四包哈希通过，验收UID已卸载。未用用户历史发模型请求，本轮无API调用；不重测或扩大v2聊天验收。

APK work/android_mod/outputs/20261115-133601/Animates-selfuse-release.apk，619271516字节，SHA-256 bf391c23e448eb9d9c9e6684b49c8a91cfa92b435b0e46e55be8a8bb3fdad5eb。原未改运行成员170个保真，catalog/settings三成员有意更改逐项记哈希，新九bundle SHA核对；签名/对齐通过。同目录配套v3源码文档ZIP、说明及哈希清单，根三文档/专题/副本docs同步。依赖和构建方式见专题；原始包/桌面/旧APK和ZIP保留。下载断流/WinError32文件句柄/脚本语法检查失败与修正记录在专题。配套包首次整理在创建ZIP前发生资源清单变量名错误，修正后重新打包，未改变APK。

真机、全部外观组合、长时内存/性能未验。v2首启超50秒历史观察保留；语音/PiP/屏幕/通知/记忆日记/完整原UI未因本轮完成，下一步手机语音链。

## 当前手机：实测验收与缺资源角色加载保护已更新（2026-11-15）

最新运行依据：[手机验收与修复](apk-reverse/MOBILE_ACCEPTANCE_20261115.md)，优先于下方第一阶段旧包状态。现有自用包已升级1.7.2-selfuse.2/versionCode697402，APK work/android_mod/outputs/20261115-124659/Animates-selfuse-release.apk，368341200字节，SHA-256 3f268354d54ed1db21d18100a0689bf3c802c2cde472ef16fd70d208e8b35b1e；debuggable=false，SDK36.1实际构建/签名/16K对齐，原173成员CRC长度/31存储契约保持，原版四split安装哈希仍一致。桌面程序/原始包未改。

实际发现并修复：旧8项选择中仅Yuki/Nixie载入，其余六项20秒超时、选回Yuki10秒仍不恢复，需重启。新增CharacterCatalog按实际随包场景清单标记“本地资源未安装”并阻止无效加载；Activity/NativeRuntime双侧核对、旧不可用角色偏好回到可用本地角色，不删除历史。角色ID/原加载接口保留，未来下载角色须另接真实资源注册，不把当前本地清单当永久权益门槛。修改前备份acceptance-20261115-122543/before-character-guard。

相同DEX/native/assets的独立.validation包先后实测，修正版20个同名最新场景中19项通过，首次新数据启动超过50秒窗口的一项保留为性能观察。通过项含完整轮次上下文、Unicode SSE/JSON、四合成思考参数组合、HTTP401/402/429/503、截断/畸形流、302、字节预算、停止/切角迟到抑制、配置/Key、本地资源保护、旧选择恢复、后台/Activity重建/冷启及旋转。90秒上限清理验收数据再启动成功：实际启动到截图14.0秒，整项16.47秒。两次真实自有API及短期上下文续接通过，仅用虚构资料；不是长期记忆/TTS/视觉通过。测试结论不叫20/20或所有功能完成。

恢复检查曾发现旧UI文件缓存、启动期查询/停止后立即启动竞争、run-as漏读stderr等验收问题，均保留失败/作废记录后补验证。冷启已核新PID及角色原生回调；模拟器测试设置复原。最终正式包覆盖更新后，已有对话哈希/API字段哈希/Key非空遮蔽保持，run-as确实拒绝、Key不在APK；未用原用户历史调用模型。带临时凭据的验收包已卸载，reverse移除。

证据：work/android_mod/evidence/acceptance-20261115-122543及acceptance-20261115-124840；后者final-release.json为正式更新/保留/清理依据。启动雷电里的Animates自用预览；构建仍点源work/android_toolchain/Use-AndroidToolchain.ps1，再用G盘Python执行tools/build.py --release。同目录配套v2文档/源码ZIP、README/摘要/哈希，根三文档一致性核对，私钥/Key/配置/历史/原日志不打包；旧包保留、副本docs同步。

尚缺语音/口型音频、真人麦克风与自然打断、PiP/后台服务、屏幕/相机/通知、日记记忆及完整原界面，另六角色资源未补齐。后续先接手机TTS和原音频推理/播放/停止，再按既定手机路线推进。首启性能与真机省电/音频仍需实际设备验证，不扩大本轮范围。

## 当前手机调查：记忆、日记、上下文的原版分工已细化（2026-11-15）

当前专题：[原手机版记忆/日记/上下文](apk-reverse/MOBILE_MEMORY_DIARY_CONTEXT_20261115.md)。本轮补读sr/w、mr/t0、ap/g、jb/e实际smali，确认会话“记忆”编辑链来自服务端onboarding.card的facts/summary，客户端去fact标记/高亮、编辑确认；出站onboarding.bio_confirm包含stepId/edited/facts。它是引导事实/简介确认的证据，不等于恢复原厂完整长期记忆生成/检索；summary字段也不等于全局上下文滚动摘要。15秒是提示卡关闭计时，不是自动整理间隔。

日记通过远端按角色的diary/v2（before/limit）、diary/summary（tz）及diary/read（ids）获取成品、统计与标记已读。已确认记忆编辑，未确认原日记正文编辑；此前“日记/记忆可编辑”需按此收窄。未找到这些链中的原厂日记生成时点/提示词/本地模型任务，不能把EXE自用02:00或重试策略标作手机版原厂算法。

原会话协商字段有characterId及可选sessionId，响应wsUrl/token/sessionId；RTVI send-text只发当前content，已追到的链由远端会话服务组织模型上下文，历史轮数/压缩/检索/保留期未知。所查Room schema只有telegram_bots，不推断手机绝无其他缓存。当前自用预览则本机组默认6轮/24000字节输入、每角色只存最近30轮，没有长期记忆/日记/工具任务链。

仅静态调查/文档，无厂商登录/请求、用户DB或密钥读取、模型调用、产品改动、运行验收或新下载。证据work/android_mod/evidence/memory-diary-context-20261115/review.json；同步HANDOFF/CHANGELOG、新专题、手机规格/迁移报告/STATUS/README与副本docs，时间戳文档ZIP在outputs/20261115/mobile-memory-context。旧APK和交接包保留；后续如复用原页面，需以自己的存档/整理/会话服务补齐后端，不因本轮而开启自动任务。

## 当前手机规划：EXE成果迁移对照已复核（2026-11-15）

新依据：[EXE与手机版能力对照](apk-reverse/MOBILE_DESKTOP_PORTABILITY_20261115.md)。逐项对照桌面最新功能清单、11-15真实记忆/日记复核、主动接话/换装报告和手机原JNI/PiP/服务源码；手机运行结论沿用下方第一阶段，未新增运行验收或开启功能。可迁移模型/提示词、语音动画调度、持久存档/LLM主动记忆/每日日记、受控接话、外观与诊断；手机PiP、授权屏幕和通知需要Android生命周期/服务适配。桌面全双工、真实屏幕理解、搜索/电脑控制未完成，不能当成熟成果搬用。

新增静态缺口：当前SelfUseActivity每角色只保留60消息（正常30轮），不等于长期存档；ApiClient仅正文解析，没有tool_calls/记忆请求与后台队列；当前自用Manifest没有麦克风/相机/通知/PiP/相关服务注册。原NativeBridge有衣服/发型/背景/镜头入口，但本轮检查的Java桥与启动配置无发色接口，不代表底层绝无。原包接口存在不等于当前预览功能已接通。

建议依次补：手机发声/原推理/停止与PTT→PiP/后台会话/基础通知→授权看屏幕及相机/图片模型→完整数据库/工具链/日记记忆及主动角色通知→外观和扩展；记忆完整存档可前置并行设计，不自动迁移Windows私有资料或发送许可。日记调度按手机后台限制与恢复补做，不搬20秒常驻轮询；看屏幕需每会话系统授权，后台麦克风/通知遵守系统条件。官方依据和具体验收见对照报告。

仅调查/文档，无模型调用、通知、权限变化、产品源码/配置/二进制修改、下载或重启。修正手机版规格对EXE仍“开关关闭/仅模拟”的过时现状；同步HANDOFF/CHANGELOG、规格、STATUS/README、第一阶段报告指针及两处副本docs。证据work/android_mod/evidence/desktop-mobile-review-20261115/review.json，文档包outputs/20261115/android-desktop-review下时间戳目录；不覆盖现有APK或历史文档ZIP。后续按用户选定范围实施，当前免登录/自有API/两角色预览状态不变。

## 当前手机：独立自用预览、原角色与自有API已实测（2026-11-15）

当前手机依据：[Android自用第一阶段](apk-reverse/ANDROID_SELF_USE_PHASE1_20261115.md)、[工具清单](apk-reverse/MOBILE_TOOLCHAIN_READINESS_20261115.md)。Luna已将完整Temurin JDK21.0.13、API36 r02、命令行工具23.0、BuildTools36.1.0下载到G:\animates\work\android_toolchain，官方哈希一致，SDK许可经用户明确接受。Use-AndroidToolchain.ps1仅设置进程JAVA_HOME/PATH、SDK/Android用户目录、缓存和TEMP/TMP，全部G盘。新SDK36的实际D8转换、验签及16K/4字节对齐通过；CLI23的sdkmanager转交Android CLI首次引导未完成，不将unknown当版本成功，不影响直接构建工具。

独立work/android_mod保留四包副本与哈希，新增Java本地启动/设置/聊天和原生适配，保留原三DEX、Unity/IL2CPP/AnimationCPP、ARM64库和模型资产。自用入口无厂商登录、余额/充值/订阅判断，不修改厂商账户或支付；不是完整原Compose界面重建。新包inc.animation.animate.selfuse与原6974/1.7.2并存；桌面、原包及其数据不改。旧损坏Apktool保留，包装脚本参数转发已修正并备份。

实际通过：原模型预热；Yuki/Nixie真实回调、渲染、切换和角色历史隔离；合成API五项（流式/协议、Key加密/暂存删除、401/402、取消迟到数据）；自有deepseek-v4.1-flash完整文字回复。关闭调试包更新后，通过原生API设置保存/遮蔽Key/冷重启配置与对话恢复、Yuki重载及真实API再次回复。网关曾503，发布检查另一次HTTP失败未捕获具体码；后续成功不代表长期稳定。脚本编码/签名/初次历史读取失败与UI辅助服务冲突均按实际失败记录及修正。

APK：work/android_mod/outputs/20261115-111915/Animates-selfuse-release.apk，368337104字节，SHA-256 93d2cb71b070ecf080db7612981009abe2eec0ff1b0859b95b5f8d3e0c94d505，debuggable=false。173个原DEX/资产/库成员CRC＋长度保真，31个不压缩契约保留；签名/对齐通过。此包用平台36及已有BuildTools35编译，新SDK36.1实际DEX/验签检查另存toolchain-20261115-112616。不得叫全功能完成版。

运行：雷电中打开“Animates自用预览”，当前自有API配置已本机加密保存，APK不含Key；新装设备需填写API设置。构建：点源work/android_toolchain/Use-AndroidToolchain.ps1，再用work/bridge_env/Scripts/python.exe work/android_mod/tools/build.py --release。签名私钥/password仅在work/android_mod/private，禁止打包。语音/口型音频、真人麦克风、PiP、看屏幕/视觉、通知、完整原设置和另六角色仍未完成/验收。下一步手机TTS→原推理/播放/打断链，再做小窗/屏幕授权/通知；Windows TTS不能直接移植。

证据在work/android_mod/evidence：runtime-20261115-111218、runtime-20261115-111545、characters-20261115-111704、release-20261115-112420、release-api-20261115-112548、toolchain-20261115-112616。APK同目录配套文档/源码ZIP及自排除清单，含根三文档/必要报告，不含Key、配置、私钥、用户历史和原始日志；副本docs同步。本节优先于下方旧“缺JDK/SDK、未改APK”的历史记录。

## 当前桌面：日记/记忆真实调用、自动触发与正式日记补做（2026-11-15）

当前依据：[日记与记忆运行复核](reverse/00-report/MEMORY_DIARY_RUNTIME_REVIEW_20261115.md)，补充下方旧版无Token/仅模拟状态。开始时两个自动开关关闭，只有11月14日一轮已保存对话；现按用户允许LLM调用开启LLM主动记忆及每天02:00（UTC+8）后台日记，summary_send_to_api仍false、总许可不变，未扩大条目/摘要聊天发送许可。

记忆由模型调用request_memory_summary且本轮成功保存后排队，不按轮数强制；日记处理此前完整自然日及积压、无对话不生成，服务未运行不执行、重启后到时补做。每20秒检查，输入/识别/回复/播放不启动新后台任务；已发出的请求不自动撤回。每批最多12轮/约10000 UTF-8字节，失败约60/120秒延迟、累计最多3次暂停，可在原设置重试。生成默认本机，聊天引用仍需原许可及摘要逐版本批准。

修复围栏JSON提前解析失败、空类别领取旧任务、输入避让不完整；增加安全错误分类和原设置整理状态（开关、请求、日记时间、忙碌和失败原因）。两轮隔离虚构资料各5次真实模型请求通过，最终14项检查含真实memory_tick/工具续答/日记时间边界/获批摘要回用。112项全量回归160.677秒通过；最后安全诊断修改后相关26项66.662秒通过，JS语法/6项既有DOM契约通过，未冒充原窗口可视验收。

正式日记补做先失败，单次诊断实际HTTP503；原队列第三次自动重试成功，11月14日日记1篇已存，原v2和编辑API读回一致、发送许可0。最终重启后done=1，无待处理/失败任务；尚无正式记忆请求，未强制为旧对话生成记忆。网关短时失败仍可能发生；长期质量、语义去重/冲突/相关检索及其他模型/思考模式未验收。

最终桥接31352/18081/诊断6、1个原客户端连接，client-20261115-111602.log；页面缓存18aa3ca47be6，DLL/原基线/Android不改，无新依赖/下载。入口work/start_mod.ps1；备份work/memory-debug-backup-20261115-105808含私有DB，不交付。源、工具与证据详见专题；安全元数据work/native_runtime/memory-deployed-20261115.json及work/memory-live-20261115-110717/verification.json。文档及副本docs同步，outputs/20261115/memory-review为带文档的时间戳增量包，不是独立安装器。

## 当前调查：官方Windows当前包已下载并复核（2026-11-15）

最新依据：[官方Windows安装包与Nixie复核](reverse/00-report/WINDOWS_LATEST_RESOURCE_AUDIT_20261115.md)，补充下方“尚未核对新包”的时点结论。官方公开win清单最高1.1.2；已下载官方直链安装包427939400字节到G盘独立目录，Animation Inc签名Valid。完整安装包SHA-256 cc5dae6fb76a86305f2c7e38e6447b925ef158d0405c0694ca4c218e5df1f753，与原始Animates.exe完全相同；内嵌完整nupkg也匹配官方清单SHA，所有ZIP成员CRC通过。

包内catalog仍为20261028121557/StandaloneWindows64，在线/包内/现用catalog完全一致。独立解包6个bundle，Nixie仍注册2套但实际仅第一套Outfit和头发，未找到缺失第二套。因此当前公开Windows包不能补齐，不改现有缺项禁用状态，不推断其他内测/平台资源也没有。

下载work/download_cache/windows-official-20261115-102439/Animates-official.exe；独立解包/证据work/windows-release-audit-20261115-102439。新增download_latest_windows.py、audit_latest_windows.py，无新依赖，所有下载/分段/解包在G盘。现用DLL、换装/HTTP代码、设置及资源等25受保护文件哈希全部不变，未执行新安装器、更新器或重启现用版。

HANDOFF/CHANGELOG/新专题及上一调查指针已同步到副本docs；下载文件旁提供配套文档ZIP和哈希，不改签名EXE或历史自用包。此前HEAD/浏览器渠道失败已记录，最终公开GET分段完成，无需进一步安装操作。后续补齐需官方确实提供新的对应Windows资源/目录映射。

## 当前调查：官网与原资源下载链（2026-11-15）

依据：[官方资源分发核查](reverse/00-report/OFFICIAL_RESOURCE_PIPELINE_20261115.md)。官网/公司主页有客户端与Press Kit入口，本次未找到独立衣服/模型下载页，Press Kit文件内容未核实。原代码实际链为角色配置接口→衣服/头发业务ID→AssetReference/GUID→Addressables catalog/依赖bundle→原加载/穿戴；角色接口鉴权、目录hash选择及异步加载已用源码/实际IL核对，不混同聊天API。

从本客户端settings.json给出的确定CDN版本路径，实际无认证获取hash（32字节）和catalog（12073字节），HTTP200；远端catalog与本机逐字节相同，SHA-256 b3264914659a12a8907c5f8e88729f54b17b2c596b71da670029d823d703008c。只存G盘小目录，未下载或应用bundle。因此这份在线目录不能补出Nixie第二套；未核对最新安装器是否换了目录，不能推广成所有官方版本都没有资源。

证据outputs/20261115/official-resource-review/20261115-101532/review.json及work/native_runtime的CDN/IL元数据，当前产品状态仍以下方换装实现为准。纯调查，未改程序/配置、登录厂商、发模型请求或重新打包；HANDOFF/CHANGELOG/新专题及副本docs同步，历史增量ZIP不覆盖。后续可按较新官方Windows发行版实际目录继续核缺项。

## 当前桌面：原设置换装、发型与发色已接入（2026-11-15）

当前依据：[换装实现与验收](reverse/00-report/WARDROBE_IMPLEMENTATION_20261115.md)，优先于旧核查“入口未接通”。原设置底部“服装 / 发型”直接选衣服、发型、发色，角色页也有入口；调用原LoadAndPutOn/ChangeHairColor及原调色控制器，保存到按角色独立PlayerPrefs，支持切角/重启恢复、恢复默认。未绑定调色的头发仅在可确认hair/_BaseColor材质上补接原控制器，不是恢复未知原主题配置。

108项Python回归、6项DOM/宿主契约、8角色26项真正原生衣服/头发/颜色读回通过；6个独立头发角色可染色，Bot/Raccoon无独立发型。Ani衣服2/发型2/发色经过切角和实际全重启恢复验证，最后还原默认。原设置打开动作已执行但自动化仍未返回窗口，原窗口可视布局和所有搭配的穿插/布料效果未截图验收，DOM模拟不冒充可视操作。

Nixie缺的第二套仍无已加载Outfit对象及运行时Addressables位置；原场景bundle与解包基线一致，补充目录无Nixie包。默认款随原场景加载可复用，第二套设置里禁用并说明资源缺失，不造假成功。

新增wardrobe.py/目录、LocalWardrobe.cs及原生/DOM/持久性测试；HTTP、LocalRuntime、原设置JS及构建脚本同步，辅助DLL已部署。SHA-256 a94ede3772bf814639ea5d096e3bf3f493f2d3924ad0761d52db25270e2a1ef7，Assembly-CSharp保持18bb1e2b48b1a1f51ba50871f0c03a264ea4beb322f72ea28bd2bb81574f08e5。备份work/wardrobe-backup-20261115-094116，启动work/start_mod.ps1；最终日志client-20261115-100055.log，18081/诊断6、1个Ani连接、默认外观。无新依赖/模型下载、无新增模型请求，不改原基线/Android。

文档/功能清单及副本docs已同步，outputs/20261115/wardrobe提供带文档、安全验证摘要及哈希的新时间戳增量包，依赖现有自用工作副本和资源，不是新独立安装器。下一步为用户在原设置实际选装与视觉效果验收；缺Nixie服装的资源/catalog映射继续保留为缺口。

## 当前手机：雷电已安装，原包启动与改造工具核对（2026-11-15）

当前运行依据：[雷电与原APK实测](apk-reverse/LDPLAYER14_RUNTIME_VALIDATION_20261115.md)，工具依据：[手机版工具清单](apk-reverse/MOBILE_TOOLCHAIN_READINESS_20261115.md)。雷电14.0.36.0已安装到用户指定G:\LDPlayer14，主程序签名Valid；Android14/API34完成启动，ADB可用，ARM64通过Houdini进入原Unity/IL2CPP初始化。原四split SHA-256与原XAPK基线一致，安装Success/39.189秒，MainActivity冷启动11323ms，已显示登录页。

实际阻塞：该实例没有Google Play商店/GMS/GSF，原PairIP许可服务绑定失败并显示Google Play提示；原会话仍要求Google/Apple登录。本轮未登录、未改APK或伪造厂商权益。登录背景与AudioTrack日志不算实时角色、TTS/口型、麦克风对话或听感通过；这些及手机相机/屏幕/PiP/通知仍待自用适配后验收。截图/筛选日志/四包哈希/安装回执在work/android-runtime-20261115。安装器745,648,616字节已验签并保留项目G盘缓存，源/副本SHA-256为0e6f986a01d85b934675da80b82e84c80419ff8c614173d4ef6998c4c6731f93。早期下载/窗口失败保留历史，不再作为当前安装状态。

工具新发现：旧apktool.jar无效，原文件保留；Luna从官方取得3.0.3，独立置于work/android_toolchain/apktool，通过CRC和版本检查。JADX1.5.3、smali/baksmali2.5.2、BuildTools35的AAPT2/D8/apksigner及四原包zipalign只读检查有实际结果。当前只有JRE21，编写新增手机Java模块仍需完整JDK和SDK平台android.jar/命令行工具，Gradle/AGP按工程路线再锁版本；Ghidra/Frida/NDK按原生缺口再加。用户再次要求工具不占C盘，新增Use-AndroidToolchain.ps1与apktool.ps1把SDK/Android用户目录、Gradle/pip缓存、TEMP/TMP/Java及framework默认路径设在G盘，仅影响任务进程，不改全局环境。工具清单写明已查范围和未验证构建步骤。根文档/专题/副本同步，无新改造APK或发布包，不改桌面程序/Hyper-V/安全设置。

## 当前：Windows换装与发型资源核查（2026-11-15）

新依据：[换装资源核查](reverse/00-report/OUTFIT_AUDIT_20261115.md)。原客户端有衣服/头发/发色底层和原设置万圣节主题链；当前8角色本地目录没有theme，新增原生扩展也未提供换装选项，因此入口尚未接通，不算已开放换装。

实际扫描本机部署bundle：8集合注册13衣服/8发型（含默认），匹配到12衣服/8发型对象，MonoBehaviour读取错误0。Ani/Yuki各2衣服2发型；Mika/Valentine各2衣服1发型；Nixie注册2衣服但只匹配1，另1发型；Jareth1/1，Bot/Raccoon各1/0。0独立发型不代表角色没毛发；不按网格/贴图数计算套装，Nixie缺项未补齐。

新增只读work/audit_outfits.py，证据outputs/20261115/outfit-audit/20261115-092321/inventory.json，原代码入口/资产名/限制见专题。仅更新调查文档与功能清单，未调用模型、下载、实际换装、改DLL或重启。同步CHANGELOG、报告和副本docs；本轮无新客户端包。后续沿用原穿戴链接本地目录，并验收加载/渲染/保存。

## 当前桌面：部署后调试与背景越界修复（2026-11-14）

当前桌面调试依据：[运行调试报告](reverse/00-report/FOLLOWUP_DEBUG_20261114.md)。实际发现并修复开发接口取消/清空遗漏主动任务、busy误报/手动整理未避让，以及原背景复用先切换清列表再RemoveAt旧索引导致的画中画FadingOut越界。新patch_background_reuse.ps1仅调整原8条IL操作顺序；原Assembly-CSharp已备份并修补，哈希/回退见专题，原包/Android不改。

102项最终回归及3项原生辅助取消契约通过；3个旧smoke脚本修复初始化/main保护与时间戳输出。第一次发现模式含旧脚本导入失败，不冒充通过；被旧脚本重生成的两份历史JSON已保留本轮副本，并从11-13交接ZIP恢复归档版本，来源有记录。

这次在真正运行的Ani会话验证普通回复及10秒安静等待后的主动回复，原Unity两条OnRealtimeAudioDone确认音频推理完成。普通/主动首音频5952/5398ms，首句Windows TTS164/72ms，主要等待在模型端；非长期基准。实际8次PiP/背景/透明与Ani/Mika切换全部Steady，未再见该异常，最终Ani/Compact。Windows合成中文识别547ms、低音量结果一致；连续与临时字幕合成音频链通过，真人麦克风/扬声器听感/自然打断及原设置可视操作仍未验收。

当前启动日志client-20261114-214008.log，18081/诊断6，1个角色连接；主动开关及参数已恢复false/30秒/1次，连续麦克风仍开启。备份work/followup-debug-backup-20261114-212939，新工具verify_followup_runtime.py；本轮固定测试输入保留在角色存档，未新增发送许可。文档和副本docs同步，outputs/20261114/followup-debug提供新时间戳文档包，不是新客户端安装器。

## 当前桌面：原链路主动接话已部署（2026-11-14）

最新桌面依据：[主动接话实现与验证](reverse/00-report/FOLLOWUP_IMPLEMENTATION_20261114.md)，优先于下方旧调查中“尚无follow-up调度”。原Windows typing活动、Pipecat音频/字幕/情绪和原中断方法已复用；安静等待、次数与接话指令为自用替代，不是恢复原服务端算法。原设置API / 语音新增开关、等待30秒（10–3600）和每用户轮最多1次（1–3）；部署后开关保持关闭，避免自动费用。

成功用户回复、播放结束且所有会话及Windows键鼠安静才接话；打字、PTT、连续语音候选、识别和新提交优先取消。按响应ID主线程中断原音频，不误停新用户回复。失败/跳过/取消也计次；重连不问候，不递归触发记忆工具。无伪造用户轮，主动正文合并最近用户轮的assistant存档；已整理旧轮追加的摘要回补尚缺。未新建Toast、截图、外部消息或后台思考。

100项本地回归、JS语法及编译辅助DLL的3项隔离取消契约通过。用户提供Token后真实固定测试2个请求：普通回复首流片段2745ms、正文3757ms、首句TTS569ms、首音频4613ms、55个音频包；主动模型2668ms选择不接话，无字幕/音频，用户轮数仍1。测试音频被隔离WebSocket接收，未实际扬声器播放；真实主动发声、真人自然打断及回声控制待验收，不把模拟结果当真人效果。

修改入口followup.py、engine/http/settings、continuous_voice、conversation_archive、原生LocalActivity与原设置JS、功能清单；辅助DLL已构建部署，SHA-256见专题。备份work/followup-backup-20261114-203116；启动work/start_mod.ps1，原客户端连接18081/诊断6，日志client-20261114-204818.log，两次健康采样通过。无依赖/模型下载，G盘临时目录；Android并行工作保留。同步本报告、HANDOFF/CHANGELOG和副本docs，新文档ZIP位于outputs/20261114/followup，不改历史安装器/发布包。下一步是用户启用后的真人主动发声与输入中断验收。

## 当前：雷电14安装与安卓运行验证进行中（2026-11-14）

依据：[雷电14运行核查](apk-reverse/LDPLAYER14_RUNTIME_20261114.md)。用户已授权安装到G盘并检查原APK角色/语音，Luna完成官方在线安装器下载（Authenticode Valid，JUST OKAY LIMITED，14.0.30.0）；完整离线包未取得。用户已通过两次管理员许可；首次Hidden启动导致安装器隐藏，可见重启复用旧实例，激活/结束管理员进程失败。已请用户手动结束旧实例并完成G盘自定义安装，不能把该工具权限阻塞当作仍未授权。尚未完成安装、安卓启动或APK角色/语音验证。

最新安装目标为G:\LDPlayer14，已按用户要求在G盘根目录创建；原work/tools/LDPlayer14未检测到安装。用户确认能看到安装界面并回复过已安装，但当前根目录为空、未见雷电卸载注册项或模拟器进程，实际完成仍待核实。下载work/download_cache/ldplayer14，子进程TEMP/TMP为work/download_tmp/ldplayer14；该下载目录start-installer-on-g.cmd供用户手动可见启动，不改全局环境。证据work/android-runtime-20261114-203102含主机元数据、原四split与原XAPK逐项哈希一致、窗口错误及测试计划；本轮不改APK、桌面桥接、Hyper-V或安全设置。待安装界面完成后继续ADB/ABI、原包启动及分项角色/语音核查。当前无新自用发布包。

最近更新：2026-11-15（Asia/Ulaanbaatar，Windows换装与官网资源分发核查；其他进展保留）。最新手机依据：[手机版功能与自用改造规格](apk-reverse/MOBILE_SELF_USE_SPEC_20261114.md)；桌面记忆等依据：[记忆/日记/视觉新机制](reverse/00-report/MEMORY_DIARY_VISION_POLICY_20261114.md)；连接恢复基线：[连接、角色、视图与本机识别复核](reverse/00-report/RECOVERY_REVIEW_20261113.md)。交互状态见 INTERACTION_STATE_20261113.md；原生配置阶段见 NATIVE_REBUILD_20261113.md；完整性基线仍是 COMPLETENESS_REVIEW_20261112.md。旧阶段交接已保留，不覆盖历史包。







## 原Windows主动接话设计深入追踪（2026-11-14）

最新专项依据：[Windows主动接话设计](reverse/00-report/WINDOWS_PROACTIVE_DESIGN_20261114.md)。找到原typing-signal/msg注释明确指向服务端follow-up chain/Turn Manager：打字开始暂停后续接话、停止后允许重启；原客户端有typing上报、服务端response/音频/情绪/字幕接收路径。这是原设计证据，不等于恢复了触发算法或真实行为。原引导主动问候有本地helloClip播放实现；托盘路径只确认图标/菜单/tooltip，未找到Toast或气球投递。

本轮纯调查，不改程序/不调用模型/不发通知。自用桥接尚无follow-up调度，定时日记和记忆工具不等于主动找用户聊天；原服务端间隔/提示词/条件仍缺。下方旧“未找到完整机制”保留为历史，其线索由本报告补充。


## 原客户端主动消息/通知核查（2026-11-14）

依据：[主动消息与通知核对](reverse/00-report/PROACTIVE_NOTIFICATION_AUDIT_20261114.md)。Android原代码确认角色推送通知及点击角色路由，另有会话/屏幕状态通知；Windows确认原日记未读角标/情绪提示。本次未找到完整LLM主动聊天调度，原服务端未知，不能据此断言原产品没有主动消息。自用版未接主动开口/系统Toast/自有远程推送；每日写日记不等于已发通知。本轮静态核查，无外发/模型/通知调用，未改程序。


## 当前：手机版功能与自用改造规格（2026-11-14）

测试环境补充：可先用雷电14推进，官方确认其Android 14内核并提供ADB/命令行管理；当前APK最低Android 11，因此雷电9/Android 9不满足原包要求。ARM64原生库、角色渲染/推理及画中画兼容性待实际安装验证；模拟器看屏幕仅为安卓虚拟屏幕，不是Windows桌面。真实手机音频、相机、锁屏/省电和推送仍须补验。详见手机版规格新增小节；未下载安装或改虚拟化设置。

独立依据：[手机版规格](apk-reverse/MOBILE_SELF_USE_SPEC_20261114.md)，优先于旧Android初查的方向性建议。用户确认：取消厂商登录、饥饿/充值额度和订阅功能门槛，接自己的API；主要形态为应用内交流、人物小窗、看屏幕与发通知。系统权限、真实API错误和实际资源依赖保留。Java及英文文案未发现独立饥饿养成字段，已定位余额、每日/每小时用量和功能权益；不宣称原生库或动态内容绝无其他机制。

静态复核：小窗为2:3系统画中画，未见独立覆盖层权限/入口；屏幕已有MediaProjection、ImageReader及截图帧上行，系统授权发起入口和自有视觉理解尚未核全；通知分会话控制、屏幕共享状态、厂商角色推送，主动消息触发与自有投递仍待设计。规格覆盖文字/语音/情绪/打断、后台、相机、日记记忆、Telegram、外观及音乐录像等入口，同时列出资源和服务缺口，不将接口存在当启用或验收。

证据：13,454个Java文件关键字/序列化索引、31个关键源文件哈希及标记、Manifest与42条筛选文案，见apk-reverse/05-evidence/mobile_feature_index_20261114.json和mobile_feature_review_20261114.json。桌面经验引用11-14最新记忆/日记/视觉机制。下一步先在独立Android工作副本验安装/原角色/原生推理，再做免厂商登录与自有API最小链；优先评估手机独立使用，不默认依赖Windows桥接。

本轮仅调查与文档，无产品代码/配置/二进制改动、模型请求、手机安装运行、屏幕捕获或通知实测。同步HANDOFF/CHANGELOG、Android STATUS/README/旧初查与工作副本docs；无新发布包，不覆盖历史归档。

## 当前：LLM主动记忆、每日定时日记与默认视觉（2026-11-14）

最新依据：[用户指定三条机制](reverse/00-report/MEMORY_DIARY_VISION_POLICY_20261114.md)，替代下文旧空闲统一整理。记忆仅由桌面聊天LLM调用标准request_memory_summary工具发起，支持SSE分片/非流式，一次工具续答；本轮成功保存后请求排队。后台只写记忆/滚动摘要。普通正文不触发记忆，后台不宣告工具，不递归触发。

日记独立每日后台定时，默认UTC+8 02:00整理前一天完整自然日及更早积压；可在原设置改时分。每20秒检查，前台忙时让出，离线/退出期间不执行，重启后到当日时间补做；只写日记，不顺带写记忆。两类任务独立进度及启用许可；旧按轮/空闲自动运行已停用，旧字段/历史任务兼容保留但不自动执行。

图片允许发送时默认用当前聊天LLM；视觉地址/模型留空即可。配齐独立视觉配置时走独立服务，不混用密钥；不自动拍照/截图，视频及真实识别质量未验收。统一输入预算、摘要逐版本批准、日记/记忆许可继续保留。

87项最终回归与JS语法通过，含本机假HTTP工具回执续答→记忆入队/保存、两类任务不串写、每日时间边界、普通正文不触发、非法工具拒绝、图片两路路由。没有真实模型Token调用，新记忆/定时日记开关保持关闭；真实思考模型工具兼容、主动作出整理决策、日记/摘要质量/费用待验收。

新增memory_tool.py与test_memory_policy.py；修改engine/archive/model_protocol/settings、原生JS和受影响测试/功能清单。备份work/memory-policy-backup-20261114-200441（私有DB快照不打包）；已身份核对重启，日志client-20261114-201407.log，连接18081/诊断6。同步本次专题、CHANGELOG、副本docs并产新文档ZIP。非新安装器，无DLL/Android/基线改动，无新下载；语义去重、检索、摘要编辑等缺口仍保留。


## 当前：持久会话与自动整理可行性（2026-11-14）

当前依据：[持久整理与摘要实现](reverse/00-report/MEMORY_PIPELINE_20261114.md)，优先于下文旧“Session纯内存/无滚动摘要”的状态。本轮按用户要求仅本机模拟模型/假HTTP服务验证，不调用真实模型、不填Token。82项最终回归及JS语法通过，包含HTTP请求→验证→持久保存、重启标记恢复、限次失败/手动重试、同日归档和摘要批准。不是实际模型质量验收。

已补桌面成功对话存档、恢复最近30轮，按角色隔离；显式启用后空闲默认300秒或跨日可入持久任务，每20秒检查、前台忙时让出，分批最多12轮、不跨对话日期。单次任务滚动摘要、日记、记忆，事务提交；失败三次暂停。按UTC+8归档自动日记，追加撤销许可；记忆仅正文精确去重。原记忆重置清理对应存档/摘要/任务，保留日记。

自动整理、旧按轮整理和摘要聊天开关实际均保持关闭。摘要用于聊天还需总许可及当前版本预览批准，更新后重新批准；整理任务开启本身会上传未整理文字和旧摘要并产生额外模型请求，原设置已说明。QQ/Telegram仍隔离。摘要最多2000字符，原6轮原文与24000字节预算保留；不保证省Token或语义无损。长期相关检索、语义去重/冲突更正、摘要编辑和真实质量/成本仍待实现或验收。

新增conversation_archive.py与test_conversation_archive.py；改engine/http/settings、共用JSON验证、原设置及功能清单。备份work/memory-pipeline-backup-20261114-193936，含私有数据库快照（不打包）；无新依赖/DLL/Android修改。已按身份重启，客户端连接18081/诊断6；启动work/start_mod.ps1。文档和安全元数据另包，非新安装器。


## 当前：Android 资产与 EXE 自用经验初查（2026-11-14）

当前依据：[Android 自用化初查](apk-reverse/SELF_USE_ASSESSMENT_20261114.md)，元数据证据 `apk-reverse/05-evidence/self_use_review_20261114.json`。本轮仅调查/文档；桌面运行代码、配置、桥接与历史二进制未改，未安装手机应用或调用模型。

Android 是 Java 原生宿主/JNI + Unity IL2CPP，不能套用桌面 Mono DLL 补丁。实读 protobuf 音频/消息字段及 send-text、response.start/done、effect.start，与桌面桥接存在局部静态对应，模型协议、分句预缓冲、角色隔离和记忆许可有复用基础，完整互通尚未验证。Android 的手机语音、生命周期、原生设置与 JNI 必须独立适配；桌面自然打断、视觉/视频和记忆自动化等既有缺口仍保留。

配置列8角色，但随包6个Android bundle中角色项只见Yuki资源/场景和Nixie场景，其他角色catalog/依赖及离线加载未核全；不能直接用Windows64 bundle补齐。verify_apk实际20/20，许多断言读旧JSON/日志，不能视为重做全部分析。本轮另行实验四split的apksigner均退出0，已签XAPK SHA-256仍7482effb914386da2160a233ac9b75a04364cd56634bc1f2ea7e4a9f3ec38685；无安装/启动验收。失败清单字体贴图实际4项，旧表3项已更正；原因未逐项重验。README的“可安装”措辞已收窄。

建议下一步在独立Android工作副本先验启动/随包角色/原生推理，再核全Java会话→WS→JNI并接自有模型；未开始实施。电脑辅助验证只是候选路线：现桌面服务仅loopback且返回本机ws地址，Android基础配置禁明文，不能直接拿手机连接。手机独立运行还是依赖电脑应在实施前明确。本轮无新包/文档ZIP；同步工作副本docs，不覆盖历史归档。

## 当前：记忆、日记自动化再次核对（2026-11-13）

当前专项依据：[记忆自动化实际状态](reverse/00-report/MEMORY_AUTOMATION_STATUS_20261113.md)。实读配置：auto_reflection=false、间隔6轮、context_turns=6、context_budget_bytes=24000、include_local_context=true、普通输出256。现在不自动整理；已有手动生成和可选按轮数后台任务，不是恢复的原memorizer调度。原版只追溯到服务端conversation flush后生成，触发/提示词仍缺。

尚缺按日/会话结束的持久任务、重启补偿、失败重试、语义去重合并/相关检索和滚动摘要。上下文仅限轮数及字节裁剪，Session历史内存保存，重连/重启不能完整恢复；获准本地记录是拼接背景而非检索。不要称为完整自动闭环。本轮仅核对并同步文档，未启用自动整理或调用模型；历史ZIP不覆盖。


## 当前：语音缓冲、WebSocket与输入预算（2026-11-13）

当前依据：[语音缓冲、连接与成本复核](reverse/00-report/SPEECH_BUFFER_CONTEXT_20261113.md)，本段优先于旧阶段8字硬切/无输入预算的描述。新增自然句优先、停顿时逗号边界、默认450ms文字等待及450ms首段播放预缓冲；完整短回复合成完提前播放。修复断档后突发补发，原设置可调两项缓冲并查看发送侧断档、输入字节和历史裁剪。保持原窗口、字幕、角色语音/情绪顺序。重新打开原设置读取新资源；真人较长回复听感尚待确认。

74项回归、JS语法通过。340ms模拟模型停顿：无预缓冲断档154ms，有450ms预缓冲实际等待346ms，此次无断档；600ms停顿/100ms缓冲仍断档298ms。这是模拟PCM，不是线上或扬声器实测。另200ms模拟模型+真实本机TTS首音频339/226ms，两条短回复额外缓冲0ms。本轮无新增模型请求，不能将旧真实模型时延改写成新版结果。

原Unity WS新增30秒heartbeat，保留应用ping/pong；重启后连接正常，实际1个Ani连接两次3秒采样帧持续增加、无非法帧，独立探针传输/应用pong均通过。证据speech-transport-20261113-215006.json；不是长期稳定性或实际扬声器验收。

已确认当前没有语义摘要压缩，原日记/记忆整理与此不同。新增统一24000 UTF-8文本字节预算，先删最旧完整历史轮，保留系统提示和当前问题，必需内容超限在调用前报错；兼顾原6轮/输出256配置，不暗增摘要API调用，自动整理仍关闭。预算不等于精确计费Token，图片及协议开销另计。QQ/Telegram与桌面仍隔离。

SnowLuma2.4.2本机静态发送/签名及提取纯HMAC函数验证一致，现有OneBot localhost链通过；未读账号配置、未启动/登录QQ、未实际外发。原设置补充HTTP客户端accessToken→事件签名密钥、HTTP服务端Token→OneBot Access Token的映射；默认关闭。真实平台与群聊/多媒体未验收。

源码入口speech_buffer/context_budget/bridge_engine/http/settings、原生local-settings.js与client_features；备份work/speech-buffer-backup-20261113-190058。运行仍work/start_mod.ps1，18081/诊断6；新日志client-20261113-190700.log。副本docs与新时间戳文档ZIP同步，不是新安装器；视频/视觉、自然打断、搜索、电脑控制和跨机独立安装等既有缺口继续保留。


## Android / XAPK 逆向（2026-11-13，独立目录 apk-reverse/）

- 目录 `apk-reverse/` 独立存在，与桌面端 `reverse/`、`work/` 隔离，互为只读参考；本轮未改动桌面端源码、配置或桥接。当前依据：`apk-reverse/STATUS.md`。
- 已恢复：104 个 IL2CPP 程序集 / **9,607 个 .cs**（类型清单双向核对 missing 0 extra 0）、**10,433 个 ISIL 文件 / 87,050 个方法**反汇编、**13,454 个 Java**、**13,988 个 smali**（dex 类级往返完全一致）、**13,871 个 Unity 对象**（7 个失败全部定向解释；枚举 13,878 = 写入 13,871 + 失败 7，已独立对账）。
- 可再打包：`07-rebuild/Animates_1.7.2_signed.xapk`（本地密钥签名，4 split 全部 apksigner 验签通过；fidelity/modified 两模式逐成员校验通过）。
- 模型载荷已证明为全局位置密钥流加密，MTP 预测检验 32/32 通过，已解出密钥流 5.63%（1,122,286 字节）；完整解密需从 `libAnimationCPP.so` 提取生成器。
- 未完成：方法体仍为 `throw null`（Cpp2IL 无 ARM64→IL 后端，逻辑在 ISIL 中）；无真机安装运行验证；厂商签名不可继承。
- 验收：`cd apk-reverse && python tools/verify_apk.py .` → 20/20 PASS。

## 当前：客户端总表、8角5视图、原记忆重置与连接器（2026-11-13）

本机TTS工作进程已移到桥接启动时预热，避开首轮约1秒的进程启动；新200ms模拟模型整链首音频345/211ms，仅隔离基准。真实模型7.071/1.654秒结果记录于预热调整前，不能改写成新版固定性能。

当前总表：[客户端功能总表与继续实施](reverse/00-report/CLIENT_FEATURES_CLOSURE_20261113.md)，清单同时进入原设置“功能核对”页（client_features.json，26组，不是覆盖率）。真实逐一加载8角色成功；5视图等待原过渡完成及已应用模式，窗口画中画300×450、放大1920×1008。角色/视图现在以实际执行回执显示结果，不再仅提示已发送；恢复到测试前Ani/透明。仍不代表所有角色动作、多屏/DPI或视觉质量全部验收。

已补原memory-count与DELETE relay到本地记忆软删除/版本快照和对应角色会话清理，保留日记/模板，沿用原重置确认。未知接口明确501，不能空成功。新增原设置“连接器”：Telegram自有Bot私聊文字轮询、独立上下文、偏移；QQ OneBot签名HTTP事件、白名单、持久去重与私聊发送回执。两者默认关闭、没有平台实际外发；mock通过不等于真实账号验收。QQ需要用户已有本机桥接，不安装/登录QQ；群聊与多媒体仍未实现。回复会调用自有模型，不读取桌面会话/日记/记忆，不自动接管Webhook。密钥只在本机。

65项本地回归、JS语法、11项IL通过；证据native-features-smoke.json与tests-feature-closure-20261113.log。入口native_control、telegram_connector、onebot_connector、client_features.json及native helper/页面。恢复feature-closure-backup-20261113-171904；文档与证据新ZIP配套，非独立安装器。AGENTS增加连接器隔离/真实验收规则。当前仍缺真实视频/屏幕理解、自然打断、搜索、电脑控制及跨电脑独立安装，云端识别/连接器仍需用户配置和现场验收；最终网关恢复后增加两条真实对话：首字6069/1628ms，首音频7071/1654ms，第二条真实触发Ani兴奋特效；链路稳定性仍未验收。


## 当前：延迟实测、本机语音与原生情绪（2026-11-13）

当前依据：[延迟与原生情绪后续报告](reverse/00-report/RUNTIME_DEPTH_LATENCY_20261113.md)，优先于下文旧阶段“仍是Edge/语义情绪未接”的描述。已接原effect.start，单次模型请求内输出角色白名单情绪标记，按语音段触发并剥离字幕/TTS/历史；原音频驱动仍保留，日记任务不注入。新增原设置情绪开关、角色/视图特效预览；真实Ani的love/angry/sad进入Unity活动列表并自行清空，其余角色视觉与真实模型语义选取未验收。

当前TTS已切本机System.Speech/Microsoft Huihui Desktop（原在线音色配置保留，可在原API页切回），无需新增模型或依赖。短句独立冷534ms、热11/9ms；200ms模拟模型+真实语音+原协议整链首音频冷1300ms、热216ms，不是线上模型/扬声器体验证明。在线失败支持60秒本机回退，配置改变立即重试，在线连接3秒、模型连接8秒。新增实际语音来源与连接阶段错误。此前成功对话模型首字4.2–4.9秒、首音频8.1–11.3秒，剩余约4秒左右包括分句/TTS；不能用全部朗读耗时衡量TPS。

目前自有网关在连接阶段失败，直连/显式代理/真实IP均未成功，无法验收当前线上模型提速；最后网关与云端ASR域名均连接超时，早前ASR域名曾返回401，网络存在波动，未锁定单一根因。Clash Fake-IP不等于故障，未改全局网络。57项回归、JS语法、11项IL契约通过，修复并发清理重复取消导致识别进程回收问题；已按身份重启恢复实际场景与连接。证据在outputs/20261113/character-recovery；新增代码/缓存均G盘，无新下载。

新增入口：expression_stream.py、character_effects.json、windows_tts.py/.ps1、compile_runtime_depth.ps1、benchmark_local_response.py；原生helper和页面恢复目录runtime-depth-backup-20261113-162744。用户稍后填云端识别密钥；当前识别精度、真人首响、完整视频/自然打断与全部角色情绪仍待验收。QQ/Telegram/搜索/电脑控制未实现；不把本轮局部修复称为全功能复现。独立文档证据包同步到副本docs，不是新独立安装器。


最终启动核对补充：诊断版本升级为6后，启动器原先仍要求5，已备份并同步work/bridge_runtime.ps1，重跑启动器通过，当前客户端实际连接新版服务。

## 当前：语音识别、首响、口语与功能清单（2026-11-13）

当前依据：[语音/耗时/动作/功能清单](reverse/00-report/SPEECH_LATENCY_FEATURES_20261113.md)。用户接受原提示词缺失不强求、记忆机制先不苛求；本轮重点为识别、速度和动作对应。云端优先，用户晚些在应用内填写密钥；新增 SenseVoice 免费云端预填和 Azure 短音频适配，尚未真正启用/验收云端，当前仍 Windows zh-CN。云端最终结果不再被本机临时字幕覆盖，临时字幕可关闭以节省本机计算。云端目前非真正流式，只能用可选本机预览+云端最终结果。

此前三次成功现场对话：模型首字约4.2–4.9秒，首音频发出约8.1–11.3秒；全部音频发送含朗读时长。已发现并移除文本队列被播放反压造成的模型读取计时混入，补首句/TTS/模型完成/音频长度独立指标。首段14→8字，保留模型/音色/思考档案；全局提示词保留原内容追加简短口语约束；清理native字幕/TTS的Markdown、链接、emoji与可识别动作旁白。53项本地回归通过、JS语法通过，已核对身份重启并重新连接；真人提速幅度未验收。独立Edge测试两次连接失败，不伪称TTS基准成功。

原说话音频仍走原脸部/身体推理；打字/等待是状态动作。LLM语义情绪、气泡、粒子及时间轴未接完整，不用随机表情冒充。专题列18个复核项：8项基本路径现场确认、6项部分保留/替代/待验收、4项关键链未完成；不是源码覆盖率，不能称所有客户端功能复现。QQ/搜索/电脑控制等扩展仍未实现。

全部新环境/模型下载目标在G盘。pip默认C盘缓存问题已处理：本轮确认的21594137字节缓存及6个临时目录移到G盘；后续PIP_CACHE_DIR/TEMP/TMP在work/download_cache、download_tmp，写入AGENTS。独立基准已装sherpa-onnx/core2.0.1和psutil7.2.2；模型/其他依赖下载不完整且已停止，没有本机推理速度/CPU/内存测量，不保证或否定实时能力。不要加载.part文件。下一步用户填云端密钥后现场比较识别与新分段耗时，另验收语义情绪和高级功能。代码/资源恢复在work/speech-speed-backup-*；本轮文档与证据为独立ZIP，不含密钥/数据库/模型、不产出新完整安装器。

## 当前：原版提示词优先与记忆触发复核（2026-11-13）

用户要求提示词和流程优先采用有出处的原版方案，已写入 AGENTS.md。当前依据：[原版提示词与触发复核](reverse/00-report/ORIGINAL_PROMPTS_FLOW_20261113.md)。已恢复的日记注释指向服务端 memorizer 在 conversation flush 后写入；未取得 flush 调度和生成提示词，不能证明六轮、每日定时或模型主动写记忆。找到原 onboarding.card → 用户编辑确认 → 回传的引导记忆卡流程，但不是全部长期记忆算法。前端30秒缓存和日历统计不能当生成周期。

目前在已检索代码及有界导出文本资源中，未找到可确认的原厂角色/情绪/日记/记忆模型提示词；自制 TASK_PROMPTS 和六轮整理仍明确为替代实现，自动整理默认关闭，本轮不改变用户配置或运行策略。没有因找不到原文而编造或替换原方案。后续须取得可追溯原文、用途和版本后再接入，继续保留本地保存和双许可。

最新真人反馈：原绿色连续麦克风已有字幕且自动回复，本项通过用户现场确认；先前章节“连续语音待确认”保留为历史。字幕准确性、长时稳定性和自然打断未通过，当前半双工限制不变。此轮纯调查与文档同步，没有修改执行代码、重启或新增模型请求；未重跑二进制构建和48项回归。文档已同步副本 docs，新增独立文档包，不暗示旧安装器包含本轮更新。

## 当前：连续语音、日记与模型来源（2026-11-13）

用户确认PTT临时字幕已出现但不够准确；打字/等待动作已通过。原底部连续语音此前只上传PCM而桥接丢弃，本轮已用原开关/静音/重连信号接入本地VAD→Windows实时识别→停顿自动提交→回复，原连续字幕窗保留；角色发声期间暂停识别，尚未完成双向同时讲话/自然打断。VAD参数在原API/语音设置；绿色麦克风现已获用户确认：有字幕且自动回复；准确率和长时表现仍未验收。

原日记客户端注释明确生成来自云端memorizer，不是已找到完整本机总结算法。现复用原日记窗口和relay列表/summary/read，接本地已读、当前想法与日期统计；配图仍无。新增自有等价整理：设置日记/记忆页手动整理，或用户开启默认关闭的自动整理（6轮）。额外调用自有模型，只分析本角色最近最多6轮已完成会话，不读取既有私有记录；新记录固定仅本机，后续发送仍须总开关+单条许可。提示词页可编辑实际日记/记忆任务模板，不混入聊天。生成内容是可编辑候选，未验收准确率/成熟长期记忆。

原聊天、STT、TTS、视觉型号在现有Windows证据中未确证；Whisper是订阅档位，不能当识别器。相机/屏幕是图片帧上行，具体服务端视觉/视频模型未知。当前依据[模型与记忆复核](reverse/00-report/MODEL_MEMORY_AUDIT_20261113.md)，优先于下方旧阶段描述。当前文档脚本work/sync_continuous_memory_docs.py；旧sync_*会覆盖新结论，不再运行。

48项回归、10项隔离原生契约、11项IL及全方法栈检查通过。continuous-smoke.json是原二进制PCM→VAD→真实微软识别→一次mock回复的合成整链；不是真人验收。未额外自动调用付费LLM；实际UI/连续语音和整理质量待核对。程序已按身份重启，证据/文档ZIP在outputs/20261113/character-recovery；不是新安装器。

## 2026-11-13 语音可见性与流式字幕（当前）

用户已确认打字和等待均有动作。最新缺口是语音松开后输入窗隐藏，导致看不到识别结果；原录后识别没有实时字幕。本轮改长按释放为保留原text输入窗，接本机System.Speech实时临时字幕，原提示区500ms更新、长句换行；松开确认final只发一次，失败回退整段识别。新视觉与真人流式结果待用户确认，不能把后台成功等同体验已通过。

34项回归、6项原生隔离契约、10项IL检查通过。真实合成分块流在结束前得到9次预览，首条约2秒；不是真人准确率证明。当前依据[语音反馈专题](reverse/00-report/VOICE_FEEDBACK_20261113.md)、windows-live-smoke.json，优先于下方旧阶段“文字动作未通过/录后识别”描述。当前文档同步入口work/sync_voice_feedback_docs.py；不要重跑旧sync_*覆盖新结论。

## 2026-11-13 交互动作第二轮更正

最新现场反馈只确认说话时有动作，打字及发送后等待动作未通过；不能将此前笼统反馈视为全部动作验收。已分离local.typing与local.activity，避免typing.stop覆盖等待，检查并补回原动画自动复位的参数，Ani优先使用已有phone动作。33项桥接回归、5项隔离动作契约、9项IL检查通过；最新真实视觉表现待确认。

旧真人反馈为有提示无正文、RMS24/峰值563。受限音量补偿后，最新现场8470ms/RMS30/峰值445录音已recognized，随后audio_sent（首音频10665ms）；原生监听→等待→发声→空闲有记录。后台识别/推送链已有一次实际证据，识别准确性、实际听感及打字动作仍待用户确认。合成和降低20倍音量测试也通过。详见[交互专题](reverse/00-report/INTERACTION_STATE_20261113.md)及microphone-metadata.json，本段优先于下面旧阶段“尚未通过”的历史描述。

## 已确认

- 用户实际确认：角色模型真正切换、文字输入有回复；此前已确认原应用内选项卡、配置读取、人物 +/-、设置最大化正常。不是只修改 UI 名称。
- 原 CharactersBuildConfig、catalog 和场景 bundle 对账为 8 角：Yuki、Nixie、Bot、Raccoon、Jareth、Ani、Mika、Valentine。平台均为 Windows64（19），本次清点的 CAB 序列化依赖无缺项。9 个补充文件已经保真复制到改造副本；不代表逐一真人验收所有角色动作。
- 原“UI 换了模型不换”的直接阻断是性能追踪器在 Sentry 初始化停用后抛错。现选择原包自带 NoOpPerformanceTracer，避免遥测破坏场景加载、语音及中断逻辑。修复后 Ani 实际场景 INITED、本地推理插件初始化成功。
- 客户端直开 EXE 可自动启动缺失的桥接；原 UpdateData 钩子检查健康、重试连接和空目录。已实测单独停止核对身份的桥接，客户端保持运行，新桥接自动恢复且 WebSocket 重连成功；不是长时稳定性证明。
- 本机存在微软 zh-CN 识别器 MS-2052-80-DESK，已选择并启用。真实本地合成中文音频→识别器测试返回“你好今天天气很好”，最新识别耗时见 windows-stt-smoke.json，无麦克风访问、无网络 API。真人麦克风尚未通过：上轮已收1045帧但识别无文字；新增音量/时长诊断、原输入窗识别字幕，修复EOF二次识别覆盖已识别文字，并裁去长静音。最新现场复测待用户确认。
- 48 项本地回归通过；模型调用使用 localhost mock。用户现场文字测试确实使用自有模型；代理没有额外自动付费模型验收。

## 使用

1. 根目录 启动Animates自用版.cmd 调用 work/start_mod.ps1；精确客户端入口 work/mod_workspace/Animates.exe。现在直开该 EXE 也有原生桥接恢复，但必须保留相邻 work/bridge_env、Python 基础运行时和脚本，本版仍不是独立安装器。
2. 右键角色→设置。新版底部为“原生设置、API / 语音、角色 / 视图、提示词、日记、记忆”。全部沿用原 WebView、宿主 nativeApiFetch 和原 Unity 消息，不打开浏览器。
3. 角色切换使用原 CHARACTER_CHANGED；视图使用原 SET_VIEW_MODE：透明桌宠、带背景桌宠、画中画、放大/全屏、全息。此前用户没看到新入口，已加入资源哈希版本 URL 防旧缓存；新版“角色 / 视图”入口用户已确认出现；具体模式变化仍未逐个验收。
4. 右键后原四角标记加亮，关闭菜单后保留约 8 秒，复用原拖拽检测、OnResizeEnd、分辨率和 PlayerPrefs；设置页 +/- 保留。用户已确认新版四角明显且能拖动。
5. 设置右上角可收起、工作区最大化/还原；收起后右键→设置恢复。人物收起/恢复沿用本机窗口接口。
6. API / 语音可配置自有模型、独立思考协议、TTS、视觉及识别。本机识别默认 windows、zh-CN、启用，不要填 API 密钥；PTT有流式临时字幕；原连续开关已接本地VAD，用户确认有字幕且自动回复。
7. 模型为用户网关 deepseek-v4.1-flash；当前该 endpoint+model 档案关闭思考，其他模型不继承。DeepSeek thinking 与兼容 reasoning_effort 区分。每个网关支持的档位仍须实际验证。
8. TTS 仍是 Edge-TTS zh-CN-XiaoxiaoNeural，可改自有 /audio/speech；不是 Ani 原音色，仍依赖微软在线 TTS。视觉 API 为空/关闭；视频通话未完成。

## 数据与诊断

- 凭据仅在 work/bridge_config.json，界面不回显、空值保留，原子保存并有本地备份。不得打包配置、备份、用户 SQLite、原始日志。
- work/local_data/animates.sqlite3 存角色提示词和手工日记/记忆、软删除及快照。总许可 include_local_context 和单条 send_to_api 同时开启才随请求发送；默认均关闭。提示词编辑仅限自有后台拥有的模板，原厂隐藏提示词未知。
- Bridge 的音频/图像只在内存暂存：PTT 最长30秒，Windows STT 通过子进程 stdin WAV 管道识别，子进程超时/取消会收尾；图片每来源只保留最新一帧随下一轮发送，不进入后续图像历史。原应用录音器/日志尚未全面审计。
- /health 和 /api/local/status 提供无正文/密钥的状态、输入计数、时延，以及 native_state 实际场景/视图/时间。不要将选择器选中值当实际模型。原输入窗口增加连接/识别/错误提示。
- mod_runtime/native-runtime.log 是原生恢复事件；native-bridge-owner.json 记录真实服务 PID/创建时间，处理 venv 启动器与实际 Python 子进程差别。脚本停止/重载仍核对路径、命令行和创建时间；不杀未知监听者。

## 工程入口

| work 下文件 | 用途 |
|---|---|
| bridge_server.py、bridge_http.py、bridge_engine.py | 本地服务、原协议、分句 TTS、PTT、模型队列 |
| bridge_settings.py、model_protocol.py、bridge_protocol.py | 脱敏配置、模型思考协议、原二进制边界 |
| windows_stt.ps1 | 本机 System.Speech zh-CN，或可选已安装 en-US |
| local_store.py | 本地编辑、角色隔离及发送许可 |
| native-settings/local-settings.js/.css、local-input.js | 原应用内页面及输入反馈；资源按内容版本化 |
| native-settings/LocalRuntime.cs、LocalWindowActions.cs | 原线程恢复、bundle 本地映射、实际状态、四角/窗口 |
| patch_window_actions.ps1 | 原 DLL 钩子与 NoOpPerformanceTracer；保留 recovery-fix-backup-20261113 |
| stage_character_bundles.py、audit_characters.py | 复制原 catalog 匹配资源、只读 UnityPy 对账 |
| verify_recovery_patch.ps1 | IL、无遥测契约、原生四角、Unity corlib 校验 |

DLL 脚本使用 Windows PowerShell 5，应用前关闭改造客户端；不使用 pwsh7 导入 System.Private.CoreLib。原安装器、work/extracted 保留不改。依赖锁定 work/bridge-requirements.txt；桥接 Python 环境依赖本机基础运行时。UnityPy 清点使用 Codex 标准 Python＋work/audit-python-lib，不是 bridge_env。

```powershell
# G:/animates/work
& ./bridge_env/Scripts/python.exe -m unittest -v test_bridge_console test_native_local test_model_media test_character_catalog
& ./bridge_env/Scripts/python.exe test_windows_stt_smoke.py
& ./bridge_env/Scripts/python.exe deploy_native_settings.py
```

不要再运行旧 sync_native_docs.py、一次性 update_native_controls.py 或旧 finalize_startup_fix.py 覆盖当前交接；交互修正以 sync_interaction_docs.py 增量同步；旧 sync_recovery_docs.py 会覆盖较新结论，不再运行。停止后运行部署和补丁，再从启动器启动；临时重载桥接的恢复已有实测。

## 仍未完成

真人按住说话→本机 STT→模型→语音回复和交互动作仍需现场验收；新视图入口和四角拖动已通过，具体视图模式尚未逐个验收；字幕、口型/动作/真实打断、长时稳定性未全面验收。日记/记忆整理已实现但质量待验收；QQ/Telegram、联网搜索、电脑控制、真实视觉及完整视频通话仍未实现。

部分厂商初始化、更新和性能遥测已关闭，但没有抓包证明所有出站均移除；本轮不能称完整离线闭环。之前启动器编码错误曾回显配置密钥，已修复脱敏异常，密钥轮换仍待用户自行完成。

证据及本轮文档包：outputs/20261113/character-recovery/；包括 inventory、staged-bundles、recovery-check、Windows STT smoke、IL检查、33项回归及哈希。没有重新发布完整安装器；2026-11-12 原重封装 EXE/ZIP 是历史基线，不含本轮改造。
