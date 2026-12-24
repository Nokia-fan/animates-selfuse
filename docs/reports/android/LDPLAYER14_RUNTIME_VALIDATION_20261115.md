# 雷电14安装与原APK启动实测

后续自用实施见[Android第一阶段](ANDROID_SELF_USE_PHASE1_20261115.md)：新包与原包并存，Yuki/Nixie及自有API文字链已实测；本文件继续作为未修改原包的许可/登录阻塞基线，不覆盖新包结果。

日期：2026-11-15（Asia/Ulaanbaatar）。本报告是当前运行依据，替代安装过程中的“未安装/下载中”状态。过程记录保留在[安装续查](LDPLAYER14_INSTALL_20261115.md)；改造工具清单见[MOBILE_TOOLCHAIN_READINESS_20261115.md](MOBILE_TOOLCHAIN_READINESS_20261115.md)。

## 当前结果

雷电14 **14.0.36.0** 已安装到用户指定的 `G:\LDPlayer14`，Android14完成首次启动，ADB连接成功。原Animates1.7.2四个split安装成功，应用能启动并显示登录页。当前受Google Play许可服务缺失和厂商Google/Apple登录流程阻塞，**实时角色、完整语音对话尚未验收**。

| 项目 | 实际结果 | 能证明的范围 |
|---|---|---|
| 雷电程序 | dnplayer.exe版本14.0.36.0、Authenticode Valid；注册项“雷电模拟器14”同版本 | 主程序已安装，非只有下载器 |
| 安卓启动 | release14、API34、sys.boot_completed=1 | 系统完成启动，满足原包最低API30 |
| ARM64 | 系统ABI列表含arm64-v8a，桥接libhoudini.so；原应用primaryCpuAbi=arm64-v8a，实际出现IL2CPP JNI_OnLoad/Unity初始化 | ARM64应用可进入原运行时；不证明全部推理/动画原生库行为正确 |
| 原包安装 | 四split install-multiple返回Success，39.189秒 | 安装通过；未重签/修改APK |
| 来源保真 | 本轮四APK SHA-256与11-14原XAPK成员基线逐一一致 | 实测输入为原包，不是旧改造/重签版本 |
| 冷启动 | MainActivity启动Status:ok，TotalTime11323ms | 一次冷启动记录，不是稳定延迟基准 |
| 界面 | 已捕获登录页与背景画面 | 不当作实时角色场景/角色切换通过 |
| Unity | 6000.3.18f1、IL2CPP、arm64-v8a初始化日志 | 原运行时有实际执行；另见Lock FPS Toggle脚本引用缺失警告，影响未核全 |
| 许可 | PairIP无法绑定com.android.vending.licensing.ILicensingService，出现Google Play提示 | 原包分发许可链尚未满足 |
| 登录 | 页面提供“使用Google继续”“使用Apple继续” | 本轮未登录/创建账户，未进入会话 |
| 语音 | 有AudioTrack帧交付/停止日志 | 不能归属为角色TTS或证明实际扬声器听感；麦克风、模型会话、口型/动作链未验 |
| 相机/屏幕/PiP/通知 | 系统声明相关能力，未操作原应用功能 | 不标为功能通过；相机/麦克风/通知运行许可实查未授予 |

## 两个实际阻塞

1. 雷电该实例未安装 `com.android.vending`、`com.google.android.gms`、`com.google.android.gsf`。原包LicenseClient多次绑定许可服务失败，并展示“Check that Google Play is enabled…”提示。本轮没有伪造许可、修改厂商账户/订阅或安装其他账户服务。
2. 原会话入口仍要求Google/Apple登录。后续自用版应使用本地设置/角色入口和自有API实现，不把登录页背景或音频输出当作角色对话已通过。原应用提示词、角色模型/资源及语音动画契约仍需保留和逐项验证。

当前只确认上述具体阻塞，不将所有未验证能力归因于模拟器，也不宣称去掉一个按钮即可全部可用。本轮没有改产品APK或执行真实模型请求/付费操作。

## 安装包与目录

- 安装目录与虚拟机：`G:\LDPlayer14`、`G:\LDPlayer14\vms`。ADB：`G:\LDPlayer14\adb.exe`（34.0.4-10411341）。
- 官方中文版下载器完成完整包下载后自动启动解包/安装，未再重复下载国际版。完整包745,648,616字节，Authenticode Valid，JUST OKAY LIMITED。
- 完整安装器已保留在 `G:\animates\work\download_cache\ldplayer14\ldinst_14.0.36_full_20261115.exe`；源文件与缓存副本SHA-256一致：`0e6f986a01d85b934675da80b82e84c80419ff8c614173d4ef6998c4c6731f93`。
- 新工具、下载、构建缓存和临时文件使用G盘项目目录；本轮未修改Hyper-V或Windows安全设置。用户指定的G盘根目录安装位置优先于早期项目内计划。
- 不把目录枚举长度滞后当成下载停止：此前0字节目录项经共享只读句柄已确认持续增长，最终完整文件验签/哈希通过。

## 可复查入口

```powershell
& 'G:\LDPlayer14\ldconsole.exe' launch --index 0
& 'G:\LDPlayer14\adb.exe' devices -l
& 'G:\LDPlayer14\adb.exe' -s emulator-5554 shell am start -W -n inc.animation.animate/inc.animation.animate.MainActivity
```

本次实例索引0、ADB标识emulator-5554；后续先查实际设备列表，不照抄其他实例索引。Windows窗口捕获曾受最小化/完整性级别影响而显示其他窗口，本轮安卓画面改用ADB直接截图，并据此核查界面。UIAutomator文字有替换字符，文本导出不作可靠中文依据；标签以截图观察为准。

## 证据与下一步

证据根目录：`G:\animates\work\android-runtime-20261115`。

- `full_installer_verified.json`、`ldplayer_installation.json`：完整包与主程序/控制台/ADB版本、签名及SHA-256。
- `android_environment.json`：Android版本、ABI、启动完成和系统能力。
- `current_split_hashes.json`、`apk_install_result.json`：本轮原包保真与安装回执；原基线在11-14目录original_split_fidelity.json。
- `apk_launch_result.json`、`animates-startup-filtered.log`、`apk_gate_observation.json`、`runtime_summary.json`：启动、已筛除凭据字段的日志、许可/登录及未验证项目。
- [登录页截图](G:/animates/work/android-runtime-20261115/animates-current-state.png)、[Google Play提示](G:/animates/work/android-runtime-20261115/animates-first-launch.png)。截图为未登录的测试实例，无用户账户或日记资料。

下一步在独立Android工作副本中实现本地启动与自有API适配，核全厂商启动依赖；先验一个随包角色的加载、原生推理、TTS音频和取消，再扩展其他角色/手机语音/屏幕/通知。完整JDK与SDK平台编译包尚需补齐，见工具清单。雷电与原应用保持可供后续检查的现场状态；本轮没有新的Animates发布包。
