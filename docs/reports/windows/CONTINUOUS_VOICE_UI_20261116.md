# Windows 实时语音动作、折叠与日记窗口更新

> 后续更正：麦克风默认跟随/拖动及当前辅助DLL以 [MIC_BADGE_PLACEMENT_20261116.md](MIC_BADGE_PLACEMENT_20261116.md) 为准；下文20e5哈希与96像素是上一版记录。

日期：2026-11-16，UTC+8。当前自用副本已部署；这是增量更新，不是完整安装器。用户最新选择：**保持 DeepSeek，等待原网关恢复**。聊天无回复尚未恢复。

## 当前行为

- 连续语音不再以 phone/typing 作为监听或等待兜底。存在原 listening/thinking 状态则优先复用，否则保持原自然待机；等待600ms后可出现一次短暂的原疑问粒子，最长1600ms。该提示是自用等待反馈，不是恢复出的原厂思考动画。文字输入原有动作策略保留。
- 根据用户第二次反馈，默认彻底折叠“正在听”“听到”和原输入区域，只留下麦克风小图标。点击展开查看识别、回复状态和原输入框，再点收起。保留原DOM和草稿；进入连续模式时有草稿则不自动折叠。错误时图标变色，展开显示具体失败原因，避免旧识别结果遮住模型错误。悬浮提示不泄露转写正文。
- 角色名字打开的原日记窗口新增收起、最大化、还原。收起沿用设置窗口的隐藏机制，再点名字恢复；不是任务栏最小化，不销毁原页面。原关闭按钮保留，最大化采用当前显示器工作区。

## 原方案核对与验证范围

八角色场景资源静态核对见 `work/voice-ui-audit-20261116-125652/activity-assets.json`。Yuki、Valentine有listening，其余没有统一倾听/思考动作；Ani的typing位于手机动作链，不能假设所有角色都有不拿手机的思考动画。Mika的多个组件不是多个角色。

本轮执行：Windows PowerShell 5编译；15项LocalActivity契约、3项既有主动接话取消契约、12项新DOM契约、6项既有换装DOM契约通过。9项真正Unity主线程/窗口探针通过，证据 `work/voice-ui-live-20261116-135256/results.json`。探针活动为短时合成状态，不启动麦克风或调用模型，不等同真人连续对话通过。

实际Ani探针确认原身体idle、phone未启用，独立疑问粒子来源为原ParticleEffectPlayer。当前DPI1.5：展开输入720×144物理像素，图标窗口96×96（64×64逻辑像素）；三轮展开/折叠6次横向锚点偏差均0。原日记1290×990→1920×1008→1290×990，隐藏后原窗口可重新打开。首次测量因窗口已经自动折叠而失败，保留 `work/voice-ui-live-20261116-134453/results.json`，修正测量前先展开后重验。

用户已反馈实时语音不再拿手机；最终图标视觉、日记交互和全部角色等待效果尚未获得人工确认。原透明窗口未被自动化窗口清单枚举，未用截图冒充视觉验收。上一轮125项Python回归属于语音缓冲更新，本轮没有重新运行，不算本轮新增证据。

## 无回复诊断：未恢复

现有客户端连续模式已连接本机桥接，接收音频帧无非法帧；实际最终识别成功，观察到释放后331ms完成识别。随后原聊天模型多次约5秒连接失败；并非只因取消手机动作而没有输出。

原网关GET模型目录曾超时、后来返回HTTP200（2554ms），但不能据此判定推理恢复。通过原生WebSocket提交一条明确标记的固定接口测试仍失败（5157ms），见 `work/voice-reply-20261116-144241/results.json`；独立固定短POST同样ClientConnectorError/ConnectionResetError（5219ms），见 `work/native_runtime/voice-ui-post-diagnostic-20261116.json`。没有正文和音频，不标成功；未转录用户识别文本。

百炼模型目录接口返回200，只证明该目录可连接，不证明另一模型完整推理通过。原网关直连与本机既有代理路径均观察过超时；原因可能在网络线路/代理/上游，尚未定位，不认定厂商服务整体故障。未修改系统代理或网络设置。

用户明确选择保持 `deepseek-v4.1-flash`。本轮未更换聊天地址、模型、Key或语音配置，不再等待切模型许可。后续原网关恢复后，用一条固定短消息检查完整正文→TTS→原客户端链；目录200不足以验收。

## 修改、构建与恢复

修改入口：`work/native-settings/LocalActivity.cs`、`LocalWindowActions.cs`、`LocalRuntime.cs`、`local-input.js`、新`local-diary.js`，及原input/diary HTML资源引用；工具为 `work/test_local_activity.ps1`、`test_voice_ui.cjs`、`verify_voice_ui_runtime.py`、`verify_voice_reply.py`、`audit_activity_assets.py`、`package_voice_ui_update.py`。LocalWardrobe仅随同编译，未新增换装业务。

修改前备份：`work/voice-ui-backup-20261116-130304/`，第一版文本小条另存iteration1。构建用Windows PowerShell 5执行 `work/compile_runtime_depth.ps1`；停止/启动仍用 `work/stop_mod.ps1` / `work/start_mod.ps1`。最近客户端日志 `work/mod_runtime/client-20261116-134238.log`；桥接18081、诊断6，最后观察PID37108、1个Ani连续会话。瞬时进程状态不作为长期稳定性验收。

当前辅助DLL SHA-256：`20e5b57c18e142a483ba077ccb9daf3c85cf8c0d9a01efdf86f5d0e9926b89b1`。

原已改Assembly-CSharp保持：`18bb1e2b48b1a1f51ba50871f0c03a264ea4beb322f72ea28bd2bb81574f08e5`。旧工具硬编码的a94辅助DLL属于旧基线，不能作为当前校验值。输入JS缓存89a3fe6e901d、日记JS缓存a6ff7fe65860；源与部署脚本一致。

新增文件探针仅接受白名单操作及32位随机标识，状态强制覆盖最多4秒；不接收任意代码或启动麦克风。原安装器/解包基线、资源、Android、记忆许可和用户资料不改；没有新增依赖或模型下载。

## 文档与交付

同步根AGENTS/HANDOFF/CHANGELOG、功能清单和副本docs。`outputs/20261116/voice-ui/<时间戳>/`保存本轮增量代码/原页面/辅助DLL、专题、脱敏验证与使用说明，排除配置、Key、用户DB/转写/录音和原始日志。仅用于已有匹配Windows副本，仍需要原资源、Python桥接、WebView2等；不是独立安装器。新包自排除哈希清单、ZIP哈希、源/副本/包内文档一致性和本机已配置Key扫描由打包脚本核对，历史交付不覆盖。
