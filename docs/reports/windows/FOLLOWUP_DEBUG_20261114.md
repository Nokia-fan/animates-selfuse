# 主动接话部署后调试与背景切换修复

日期：2026-11-14（Asia/Ulaanbaatar）。本报告是本轮桌面调试依据，补充并优先于FOLLOWUP_IMPLEMENTATION_20261114的“真实主动音频尚未下行”状态；不代表所有原客户端功能已验收。

## 实际发现与修复

1. 开发接口/console/cancel原来只取消用户回复，不取消主动接话，却返回成功；/console/clear也未终止接话。新增两项回归先复现失败，再修正：取消/清空均走note_activity('stop')，停止并解除后续链。原角色自己的character.speech.stop已走该路径，未改变原菜单。
2. 健康状态busy原来只看用户回复，主动任务运行时错误报空闲；手动整理也未避让主动任务。现将主动任务纳入busy和手动整理门控。忙碌状态、拒绝并行整理以及取消/清空有测试覆盖。
3. 实际画中画/角色/透明模式组合切换出现ArgumentOutOfRangeException，停留FadingOut。栈定位到SceneBackgroundsController.ChangeActiveBackground的int重载：找到unloadingBackgrounds中的目标后，先切背景再RemoveAt旧索引；立即切换经CheckIfNextIsLoaded清空该列表，索引失效。新patch_background_reuse.ps1仅重排这8条现有IL：先从卸载列表移除复用背景，再执行原切换。保留原淡入淡出、角色、背景和NoOp遥测逻辑；不是吞掉异常。写入前备份、核对唯一指令结构/分支及IL栈，InspectOnly可验证顺序，重复执行不会重复修改。
4. 全量发现测试时，一个旧语音脚本Engine(None)已不兼容连接器初始化，且三个旧smoke脚本导入即执行。修正为有效隔离Settings、main保护，输出改为G盘时间戳文件，避免覆盖历史报告。两份被旧脚本重生成的11-13 JSON已先保存本轮副本，再从11-13 15:00历史交接ZIP恢复归档版本；恢复来源和哈希见smoke-history-restoration-20261114.json，不声称知道被覆盖前是否还存在未归档修改。历史ZIP不改。

## 实际运行验证

| 项目 | 结果与范围 |
|---|---|
| 修改前复现 | 新增2项测试均失败，分别确认取消假成功及busy误报；第一次全量103项含1个旧smoke导入错误，不算全部通过 |
| 修复后回归 | 102项通过，101.394秒，tests-followup-debug-final-20261114.log。含主动、对话/音频、连接器隔离、记忆/日记和预算等既有回归；不是102项真人操作 |
| 原生辅助取消 | 已部署DLL的匹配/不相关/过期响应3项隔离反射契约仍通过；辅助DLL未改，上一轮哈希继续有效 |
| 真实原客户端 | 实际运行桥接上的唯一Ani会话，通过既有console/chat提交一条固定测试句；临时开启10秒等待/最多1次，结束后恢复原false/30秒/1次，并再次读取核对。没有打开外部连接器或新增本机资料发送许可，已有上下文发送遵守当前配置；该角色存档包含这条测试输入 |
| 真实普通回复 | deepseek-v4.1-flash首流片段5784ms、正文5785ms、首句TTS164ms、首音频5952ms，音频1710ms，发送完成7761ms |
| 真实主动回复 | 实际定时触发且模型这次没有跳过：首流片段5264ms、正文5267ms、首句TTS72ms、首音频5398ms，音频9548ms，发送完成14673ms；每轮尝试1次，没有循环调用 |
| 原音频推理回执 | 原Unity日志两条OnRealtimeAudioDone，分别对应普通/主动response ID，生成音频1.710/9.549秒。证明真实原客户端音频推理路径接收并完成生成，不等于已听过扬声器、用户实际听见或speech.done播放完毕确认 |
| 重复视图/角色 | 修复后8次原生回执全部通过：Ani→PiP、Mika、背景、透明、PiP、透明、Ani、透明；均scene_initialized=true，视图Steady。PiP实际300×450；最终恢复Ani/Compact。不是本轮重验8个角色和全部5种模式 |
| 原生异常 | 新日志client-20261114-214008.log在上述操作后ArgumentOutOfRange/NullReference/IndexOutOfRange计数均0；不能证明不存在所有类型异常或长时稳定 |
| 识别 | Windows本机合成中文音频→真实识别通过，547ms，衰减20倍结果一致。独立continuous smoke通过原二进制帧/VAD/临时字幕/最终识别→mock回复，live smoke首临时结果674ms、9次更新；均未使用真人麦克风、未调用云端STT |
| JS/设置 | node --check仍通过，未修改原设置JS；原设置新增控件的可视操作本轮未验收。Windows自动化未返回原Animates透明窗口，未伪造目标句柄或启动第二份应用；现有原生操作接口不是截图验收 |

两次线上测量在本机回归运行期间取得，不能当长期基准。首音频主要等待模型约5–6秒，Windows TTS首句约0.07–0.16秒；全部发送时间含语音时长。未查询价格或更换模型，也不宣称语音连续性、真人打断/声学回声、识别准确度已全面解决。

## 文件、构建与回退

- 产品修改：work/bridge_http.py及work/mod_workspace/Animates_Data/Managed/Assembly-CSharp.dll。功能清单work/client_features.json同步本轮结论。
- 新工具：work/patch_background_reuse.ps1、work/verify_followup_runtime.py；测试：test_followup.py及3个smoke脚本。无新依赖/下载，环境和临时目录均沿用G盘。
- DLL修补：先work/stop_mod.ps1，Windows PowerShell5执行work/patch_background_reuse.ps1，再加-InspectOnly检查；用work/start_mod.ps1启动。未经完整源码重建，不称完整Unity工程。
- 新Assembly-CSharp SHA-256：18bb1e2b48b1a1f51ba50871f0c03a264ea4beb322f72ea28bd2bb81574f08e5；修改前：cd6e4b661b979224a324ca51d360afa92b72e141ad5e0610e1c080435c65ba02。
- 备份work/followup-debug-backup-20261114-212939：HTTP、测试、功能清单和修改前Assembly-CSharp。回退先身份核对停止，恢复该DLL及HTTP等配套文件，再启动；未执行回退实测。
- 当前原客户端与桥接已启动，18081/诊断6，1个Ani连接、连续语音开启；主动接话保持false，等待30秒、最多1次。不安装计划任务，不改Android或原包基线。

安全证据在work/native_runtime：followup-runtime-probe-20261114-214112.json、followup-native-actions-20261114-214214.json、followup-debug-verification-20261114-214313.json，以及本轮STT/连续/live时间戳结果。回归全日志和原客户端日志只本机保存，不进交接包。

同步HANDOFF/CHANGELOG、本报告、原实现入口和工作副本docs。新时间戳文档ZIP在outputs/20261114/followup-debug，仅文档/安全摘要/恢复来源与哈希，排除密钥、配置、DB、用户正文和原日志；不是新安装器。程序已有改动在本机工作副本，旧客户端发布包不会自动包含新DLL。

下一步仍是可视原界面与真人麦克风/听感、接话中断的实用验收；视觉视频、搜索、电脑控制、外部平台和独立迁移等既有缺口见功能清单，不能据此称“所有功能正常”。
