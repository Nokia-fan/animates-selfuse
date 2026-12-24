# 阿妮 Android 百炼语音延迟对照

## 2026-12-11 · 697516 内置 LLM 独立检测

桌面双击「双击检测阿妮LLM.cmd」可测试一次当前 697516 APK 的内置聊天配置。源码 work/android_ani_trial/tools/check_ani_llm.py 和 check_ani_llm.cmd。电脑三轮固定文本及一次启动器检查均按要求返回，雷电隔离版冷启动及单独聊天检查各失败一次，随后实际输入框连续发送四次均收到正文。手机无回复的具体原因待查。见 apk-reverse/MOBILE_ANI_BAILIAN_COMPARISON_20261203.md 的 12 月 11 日补记。

脚本只请求 APK 内聊天网关，不调用语音或历史对话。命令行参数 --apk 可指定同一格式的内置体验版，--rounds 可选 1 至 6，--output 使用新文件保存脱敏数据。桌面脚本与 APK 放在同一目录，双击入口使用本机 G 盘 Python。首次三轮首字 4893、3800、4946 毫秒，HTTP 200，全部收到指定测试串及流结束标记。Windows 双击入口另测首字 4580 毫秒。统计来自 work/android_ani_trial/evidence/llm-20261211/standalone.json 和本次启动器输出。

雷电 127.0.0.1:5557，隔离包 SHA-256 为 9108b4b36f8af9465f9b4fb5334de5898461afc113c084b8ac2003c616d75f5b。内置默认配置读取通过。FriendChecks.chat 一次 HTTP 200 后记录思考事件，结果为失败，具体错误类型未由监听器保留。一次进场显示重新连接失败。此后手动路径输入 Hello_Ani 至可见正文约 4955 毫秒，继续三次均有实际文字，记录在 ldplayer-text.json。其 elapsedMs 含轮询和界面树抓取。当前打字使用 15 秒连接、90 秒读取超时，开场另有 12 秒计时及 96 token 上限。真机保存的自选设置和网络状态尚未知。测试 UID 已卸载，临时验证包已清理，雷电调试设置恢复。本次仅增加诊断工具，桌面 APK 保持原哈希。

## 2026-12-11 · 697516 个人内置 API 版取代桌面普通包

按用户要求修改 AGENTS.md，今后运行 work/android_ani_trial/tools/package_ani_trial.py 默认生成内置版。friends/build_friend.py 支持新版本，SignFriend.java 改为直接从文件签名，FriendChecks.java 改为比对桌面音色。桌面 阿妮体验版-697516.apk 对应 outputs/Ani-Android-Trial-Embedded-697516/Ani-Android-Trial-Embedded.apk，SHA-256 为 0e83498000095cdbeec8d21beeefc9b10803a78d4511fb5a9508ea6e02746eb3。内置本机网关聊天、TTS、STT 三项密钥，已核对包内配置和初始化组件、697475 同证书、v3 验签及桌面哈希。首次启动自动写入，已有设置保留。仅限个人使用，密钥可提取。本次按要求直接交付，未做设备复测。旧普通包说明仅适用于中间基包。

## 2026-12-11 · 阿妮体验版 697516 桌面导出

使用 work/android_ani_trial/tools/build_offline_probe.py --native 重新构建非调试体验包，输出 work/android_ani_trial/outputs/20261211-193458-571690/Ani-trial.apk，桌面交付名为 阿妮体验版-697516.apk，配套 阿妮体验版-697516-说明.zip。SHA-256 为 26dd9f8cc03fc38939771afe06e870c85a4b858b493b1a214b507a78cf14bcb9。与 697475 同包名、同签名，v3 验签和 16 KB 对齐检查通过。Java 源码哈希、classes4.dex 与 Windows A 配置均与 697516 普通验证构建一致。覆盖安装沿用本机设置，百炼直连需选对应地址并配置密钥。雷电直连历史测试 10 轮，完整复验和本次真机覆盖安装待验。详见 apk-reverse/MOBILE_ANI_BAILIAN_COMPARISON_20261203.md。

