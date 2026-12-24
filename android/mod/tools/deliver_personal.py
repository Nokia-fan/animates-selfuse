"""Validated v11 personal continuity milestone; immutable source/docs companion."""
import datetime,hashlib,json,shutil,sys,zipfile
from pathlib import Path
from deliver_usability import ROOT,PROJECT,read,prepend

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1048576),b''):h.update(chunk)
    return h.hexdigest()

def main():
    build=read(ROOT/'build/latest.json');meta=read(ROOT/'build/validation-latest.json');qa=Path(meta['output']);out=Path(build['apk']).parent
    assert build['version_code']==697411 and meta['source_release']['sha256']==build['sha256'] and not build['debuggable']
    assert sha(Path(build['apk']))==build['sha256']
    for name,value in build['source_sha256'].items():assert sha(ROOT/name)==value
    phases=['memoryseed','memorymigration','personalstore','memoryprotocol','personalworker','personalchat','personalui']
    checks={name:read(qa/('instrumentation-'+name+'.json')) for name in phases}
    assert all(value['passed'] for value in checks.values())
    synthetic=read(qa/'personal-protocol-summary.json');actual=read(qa/'personal-live.json');final=read(qa/'final-release.json')
    assert synthetic['passed'] and actual['passed'] and actual['source_release_sha256']==build['sha256']
    assert final['release_updated'] and final['api_configuration_preserved'] and final['same_role_history_preserved'] and final['validation_package_removed']
    latest={r['name']:r for r in read(qa/'results.json')['tests']};assert all(r['passed'] for r in latest.values())
    rel=Path(build['apk']).relative_to(PROJECT).as_posix();evidence=qa.relative_to(PROJECT).as_posix();name='MOBILE_PERSONAL_CONTINUITY_20261115.md';support='Animates-android-selfuse-v11-support.zip'
    report=f'''# 手机版本机记忆、日记与上下文连续性

2026-11-15。{build['version_name']} / {build['version_code']}。本专题是本机连续性当前依据；系统小窗/通知/单帧屏幕和原生状态恢复延续v9专题，独立TTS/STT入口延续v7专题。不是原厂服务端算法、提示词或完整原界面恢复。原版四split、桌面程序及历史交付保留；新增工具、依赖、缓存与临时仍G盘。

程序 `{rel}`，{build['bytes']}字节，SHA-256 `{build['sha256']}`。配套 `{support}`。同签名升级已保留原API字段/遮蔽非空Key和同角色显示历史哈希，默认自动任务与资料发送全关，未用正式应用历史做模型请求。测试UID/探针清理以final-release回执为准。

## 使用与权限

在“手机功能→本机记忆 / 日记”查看当前角色资料、未读日记、滚动摘要、自动策略、任务/重试和自用整理模板。每个角色的条目、档案、进度、摘要、任务和模板隔离；自动策略为全局开关。手写条目默认本机，新增/正文改动后先保存、重新预览才能批准发送；编辑有版本冲突检查。删除为本机软删除与修订留档，不假装同时删除原聊天或摘要。

普通聊天只引用“总许可打开＋该条批准”的条目，以及“总许可打开＋当前摘要版本已预览批准”的摘要。修改条目/自动追加日记/更新摘要会撤销旧批准；摘要批准绑定内容和覆盖进度摘要值，旧版本不能批准新版。资料作为JSON背景而非指令加入系统消息，仍受UTF-8字节预算，超限报错，不偷偷压缩或调用额外摘要模型。不是计费Token预算，也未实现相关向量检索。

LLM主动整理和每日日记默认关闭，启用会确认当前API地址＋模型，换目标暂停，须重新保存策略。该生成许可明确允许向此API提供尚未整理的完整归档对话，记忆任务还带之前滚动摘要；与普通聊天引用条目的许可分开。不会自动读取/迁移桌面私有资料、其他App聊天或其他项目凭据。

聊天只声明request_memory_summary空参数工具，严格校验一个已知函数、一个调用、一次续答；保留实际reasoning_content，续答tool_choice=none。工具回执仅表示“完整回复成功归档后排队，尚未生成”，不会冒充记忆已保存。正文提到记忆、固定轮数、截断/网络失败、未知参数/工具、重复工具都不排队。只有最终完整回复归档时，在同一SQLite事务写入目标轮次；图像请求暂不混用记忆工具。

后台记忆仅处理summary＋最多8条memories；日记仅处理diary，不借日记任务偷取记忆。每批最多12个完整轮次/约10000 UTF-8原文字节，首轮单独超预算时明确失败，不裁断原问题；每次worker最多4任务，每项三次后暂停，用户可重试。保留独立进度、重启恢复、事务提交和通用错误类别，不存原服务端错误或密钥到报告。无可靠新资料时允许空摘要＋空记忆，保留已有摘要并完成进度，不编造条目；非空记忆缺摘要仍拒绝。

日记按UTC+8完整自然日，默认02:00；Android JobScheduler最短15分钟并受网络/省电/强停影响，不承诺准点或杀进程后常驻。重新打开与系统允许时补做积压，今天不写成已完成日；旧legacy_导入记录没有原时间，不参与自动日记。多批同日追加同一篇并撤销发送许可/标未读；用户已删除该日期自动日记时不重建。未来时间行不被悄悄跳过；修改系统时间的特殊积压仍需用户检查。

## 数据与构建

ChatStore升schema2，保留原messages/personas/scratch/meta，新增7张personal表。首次从schema1打开前在应用私有files/schema-backups/v1备份DB和存在的sidecar，完成标记在全部复制后写入；备份失败阻止升级，不删原聊天。不把这个首次快照当未来任意版本完整回滚保证。清本角色聊天会清其摘要/进度/请求/任务，保留明确建立的记忆日记条目，页面已说明。

修改入口src/local/animates/selfuse/{'PersonalPolicy、PersonalStore、MemoryConversation、PersonalTasks、PersonalJobService、PersonalDialogs'}；ApiClient/ClientConfig、ChatStore、SelfUseActivity接线；tools/build.py版本/Manifest加入RECEIVE_BOOT_COMPLETED和仅系统BIND_JOB_SERVICE保护的应用JobService，无Windows计划任务/开机自动看屏幕。修改前源备份backups/verified-v9-20261115-1735和candidate-v10-20261115-1841。JDK21/API36/BuildTools36.1/Apktool3.0.3保持，构建tools/build.py --release，测试clone protected-release指实际正式build.json。

来源：EXE自用work/memory_tool.py的一工具一次续答及归档后排队，work/conversation_archive.py的分角色档案/独立记忆日记/进度，work/local_store.py、local_reflection.py的本机资料/自用模板；行为边界依据MEMORY_DIARY_VISION_POLICY_20261114。手机原onboarding记忆卡和远端日记仅提供产品线索，见MOBILE_MEMORY_DIARY_CONTEXT，不冒充已恢复原厂生成提示词。空可靠结果保留旧摘要是本轮实际失败驱动的手机修正；桌面当前代码也有非空摘要校验，本轮没有擅自修改桌面。

## 实际验证与限制

证据 `{evidence}`。雷电14/Android14/Houdini；四DEX及184运行成员与release一致。独立测试UID先安装真实v9建虚构schema1库，再同签名升级本版：DB版本/旧聊天/人设/草稿保持，私有v1备份真实可打开且integrity_check=ok，7新表存在。

'''
    for phase,value in checks.items():
        required=sum(1 for row in value['checks'] if 'passed' in row)
        report+=f'- {phase}：{required}项断言通过，{value["elapsed_s"]}秒；另有观察字段不冒充断言。\n'
    report+=f'''
合成协议总请求{synthetic['dummy_requests']}：分片SSE/JSON工具、reasoning保留、pending回执、未知函数/非空参数/重复调用/length/503/畸形/cancel/预算；实际Activity按钮发送→工具→完整归档→后台记忆、实际下一次请求只发送双许可条目。存储覆盖角色隔离/变更撤权/陈旧编辑/摘要版本、无固定轮触发/不完整不排队、独立日记/遗留未知日/补做/未来行、同日追加/删除不重建、最多三次/恢复、空可靠结果保留旧摘要。worker真实在Android执行，系统持久网络JobInfo/min-period与停用取消核对；不把这当几天省电/重启准点验收。

当前自有网关实际检查只用虚构人物：工具调用和一次续答成功，后台记忆检查与独立日记均提交。虚构资料可能正确地产生0记忆/空摘要，不以强迫模型把虚构偏好当用户真实事实来凑通过；具体数量见personal-live.json，不等同于私人历史记忆质量或长期稳定性通过。普通聊天基础回归、档案/草稿等本版回执如下：

'''
    for key,row in latest.items():report+=f'- {key}：通过，{row["elapsed_s"]}秒。\n'
    report+='''
中间失败保留：v10真实模型因明确虚构资料返回空summary/空memories，严格非空校验拒绝；类型/长度诊断确认后v11允许合法空检查并保留已有摘要，再实测。模拟器曾系统服务超时、窗口激活超时、截图无buffer和虚拟机退出；恢复后逻辑测试可跑，策略截图后续可取得并实际查看。用户不方便手动还原窗口时未强求；程序构建与619MB设备安装之后串行，资源竞争只是相关推测。首次降级验收安装断连未当成功，重新核版本/种子再升级。旧失败在prior-v10及attempts，不删改成全程一次通过。

系统PiP/通知/屏幕与换装沿用此前同实现验收，本轮不重复扩大所有旧结论。真实TTS/STT供应商仍无接口配置，真人麦克风/听感、真机/Android15+、长期省电/持续后台、独立视觉配置、连续屏幕/相机、自然双工和主动接话尚未完成。Nixie第二服装资源仍缺而禁用。正式包只是已覆盖范围的自用客户端，不是原厂全产品离线复原。

平台依据：[JobInfo.Builder](https://developer.android.com/reference/android/app/job/JobInfo.Builder)、[SQLiteOpenHelper](https://developer.android.com/reference/android/database/sqlite/SQLiteOpenHelper)。
'''
    (PROJECT/'apk-reverse'/name).write_text(report,encoding='utf-8')
    summary=f'''## 当前手机版：本机记忆与独立日记已更新（2026-11-15）

当前依据：[手机本机连续性](apk-reverse/{name})，版本697411/v11。模型一工具一次续答→完整归档后排队、分角色本机条目/滚动摘要、双许可/版本批准、独立UTC+8日记与有限重试已接入，默认自动与分享全关。旧schema1实际迁移/私有备份、合成协议/Activity真实发送链及自有API虚构人物检查通过；空可靠结果保留旧摘要，不强迫生成虚构用户事实。正式同签名升级保留原API/历史，无正式历史模型请求。

APK `{rel}`，SHA `{build['sha256']}`；同目录 `{support}` 包含根三文档/专题/源码/验收摘要。详细入口、来源、构建、测试和限制见专题。真实TTS/STT/真人听感与真机/长时后台等仍未验；旧v7/v9验收只按其范围继承，不称原厂后端或全部功能复原。工具/缓存/临时全G盘，原包/桌面/历史交付保留。
'''
    for doc in ['HANDOFF.md','CHANGELOG.md']:prepend(PROJECT/doc,summary)
    agents=PROJECT/'AGENTS.md';text=agents.read_text(encoding='utf-8')
    # Remove this turn's verbose in-progress appendices; the durable checkpoint keeps them.
    for heading in ['## 18:10 当前：v10本机记忆/日记候选已构建，正式手机仍v9','## 18:47 当前：v11修正空可靠结果，构建通过，等待独立回归']:
        index=text.find(heading)
        if index>=0:text=text[:index].rstrip()+'\n'
    note='- 手机版当前连续性依据 MOBILE_PERSONAL_CONTINUITY_20261115.md 的697411/v11：自动/分享默认关、一次记忆工具续答后完整归档原子排队、双许可和摘要当前版本批准；无可靠资料可合法空检查并保留旧摘要。日记是Android条件允许时补做，不保证02:00或强停常驻；模板来自EXE自用，不是原厂。真实TTS/STT服务和真人听感仍未验。'
    if note not in text:text=text.replace('## 目标与现状','## 目标与现状\n\n'+note,1)
    text='\n'.join(line for line in text.split('\n') if not line.startswith('- 手机版记忆/日记当前以 MOBILE_PERSONAL_CANDIDATE_20261115.md'))
    text=text.replace('记忆日记/后台工具仍未做','记忆日记/后台整理由v11连续性专题补充')
    agents.write_text(text,encoding='utf-8')
    checkpoint=ROOT/'CONTINUE_20261115.md';prepend(checkpoint,summary)
    for doc in ['STATUS.md','README.md','MOBILE_SELF_USE_SPEC_20261114.md','MOBILE_DESKTOP_PORTABILITY_20261115.md','MOBILE_MEMORY_DIARY_CONTEXT_20261115.md','MOBILE_SYSTEM_FEATURES_20261115.md']:
        prepend(PROJECT/'apk-reverse'/doc,f'> 后续当前依据：[{name}]({name})，v11新增本机记忆/日记/工具链且有实际限定验收，优先于下方历史未实现时点；原厂服务器和真实语音服务仍未恢复/验收。')
    mapping={}
    for doc in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:
        mapping['docs/'+doc]=PROJECT/doc
        for dest in [ROOT/'docs',PROJECT/'work/mod_workspace/docs']:shutil.copy2(PROJECT/doc,dest/doc)
    for path in (PROJECT/'apk-reverse').glob('*.md'):
        mapping['docs/apk-reverse/'+path.name]=path
        for dest in [ROOT/'docs/apk-reverse',PROJECT/'work/mod_workspace/docs/android']:dest.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest/path.name)
        if path.name not in ['STATUS.md','README.md']:shutil.copy2(path,PROJECT/'work/mod_workspace/docs'/path.name)
    for prefix in ['src','assets','tools','tests','fixtures']:
        for path in (ROOT/prefix).rglob('*'):
            if path.is_file() and path.suffix in ['.java','.json','.py','.ps1','.wav']:mapping[prefix+'/'+path.relative_to(ROOT/prefix).as_posix()]=path
    for path in qa.glob('*.json'):mapping['verification/'+path.name]=path
    for path in (qa/'attempts').glob('*.json'):mapping['verification/attempts/'+path.name]=path
    prior=ROOT/'evidence/acceptance-20261115-181252'
    for path in prior.glob('*.json'):mapping['verification/prior-v10/'+path.name]=path
    if (qa/'personal-policy.png').exists():mapping['verification/screenshots/personal-policy.png']=qa/'personal-policy.png'
    mapping['verification/build.json']=out/'build.json';mapping['docs/work/android_mod/CONTINUE_20261115.md']=checkpoint
    for doc in ['Use-AndroidToolchain.ps1','apktool.ps1','toolchain.json']:mapping['toolchain/'+doc]=ROOT.parent/'android_toolchain'/doc
    readme=out/'README.md';readme.write_text(f'''# Animates Android 自用版 v11

2026-11-15，697411。Android11+/ARM64。覆盖同签名旧自用版，勿先卸载/清数据；配置与聊天保留。手机功能→本机记忆/日记使用本轮连续性，自动/分享默认关闭；后台生成会用确认的自有聊天API与尚未整理的原聊天/先前摘要，普通聊天引用仍需总许可和逐条/当前摘要版本批准。日记默认UTC+8 02:00，受Android限制会补做，不承诺准点常驻。没有可靠新资料可空完成并保留已有摘要。

原八角色、已验有效换装、SQLite档案/人设、独立TTS/STT入口、PiP/本机通知与授权单帧预览再明确发送延续旧版。TTS/STT须在手机本机分别填服务地址/模型/密钥；不借聊天Key，不使用Windows语音替代手机服务。真实语音接口/真人听感尚未验；Nixie第二服装缺对象；真机、长期后台、持续屏幕/相机/自然双工等未验/未做。详见docs/apk-reverse/{name}与旧v7/v9专题。

本ZIP含根三文档、专题、源码/构建/测试工具、合成WAV和无密钥验收摘要，不含真实Key/配置/用户数据库/私钥/原始日志。构建需现有G盘baseline四split、private签名、Android资源及patched catalog、JDK/SDK/Apktool，不随源码ZIP分发；从该G盘工作区可按构建入口复现。所有新增依赖/缓存/临时G盘，原包/桌面/历史包保留。哈希清单排除自身。
''',encoding='utf-8');mapping['README.md']=readme
    secret=read(PROJECT/'work/bridge_config.json')['llm_api_key'].encode()
    for name,path in mapping.items():assert '/private/' not in name and path.suffix not in ['.db','.p12'];assert not secret or secret not in path.read_bytes()
    hashes={name:sha(path) for name,path in mapping.items()};archive=out/support
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as zipped:
        for name,path in mapping.items():zipped.write(path,name)
        zipped.writestr('SHA256SUMS.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(archive) as zipped:
        assert zipped.testzip() is None and all(hashlib.sha256(zipped.read(name)).hexdigest()==value for name,value in hashes.items())
        assert all(zipped.read('docs/'+doc)==(PROJECT/doc).read_bytes() for doc in ['AGENTS.md','HANDOFF.md','CHANGELOG.md'])
    delivery={'date':datetime.datetime.now().isoformat(),'apk':Path(build['apk']).name,'apk_sha256':build['sha256'],'support':support,'support_sha256':sha(archive),'root_docs_match_at_packaging':True,'private_data_excluded':True,'release_updated':True,'evidence':str(qa),'own_API_fictional_memory_diary_check_passed':True,'real_tts_stt_provider_verified':False}
    (out/'delivery.json').write_text(json.dumps(delivery,ensure_ascii=False,indent=2),encoding='utf-8');(out/'SHA256SUMS.txt').write_text('\n'.join(f'{sha(path)}  {path.name}' for path in [Path(build['apk']),archive,out/'build.json',readme,out/'delivery.json'])+'\n',encoding='utf-8');print(json.dumps(delivery,ensure_ascii=False))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
