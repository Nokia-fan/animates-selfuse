# 手机版改造工具清单与当前可用性

> 2026-11-15 资源更新：当前697403/v3已补齐原Android目录对应的九个包，八角色离线两轮切换及Ani新进程冷启通过，正式更新保留配置/历史。详见[角色资源与验收](MOBILE_CHARACTER_RESOURCES_20261115.md)。下文仅两角色/另六缺资源描述保留为旧版时点；语音等缺口不因此消失。

后续[MOBILE_ACCEPTANCE_20261115](MOBILE_ACCEPTANCE_20261115.md)已使用完整JDK21、平台36和BuildTools36.1实际构建/签名v2并安装验收。新CLI管理器首次引导仍未完成，直接编译/打包链已通过；工具环境继续全G盘。

日期：2026-11-15（Asia/Ulaanbaatar）。按实际文件、版本命令、原包安装与启动结果核对；工具存在不等于功能已通过。运行结论见[雷电与原包实测](LDPLAYER14_RUNTIME_VALIDATION_20261115.md)，产品范围继续以[手机版规格](MOBILE_SELF_USE_SPEC_20261114.md)为准。

实施更新：[Android自用第一阶段](ANDROID_SELF_USE_PHASE1_20261115.md)。用户接受SDK许可后，Luna补齐完整JDK、API36、命令行23及BuildTools36.1，均在G盘；已有实际Java/DEX/APK构建、签名安装及自有API收发，不再是缺编译环境的状态。

## 首阶段需要什么

沿用原Android宿主、Unity/IL2CPP及语音动画JNI，在work/android_mod新增可维护的自有API模块；已补完整JDK/平台，用javac+D8+Apktool实际构建。Gradle/AGP当前不需要，采用相应工程时再锁版本；不把全部jadx文件当成能直接构建的原工程。

| 工具 | 作用 | 本轮实际状态 |
|---|---|---|
| 雷电14 + ADB | 安装、日志、截图、前后台和基础功能检查 | 已安装14.0.36.0、Android14/API34；原四split安装/启动通过，角色/语音受许可与登录阻塞 |
| JADX | 追原Java调用、DTO、JNI与设置入口 | 1.5.3版本命令通过；恢复源码仍含混淆/失败方法 |
| smali / baksmali | 精确修改/重组DEX | 2.5.2版本命令通过，依赖在toolchain/maven；旧原DEX往返证据仍保留 |
| Apktool | 解码/构建资源、Manifest和smali工作副本 | 旧损坏JAR保留；独立3.0.3解码base/density、合并资源和构建新APK实际通过；包装脚本参数转发修正并备份 |
| AAPT2 / D8 | 资源处理、Java字节码转DEX | BuildTools35用于首个包；新增36.1.0的AAPT2 2.20-14042983/D8 9.0.3-dev可运行，D8对实际新类转换通过 |
| apksigner / zipalign | 自用版本签名、对齐和检查 | 已签新release APK；35与36.1工具实际验签及16K/4字节对齐通过 |
| 完整JDK（javac） | 编译新增API/设置模块 | Temurin21.0.13+9已装work/android_toolchain/jdk，官方SHA256一致，新增Java实际编译通过 |
| Android SDK平台、命令行管理工具 | 提供android.jar与匹配SDK组件 | API36 r02/android.jar、cmdline-tools23.0、BuildTools36.1.0已装sdk，ZIP官方SHA1一致；CLI管理器首次引导未完成，见后文 |
| Gradle / AGP或明确的编译脚本 | 管理新增模块构建与依赖 | 当前未有可用Gradle项目/Wrapper。可用javac+D8构建小模块；采用Gradle时再锁定JDK/Gradle/AGP兼容版本 |

`apk-reverse/toolchain/android-15`实际是 **Build Tools35.0.0**，不是带android.jar的平台SDK；不能因为目录名而误判已有完整Android编译环境。旧20/20资产门控不覆盖全部工具可执行性，本轮实际发现损坏JAR即为例证。

