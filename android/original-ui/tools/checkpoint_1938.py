from pathlib import Path
import shutil
P=Path(__file__).resolve().parents[3]
entry='''## 原UI屏幕与通知实际回归，后续补充进行中（2026-11-16 19:38）

697437完整原生候选已构建安装：work/android_original_ui/outputs/20261116-191150/Animates-original-ui-native-probe.apk，622379520字节，SHA-256 1e3b2424e1c8f040d68fe6b754b3d3c5f38bdd85ae5becf6522a4d869c16589e。原屏幕授权→新帧本机预览→明确发送前零请求→一次loopback图片请求→停止服务/无后续上传共8项通过，evidence/original-screen-20261116-191451；local-preview.png已看，真实角色及本机预览可见。最终force-stop超时使原results.json保持passed:false；独立storage-followup.json通过两份一致DB/WAL快照、integrity_check和回复存档无图片字节检查。不能将这次报告整体改成通过，也未验停止后点击仍打开旧预览的拒绝分支。

通知evidence/original-notifications-20261116-193443实际7项通过：应用实现投递无聊天正文的私密通知、系统通知栏可见、真实点击PendingIntent切到Ani并回原Compose输入、本机UI关闭通知且持久化。无真实供应商请求。这是通知实现/路由验收，不等于真实模型后台回复已完整组合验收。

模拟器两次native流程后am force-stop/pidof/ActivityManager查询超时；echo/getprop/run-as/logcat仍可用，重启ADB和升级ADB均未解决，退出重启雷电可恢复。原因未定，不能简单归因ADB版本或声称稳定性解决。诊断保存于191451证据目录。仅重启instance0，不动宿主虚拟化。官方platform-tools 37.0.1-15733141已放G盘SDK/platform-tools，下载归档SHA 45f4d63113e895ebde0c90f194099a4676b6ac653bd28d54314a9e022bbc1a99（8044989字节），安装记录work/android_toolchain/platform-tools-install-20261116.json。环境脚本、toolchain.json、新工程verify工具改用SDK ADB；旧雷电ADB保留。sdkmanager引导下载停滞已终止该次进程，未动C盘缓存。

后续未验源码：OriginalLocalData补按角色自定义提示词和本机聊天分页入口；提示词注明自用模板而非原厂隐藏人设，16KB UTF-8限制，聊天记录按角色/20条分页。OriginalConversation只读取上下文所需条数。OriginalUiActivity按原MainActivity的allow_landscape资源恢复sw600dp系统方向/手机竖屏。备份after-native437-20261116；697438小包构建中，首次javac发现name声明异常未捕获已修，尚未运行验收。配套打包脚本package_candidate_support.py已新增但未执行，不宣称新ZIP完成。

正式main仍v9；新原UI候选未正式发布。待完成本机资料UI、APP_START当前角色选择、横屏、后台真实会话/语音与停止等组合，退出卡顿仍未解决。介绍视频按用户要求暂缓；真人麦克风/听感和完整连续语音仍未验。凭据未写源码/包/文档，本轮全为虚构QA数据。此段同步HANDOFF/CHANGELOG/专题/CONTINUE及文档副本。

'''
for rel in ['HANDOFF.md','CHANGELOG.md','apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md','work/android_original_ui/CONTINUE_20261116.md']:
    p=P/rel;s=p.read_text(encoding='utf-8');first,sep,rest=s.partition('\n');p.write_text(first+'\n\n'+entry+rest.lstrip('\n') if first.startswith('# ') else entry+s,encoding='utf-8')
for folder in ['work/android_mod/docs','work/mod_workspace/docs']:
    for name in ['HANDOFF.md','CHANGELOG.md']:shutil.copy2(P/name,P/folder/name)
    for rel in ['MOBILE_ORIGINAL_UI_RESTORE_20261116.md','apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md']:
        target=P/folder/rel
        if target.parent.exists():shutil.copy2(P/'apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md',target)