2026-12-03。用户同意在雷电的合成录音测试中调用百炼同款 DeepSeek，新增模型用量最多 1 元，最多 80 次请求。首声计时从测试录音中最后一个有效语音帧到回复第一个实际播放的有声帧。回执目录为 `work/android_ani_trial/evidence/latency-optimization-697476`。

## 测试条件

### 实测结果

| 测试路径 | 正确识别并出声 | 说完到首声中位 | P90 | P95 | 最慢 | 模型写出至首段正文中位 |
|---|---:|---:|---:|---:|---:|---:|
| 原网关，两批合计 | 57/60 | 3.628 秒 | 5.173 秒 | 5.894 秒 | 6.859 秒 | 1.925 秒 |
| 百炼，电脑计量转发，两批合计 | 60/60 | 2.4525 秒 | 2.849 秒 | 3.127 秒 | 3.932 秒 | 0.6315 秒 |
| 百炼，安卓直连，单窗 | 10/10 | 2.2375 秒 | 2.743 秒 | 3.557 秒 | 3.557 秒 | 0.4395 秒 |

原网关 60 轮均正确识别，其中 3 次模型响应头超时，无声轮按失败计入。表中首声耗时按出声轮计算。百炼两批各 30 轮单独过线，中位数分别为 2.4735、2.426 秒，P90 分别为 2.754、2.849 秒，P95 分别为 3.143、3.127 秒。原网关的 57 个出声轮均记录到思考内容，百炼三个计时组的 70 轮均只收到正文。首正文至首批合成音频的中位数由原网关的 0.730 秒变为百炼转发的 0.7895 秒、直连的 0.763 秒。实测提速主要发生在模型返回正文之前。两条路线也采用不同的禁用思考参数和输出上限，本次试验不能将收益完全归因于单一变量。

70 轮全部逐字匹配，均产生动态字幕、完整归档一次、音频播放完整，AudioTrack 欠载次数和播完待交付的角色帧数均为零。直连独立样本只有一窗 10 轮，按三窗 30 轮规则尚待整批复验。此次没有评定真人麦克风、手机外放声学和音色听感。

三次清理结束后的独立冷启动可交互时间分别为 7.256、5.792、5.729 秒，均在角色准备好后撤去黑底头像和白环。转发对照期间六次冷启动为 6.740、26.788、11.052、8.272、6.344、5.921 秒，其中最慢一次的引擎准备耗时 21.961 秒。清理与归档在部分窗口同时进行，无法凭这些样本判定慢启动的唯一原因。直连计时窗进场为 7.148 秒。已核对 `ldplayer-entry-697516-*.png` 的黑底圆头像、白环及 `ldplayer-caption-697516-*.png` 中角色下方独立字幕与输入栏的位置。

本轮新增计量共 79 次，包含开场、冒烟和对照，在发送前合计保守预留 0.679996 元。复验完成后两种测试 UID 均已卸载，测试端口转发已撤销。计算明细及各次原始回执的 SHA-256 见 `bailian-comparison-summary-20261203.json`，复核代码为 `work/android_ani_trial/tools/score_bailian_comparison.py`。下一步为直接连接版本的两批独立复验，需新增模型请求次数授权。

### 计时方式

雷电实例位于 `G:\LDPlayer14`。模型为 `deepseek-v4.1-flash`，温度 0.8，百炼对照输出上限 256 token，原网关对照为 1024 token。沿用实时 ASR、当前 Windows A 音色、默认语速音高及阿妮角色提示。每批三个独立冷启动窗口，每窗十种合成录音，包含一分钟空闲后继续对话。记录字幕、逐字识别、单次提交、语音完整排空、角色音频供帧、云端首正文及冷启动。延迟合格线为中位数 3.5 秒、P90 5 秒、P95 6 秒、最长 8 秒，两次整批都要通过。

