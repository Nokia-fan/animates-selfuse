# 雷电14安装与 Animates 安卓运行核查

后续当前状态见[2026-11-15安装续查](LDPLAYER14_INSTALL_20261115.md)。本报告保留11-14准备、授权和目录变更历史；不能把旧Hidden问题作为11-15新实例准备阶段停滞的已证实原因。

日期：2026-11-14（Asia/Ulaanbaatar）。本轮用户授权：将雷电14安装到G盘，运行现有APK，检查角色和语音；下载由Luna协助。本文记录实际进度，未通过的步骤不标为完成。

## 当前进度

用户已确认能看到安装界面，随后要求在G盘根目录新建文件夹。已创建`G:\LDPlayer14`，作为新的安装目标，取代此前项目内的计划目录。用户回复过“已安装到指定G盘目录”，但本轮检查未发现原目标、雷电卸载注册项或模拟器进程；新根目录目前为空，因此实际安装完成仍待核实，不据此标为完成。管理员安装界面由用户操作，后续APK测试仍由主代理执行。

Luna已下载并核验官方在线安装器签名有效。此前首次Hidden启动与窗口恢复/管理员权限问题保留在下方，用户已通过两次管理员许可，不再次索要安装授权。完整包候选尚未取得可用文件，本轮不运行不完整文件。

## 路径与基线

- 当前安装目标：`G:\LDPlayer14`（按用户最新要求已在G盘根目录创建）；此前`G:\animates\work\tools\LDPlayer14`为历史计划，未检测到实际安装。
- 下载目录：`G:\animates\work\download_cache\ldplayer14`；安装器进程TEMP/TMP设为`G:\animates\work\download_tmp\ldplayer14`。
- 手动安装入口：`work/download_cache/ldplayer14/start-installer-on-g.cmd`，仅设置本进程TEMP/TMP到G盘并可见启动已验签安装器，不更改全局环境。安装界面仍须选上述G盘目标目录；不能自动结束旧管理员进程。
- 本轮证据目录：`G:\animates\work\android-runtime-20261114-203102`。
- 使用原始`Animates_1.7.2_APKPure.xapk`中的4个split；已逐一核验`apk-reverse/00-extract`中的APK与原ZIP成员SHA-256一致。本轮不以重签包替代原版运行基线。
- 原APK与历史重建产物保留，不改桌面桥接或配置。

## 已实际检查

主机Windows11、约16GB物理内存，G盘NTFS健康且初始可用约144GiB。显卡为GTX950 2GB；HypervisorPresent=true。已有Hypervisor下的CPU虚拟化字段不能单独解释为BIOS未开启VT，本轮不根据该字段修改系统设置。

官方在线安装器`ldplayerinst14.exe`为1,594,848字节，文件版本14.0.30.0，SHA-256：`b7594c875df33c85cc6ac79e20a2a818fcbe4db1241d2e062b0604edbc9dc81a`；Authenticode为Valid，签名主体JUST OKAY LIMITED。来源是[官网](https://www.ldmnq.com/)下载按钮指向的`https://lddl01.ldmnq.com/downloader/ldplayerinst14.exe?n=ldplayer14_ld_407592_ld.exe`。官网列出的当前版本V14.0.36与该下载器文件版本不同，最终安装版本仍需另验。下载详情在`work/download_cache/ldplayer14/download_metadata.json`。

版本化完整包候选HEAD为200、宣告745,648,616字节，但实际GET触发低速保护；另一个通用候选GET为403。此前通用下载留下8,272,950字节不完整文件，已加`.incomplete`后缀隔离，不作为安装器使用。没有下载器签名/哈希能证明该不完整文件可用。

用户通过首次许可后，安装器PID2080的窗口无法被激活；刷新窗口绑定重试仍报`failed to activate captured window`。尝试结束本轮尚未安装的隐藏进程报Access denied。随后以Normal启动的新实例PID31336退出/复用旧实例，未恢复可操作窗口。Task Manager状态读取也明确提示目标完整性级别高于Computer Use helper，无法用本工具可靠操作管理员界面；未继续盲点。

本轮启动参数失误已告知用户。已请求用户在任务管理器结束`ldplayerinst14.exe`（PID2080），再使用G盘启动器完成自定义安装；不会将其等同于再次索要安装授权。没有操作Windows身份验证弹窗。具体错误元数据为证据目录`installer_window_blocker.json`。安装、首次安卓启动、ARM64兼容性、APK安装、角色渲染和语音均未验收。

## 后续验证顺序

1. 确认安装位置、镜像/主要数据及本轮临时文件落在G盘，记录实际安装版本与启动入口。
2. 启动单个Android14实例，确认ADB、系统版本和实际ABI支持；保留现有Hyper-V/安全设置，遇阻先记录。
3. 安装原始四split，启动原MainActivity，观察登录前可到达的页面、角色和引导音频；不擅自登录或付费。
4. 对角色场景、语音播放、麦克风和模型会话分项记录。若登录、网络、资源、原生库或系统授权阻断，定位具体环节，不将启动页面当作角色/语音通过。
5. 同步根交接、更新记录、手机版规格及副本文档；真实手机音频、后台、省电、相机等仍单列。

官方参考：[雷电14 FAQ](https://help.ldmnq.com/docs/FAQ-lei-dian-14-yun-xing-chang-jian-wen-ti)、[开发者命令行与ADB说明](https://help.ldmnq.com/docs/LDPlayer-ming-ling-hang-kai-fa-zhe-shi-yong-shuo-ming/800187326)。官方功能说明不等于本应用运行验收。
