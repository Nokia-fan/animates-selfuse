# 阿妮体验版 697470 内置 API

构建日期为 2026-11-28。基线为已签名的 697468。应用户要求，从项目本机私有配置读取 DeepSeek 聊天（`deepseek-v4.1-flash`）和百炼阿妮语音合成、实时语音识别所需字段，作为自用版 APK 的默认配置。安装包里的默认密钥可以提取，使用者的请求会计入这些密钥对应的账户。交付留在项目本机。

全新安装后，应用首次启动自动把三项默认值加密写入本机应用配置，用户可以在设置中更改聊天模型和语音 API。已有配置的 697468 覆盖升级时沿用相同包名、签名和应用数据。启动组件只初始化从未保存的配置区，用户主动关闭朗读、清空密钥或更换模型的选择会保留。

## 构建与安装

入口为 `work/android_ani_trial/friends/build_friend.py --personal`，从项目根目录用 `work/bridge_env/Scripts/python.exe` 运行。额外加 `--validation` 会生成独立的 `inc.animation.animate.selfuse.anitrial.embedded.validation` 验收包。两种入口均沿用已验证的 `FriendDefaults` 启动组件与签名工具。改动前的构建脚本与验收源文件备份于 `work/android_ani_trial/backups/before-embedded-api-697470`。普通体验包及朋友包的历史交付仍可查阅。

发行包位于 `outputs/Ani-Android-Trial-Embedded-697470/Ani-Android-Trial-Embedded.apk`，支持 Android 11 起的 arm64-v8a 设备。包名为 `inc.animation.animate.selfuse.anitrial`，版本名为 `1.7.2-ani-trial.10`。OPPO 覆盖安装使用 `adb -s <序列号> install -r --no-streaming <APK 路径>`。

## 发行验证

- 核对发行 APK 中三项默认配置与本机配置一致，检查启动 Provider、应用包名、版本、非调试属性、签名证书与 ZIP 对齐。原四个产品 DEX 和同包名资源表与 697468 一致。发行包不含验收 Instrumentation。
- OPPO Reno8 5G（Android 14）从 697468 覆盖安装成功。确认应用 UID、首次安装时间、桌面入口和安装后 APK 的 SHA-256。回执位于 `work/android_ani_trial/evidence/embedded-697470/oppo-upgrade.json`。
- 用户指定的 General UDisk（L:）上已保存 `阿妮体验版-内置API-697470.apk`。从盘上直接计算的 SHA-256 与 OPPO 上成功安装的 APK 一致。U 盘文件通过 Android 11 起的 APK 签名校验，证书 SHA-256 与旧体验版一致。
- 本轮隔离包先与发行包核对了默认配置和原四个 DEX。模拟器未连通 ADB，OPPO 上的隔离包安装超时，未登记安装，已清理临时 APK。全新安装后的自动配置未在本轮真机实测，实际联网聊天、朗读和真人麦克风由用户体验。隔离检查记录见同目录 `first-launch.json`。
- 发行 APK SHA-256 为 `d8ac73d3290064ecf2e350e089e08664a97dd30b307b65fb1615ed78430fbc1e`。