Android官方支持独立[命令行工具](https://developer.android.com/tools)和[命令行构建](https://developer.android.com/build/building-cmdline)，无需把安装Android Studio作为前置条件；JDK/Gradle/AGP按[官方兼容说明](https://developer.android.com/build/jdks)匹配。

## 遇到对应问题再加

| 工具/设备 | 何时使用 |
|---|---|
| [Ghidra](https://github.com/NationalSecurityAgency/ghidra) | 深入ARM64的libil2cpp/libAnimationCPP调用、模型载入或原生推理缺口；当前未把它设为首阶段必需 |
| [Frida](https://frida.re/docs/android/) | 需要运行时跟踪Java/JNI时再配置；雷电x86_64+Houdini与真实ARM64环境须分别验证架构/版本，不能假定原生跟踪完全等价 |
| NDK/CMake | 需要编写自己的C/C++或JNI组件时再补；沿用原JNI入口不等于必须重编全部原生库 |
| Cpp2IL/ISIL、UnityPy | 项目已有原生/资源分析产物；继续核角色资源和动画契约，本轮未重跑全部分析；完整Unity编辑器工程不作为首阶段条件 |
| 安卓真机 | 最终核真人麦克风/回声、相机、屏幕授权、锁屏/省电和后台通知；模拟器适合先做基础业务链 |
| Google Play服务 | 本次原包基线确实缺失并触发许可错误；不是自有API版必须采用的会话/账户后端，不为此自动登录或创建Google账户 |

不需要先购买商业IDA。实际角色资源、语音/视觉API与本地存储方案是后续功能适配项，不能由安装工具替代；沿用本项目本机API配置，不索要聊天明文密钥。

## 已补可用Apktool，保留旧损坏文件

旧文件`apk-reverse/toolchain/apktool.jar`为1,866,756字节，ZIP结构无效，Java报Invalid or corrupt jarfile。原文件未覆盖，SHA-256为`99ff6d387a6587d92e2cd56f0bba3846caaefd159806517dfe5f8af7004d0880`。

Luna从[官方v3.0.3发布页](https://github.com/iBotPeaches/Apktool/releases/tag/v3.0.3)取得15,478,013字节JAR；SHA-256 `dbf930b076c6b9be08d57c449cacefc3bdd6b71ebd59b3066fc0e1f5b14f9423`，ZIP CRC及Java21下--version通过。可用版本位于：

`G:\animates\work\android_toolchain\apktool\apktool_3.0.3.jar`

下载元数据保存在work/download_cache/apktool/metadata.json。历史脚本若仍引用旧损坏JAR，不自动算已修复；新增工作流程用上述版本化路径或下方包装脚本。本轮未修改历史重建脚本或原APK。

## G盘路径约定与入口

用户再次明确：工具、SDK、依赖、下载/构建缓存和临时文件放G盘，不占C盘下载空间。已创建项目级环境入口：

```powershell
. 'G:\animates\work\android_toolchain\Use-AndroidToolchain.ps1'
& 'G:\animates\work\android_toolchain\apktool.ps1' --version
```

| 内容 | 路径 |
|---|---|
| 雷电/虚拟机 | G:\LDPlayer14 / vms |
| 新工具/JDK预留位置 | G:\animates\work\android_toolchain / jdk |
| SDK/Android用户目录 | android_toolchain/sdk、android_user |
| Gradle用户缓存 | android_toolchain/gradle_user |
| 下载与pip缓存 | work/download_cache/android_toolchain |
| TEMP/TMP/Java临时目录 | work/download_tmp/android_toolchain |
| Apktool framework缓存 | android_toolchain/apktool/framework |

环境脚本仅设置当前任务进程，不改机器/用户级环境；实际JDK/SDK路径与工具加入本进程PATH。Gradle目录仍是预留，无Gradle下载。Apktool包装脚本提供G盘临时/framework目录并恢复环境，实际decode/build已通过。下载元数据为work/download_cache/android_toolchain/metadata.json；当前工具配置为work/android_toolchain/toolchain.json，新增真实SDK36检查在work/android_mod/evidence/toolchain-20261115-112616，不改旧运行归档JSON。

命令行23.0的sdkmanager.bat已改为启动新[Android CLI](https://developer.android.com/tools/agents/android-cli)，官方文档确认新CLI和禁用指标选项。实际sdkmanager --version触发首次引导，等待下载未结束；本轮中止了本次启动器，约22MB部分文件只在G盘android_user/bin/android-cli.part。source.properties确认23.0，但最终输出unknown不能当运行版本通过。未执行android init、安装技能、登录Google或安装Studio/NDK/Gradle；新CLI管理功能仍未验收，直接编译/打包不依赖该引导。后续如使用新CLI，应显式--no-metrics并继续保持ANDROID_USER_HOME与临时目录G盘。

证据：`work/android-runtime-20261115/toolchain_readiness.json`、`g_drive_environment.json`；可复用工具路径配置为`work/android_toolchain/toolchain.json`。后续新增模块继续使用独立Android工程/工作副本，下载及解压均走上述G盘目录，不清理其他项目缓存。