697515 两个正式计时批次使用测试电脑逐请求计量并转发模型流。697516 为 Android 自身实现百炼请求格式。直连验证构建在每次 POST 前向本机预留额度，手机端 HTTP 客户端负责向百炼建连和读取正文。另有一份按相同产品源码构建的普通验证 APK，用于离线核对签名、安装和进场。测试使用 `.validation` 包。用户现有正式包为 697475。

### 配置及复现

- 相关改动在 `work/android_ani_trial/engine/src/local/animates/selfuse/ApiClient.java`。使用 DeepSeek 协议并选择百炼北京官方兼容地址时，显式的开关映射为 `enable_thinking`。其他网关继续使用相应的协议。原始产品代码已通过九项请求格式检查。参考[百炼 DeepSeek API](https://help.aliyun.com/zh/model-studio/deepseek-api)。
- `work/android_ani_trial/tools/bench_bailian_comparison.py` 使用 `qa_model_budget.py` 逐次预留，包含开场与重试。预留按北京峰时每百万输入 2 元、输出 8 元计算，UTF-8 字节数及模板按保守上界估计，工具限额为 0.9 元。正式账款以服务商账单为准。参考[百炼模型价格](https://help.aliyun.com/zh/model-studio/model-pricing)。
- 697515 的 `--record` 为 `work/android_ani_trial/outputs/20261203-092704-383731/build.json`。本轮 697516 带计量的验证构建在 `outputs/20261203-122120-280713`，普通验证构建在 `outputs/20261203-122438-294033`，均从 `work/android_ani_trial` 起算。两个构建的 APK SHA-256 分别为 `edc0c237cf6c9fbcd43df17c4e60358fd2b4604eb297de1416714ec49b2eeb87` 和 `ad26deaa4f7c8d48e333ad30787c10dc1e0b21cc39dd3153a300a55759e692bd`。v3 签名与基准一致，435 个未修改条目逐项比对一致。
- 直连验证专用源码片段为 `tests/BailianBudgetGuard.java.inc`，使用 `work/download_tmp/android_toolchain/watchdog-probe/build_697516_validation.py` 生成隔离构建，普通验证构建使用同目录的 `build_697516_plain_validation.py`。普通版本没有测试额度服务依赖。历史 697515 源码差异可从 `work/android_ani_trial/backups/before-bailian-697516` 恢复到独立副本。测试收据和预算台账保存在证据目录，原始订单及鉴权内容不写入交接。

## 中间产物清理与恢复

697496 至 697511 的 16 份历史隔离 APK 合计 4,993,949,536 字节。差分备份合计 7,509,155 字节。每份都在磁盘上还原了完整签名 APK，核对构建记录的 SHA-256 后才删除原独立副本。各版构建目录保留 `Ani-trial-validation.qa-delta.zip` 和 `build.json`。恢复所需基准为 697515 的 `outputs/20261203-092704-383731/Ani-trial-validation.apk`，SHA-256 为 `ba7e3116aa2218d455c3b329d725a1440d68b98d3e67ee4d98c75c5257da7df0`。以下示例在项目根目录执行，目标文件须尚未存在。

```powershell
$trial = 'G:\animates\work\android_ani_trial'
$old = Join-Path $trial 'outputs/20261203-000318-332022'
$baseApk = Join-Path $trial 'outputs/20261203-092704-383731/Ani-trial-validation.apk'
& 'G:\animates\work\bridge_env\Scripts\python.exe' -B "$trial/tools/archive_validation_apk.py" restore "$old/Ani-trial-validation.qa-delta.zip" $baseApk "$old/Ani-trial-validation.apk"
```

另删除 20 个旧构建中的 3,555 个展开资源和原生库副本，各自与保留签名包内的相应条目逐字节哈希一致，合计 7,821,140,821 字节。它们多数原为硬链接，该步骤执行时卷可用空间仅净增 10,899,456 字节。另清除三个旧测试暂存目录中的 13 个 APK、签名索引和合成录音文件。清单见 `qa-apk-archive-20261203.jsonl`、`duplicate-staging-cleanup-20261203.json`、`stale-fixture-cleanup-20261203.json`。
