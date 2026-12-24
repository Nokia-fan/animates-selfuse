# 雷电14 G盘安装续查

日期：2026-11-15（Asia/Ulaanbaatar）。承接[11-14安装记录](LDPLAYER14_RUNTIME_20261114.md)。用户再次明确安装到G盘根目录的`G:\LDPlayer14`，此前安装授权继续有效。

## 当前结果：已完成安装与原包启动

最终依据见[雷电与原APK实测](LDPLAYER14_RUNTIME_VALIDATION_20261115.md)：雷电14.0.36.0已在G盘安装，Android14和ADB启动通过；原四split安装、MainActivity及Unity/IL2CPP初始化通过。当前受Google Play许可服务缺失和厂商登录阻塞，实时角色/语音仍未验收。改造工具清单及G盘环境入口见[MOBILE_TOOLCHAIN_READINESS_20261115.md](MOBILE_TOOLCHAIN_READINESS_20261115.md)。以下是安装过程历史，不再代表当前未安装/下载中。

## 实际状态

后续进展：用户确认许可已通过、安装界面正在下载，随后报告约一半。当前运行进程实查仍为中文版`ldplayerinst14.exe`（PID2580）；目标目录已出现`ldinst_1400003600.exe.part0`，不再为空，继续保留该下载而不重启或并行重新下载。国际版此前启动取消仅作为历史结果。

09:44共享只读文件句柄读取到364,871,680字节，同次目录项仅315,949,056字节；09:45:50句柄读到486,735,872字节（约464.2MiB），确认持续增长。目录长度存在更新滞后，不能凭之前0字节快照断言下载停滞。约一半是用户界面报告，不作为已安装证明。新增只读`work/android-runtime-20261115/watch_install.ps1`按30秒间隔记录文件/进程/运行文件状态，`download_active.json`保留句柄读取证据；只读取大小，不读取下载内容或打断写入。

当前尚未发现模拟器主程序/ADB，角色和语音尚未测试。以下“为空/准备页/国际版取消”段落保留为本轮早期阶段，当前下载进度以上述补充为准。

`G:\LDPlayer14`存在，检查时为空；没有发现雷电模拟器运行进程。当前尚未完成安装，没有ADB、Android启动、APK安装或角色/语音结果。

中文版官方在线安装器本次以Normal窗口方式启动（PID2580），已实际看到“正在准备安装环境…”；多次观察仍未出现目录选择页，目标目录未生成程序。进程仍响应，不能直接断言崩溃；未证明卡住的具体网络或服务端原因。

官方国际版LDPlayer14 Beta在线启动器已由Luna下载并通过主代理再次验签；尝试启动后停在Windows管理员许可，随后Start-Process返回“操作已被用户取消”，没有启动国际版程序。该结果不等于用户撤销全部安装任务；本轮不在未获实际许可通过的情况下重复触发该弹窗。

## 可核验文件

| 文件 | 来源/检查 |
|---|---|
| `work/download_cache/ldplayer14/ldplayerinst14.exe` | 中文官网在线安装器，1,594,848字节，14.0.30.0，Authenticode Valid；SHA-256沿用11-14实测，本轮再次验签 |
| `work/download_cache/ldplayer14/LDPlayer14_ens_1397_ld.exe` | [国际官网](https://www.ldplayer.net/)的LDPlayer14 Beta下载按钮指向`https://setup.ldrescdn.com/download/LDPlayer14.exe?n=LDPlayer14_ens_1397_ld.exe`；3,410,920字节，Authenticode Valid，JUST OKAY LIMITED |
| 国际版SHA-256 | `c4a25aed615d2e5d00b0cf7f4a8610be6c996531aea0b1e41066881c757ce7ab` |
| 国际版文件版本 | 1.0.0.6，是启动器版本，不能当成Android或最终模拟器版本；不是已证实离线完整包 |
| `work/download_cache/ldplayer14/start-international-installer-on-g.cmd` | 新增手动启动入口，仅设置子进程TEMP/TMP为项目G盘临时目录、确保目标目录存在并可见启动国际版；不自动填写安装路径或修改全局设置 |
| `work/android-runtime-20261115/bootstrap_state.json` | 本轮目标、两个安装器大小/哈希/签名及阶段记录；原APK四split保真证据仍在11-14目录 |

下载与临时文件继续使用`G:\animates\work\download_cache\ldplayer14`、`G:\animates\work\download_tmp\ldplayer14`；安装位置由用户明确指定为`G:\LDPlayer14`。

## 界面控制边界

本次能捕获到中文版准备页，但后续绑定雷电窗口时，两种官方Windows控制入口都曾返回其他应用的画面，AX只列安装器根pane，无法可靠确认输入位置。未在这些不匹配画面上点击或输入安装路径。此前11-14隐藏单实例/管理员进程问题保留为历史，不能将本次新实例停在准备页完全归因于旧Hidden参数。

没有点击Windows身份验证弹窗、关闭Hyper-V、修改安全设置、安装额外软件或修改原APK/桌面产品。用户如在本机完成目录选择/许可，后续以实际文件和模拟器启动结果核验，不把口头“已安装”代替可执行文件/进程/ADB证据。

## 下一步

Luna本轮最终核查：国际版启动器可见的静态公开URL只指向旧3/9安装包及安装完成链接配置；[官方历史版本页](https://www.ldplayer.net/versions)未提供14完整包。本轮没有取得可用14离线包，不能把旧版本当14安装。下载结论已追加到`download_metadata.json`。

当前先让已在`G:\LDPlayer14`进行的下载完成，不再另启国际版或重复要求安装许可。下载结束后核验实际安装文件、版本与签名，再由主代理继续确认ABI、安装原四split、启动原MainActivity，分别验角色渲染、本地引导音频、语音播放/推理、麦克风和会话链。厂商登录或服务依赖若阻塞，单独记录，不擅自登录或付费。

本轮无新的Animates发布包。根HANDOFF、CHANGELOG及手机版规格/STATUS同步当前依据，工作副本docs携带本报告。
