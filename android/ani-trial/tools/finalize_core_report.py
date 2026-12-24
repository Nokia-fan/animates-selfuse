from pathlib import Path
import datetime,json,shutil
R=Path(__file__).resolve().parents[1];P=R.parents[1]
b=json.loads((R/'build/latest.json').read_text(encoding='utf-8'));sha=b['sha256'];records=[]
for pattern,interrupt in [('business-blackbox-*',None),('voice-blackbox-*',True),('voice-blackbox-*',False),('role-blackbox-*',None),('background-reply-*',None),('continuous-voice-*',None),('core-provider-speech-*',None)]:
    found=[]
    for f in (R/'evidence').glob(pattern+'/results.json'):
        d=json.loads(f.read_text(encoding='utf-8'))
        if d.get('source_sha256',d.get('source_apk_sha256'))==sha and (interrupt is None or d.get('interrupt_only',False)==interrupt):found.append((f,d))
    f,d=sorted(found,key=lambda x:x[0])[-1];assert d['passed'],str(f)
    if pattern=='core-provider-speech-*':assert d['validation_removed'] and d['probe_removed']
    checks=d.get('checks',d.get('runtime',{}).get('checks',[]));assert all(c['passed'] for c in checks)
    records.append((f,d,len(checks)))
install_path=sorted((R/'evidence').glob('core-install-*/results.json'))[-1];install=json.loads(install_path.read_text(encoding='utf-8'));assert install['passed'] and install['source_sha256']==sha
now=datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
rows='\n'.join('- '+f.parent.name+'：通过 '+str(n)+' 项；'+('真实供应商固定合成句，非真人录音。' if 'provider' in f.parent.name else '固定识别回调控制器检查，非纯黑盒。' if 'continuous' in f.parent.name else '实际界面操作，使用受控HTTP固定测试数据。') for f,d,n in records)
entry=f"""## 基础业务候选 {b['version_code']} 回归完成（{now}）

当前依据 apk-reverse/MOBILE_CORE_BLACKBOX_20261116.md。按用户缩小后的范围完成文字、语音及核心异常处理验证；真人麦克风/听感、介绍视频和其他扩展能力暂缓，不能称全功能完全等价或绝对无缺陷。

产物：{Path(b['apk']).relative_to(P).as_posix()}，{b['bytes']}字节，SHA-256 {sha}。正式包仍697409/v9，未覆盖或清空用户档案；带真实凭据的验收UID及探针已卸载并核对回执。APK为独立.validation候选，源码及文档包由tools/package_candidate_support.py生成，精确位置/哈希见outputs/support-*/package.json。

本轮修复：独立ChatStore/OriginalConversation在成功归档、报错、取消、截断保存/续写时保留下一条草稿；有效新请求停止旧语音；识别结果与已有草稿合并并要求确认，空识别不清空。备份before-blackbox-draft-20261116、before-pending-draft-20261116、before-send-interrupt-20261116、before-transcript-draft-20261116。修改仅work/android_original_ui/src、engine/src，protected源码未改。

{rows}

语音最终记录含对voice-blackbox-20261116-222533三轮已通过项目的明确引用及文件哈希，223451定点补测权限拒绝；原失败未重写。第二次系统授权弹窗使用permission_deny_and_dont_ask_again_button，修正脚本标识后实际拒绝/无请求/聊天可用通过。原core-blackbox-suite-20261116-221821在该脚本断言停止的结果保留，后续按独立记录汇总，不冒称该次串行运行全部通过。

三轮文字覆盖69项/30请求；语音三轮包含实际AudioTrack、离开停止、失败/截断不误播、关闭自动朗读、TTS 500仍保留文字、麦克风拒绝后可打字。横屏原头像条通过真实滑动触达八角色，每个有新的JNI载入回调；切换时旧回复不串角色，返回恢复草稿。后台回复通知点击返回已验。连续模式与真实语音分别记录，不把固定回调当麦克风验收。

真实语音首次core-provider-speech-20261116-224214的取消合并断言失败，前9项真实合成/播放/识别通过；缺少分项观察，原因未确定。补诊断后224653完整复验通过，随后追加连续三次真实取消检查（详见最新记录）。保留首次失败，不把后续通过冒称已修复其根因。

已知限制：模拟器曾出现启动超时，最新安装{install['install_seconds']}秒/冷启{install['launch_seconds']}秒通过，不能据此称慢启动根因修复；旧失败均保留。原mr.x实际是ReconnectClicked，历史反射停止检查不是原UI停止按钮验收。原头像条是自定义水平拖动，首次脚本漏滑动的失败不属于资源不可达。正式发布、真人录音与听感、长时间真机后台及扩展功能不在本轮通过声明内。

入口：tools/run_core_blackbox_suite.py；后台verify_background_reply.py；固定连续回调verify_continuous_voice.py --installed；真实服务verify_current_provider_speech.py（结束必清理QA UID）。构建tools/build_offline_probe.py --native，工具链/缓存/临时目录均G盘。新测试只用固定.validation，真实服务密钥只从本机私有文件导入Keystore，不进交付。

"""
for name in ['HANDOFF.md','CHANGELOG.md','apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md','work/android_original_ui/CONTINUE_20261116.md']:
    p=P/name;s=p.read_text(encoding='utf-8');i=s.find('\n')+1 if s.startswith('# ') else 0;p.write_text(s[:i]+'\n'+entry+s[i:],encoding='utf-8')
p=P/'apk-reverse/MOBILE_CORE_BLACKBOX_20261116.md';s=p.read_text(encoding='utf-8');i=s.find('\n')+1;p.write_text(s[:i]+'\n'+entry+s[i:],encoding='utf-8')
for folder in ['work/android_mod/docs','work/mod_workspace/docs']:
    d=P/folder
    for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:shutil.copy2(P/name,d/name)
    for name in ['MOBILE_CORE_BLACKBOX_20261116.md','MOBILE_ORIGINAL_UI_RESTORE_20261116.md']:
        shutil.copy2(P/'apk-reverse'/name,d/name)
        if (d/'apk-reverse'/name).exists():shutil.copy2(P/'apk-reverse'/name,d/'apk-reverse'/name)
print(json.dumps({'documents_synchronized':True,'version':b['version_code'],'records':len(records)}))
