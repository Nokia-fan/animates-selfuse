# 阿妮 Android 697464 · 日记立绘与应用内设置

## 日记左上角的素材来源

Windows 安装内容的 `WebUI/assets/App-B5hyx1nw.js.map` 保留了日记 `CharacterPanel.tsx`。该组件根据当前角色调用 `characterArtSrc`。阿妮对应 `WebUI/assets/characters/char-ani.webp`，960 × 960，透明背景，金色双马尾、回头看向镜头的肩部插画。Windows 给整幅图旋转 20°。安卓安装内容在 `cp/n` 和 `b2/d` 读取角色媒体的 portrait，对阿妮使用 0° 并关闭入场动画。单篇日记插图来自另一个字段。

697463 使用选人页的 `previews/char-ani.png` 和 −6.7°。697464 从 `character-catalog.json` 的独立 `diary_portrait` 读取 Windows 原图，按安卓参数交给原版日记页。原始 WebP 的 SHA-256 为 `f9f569993b70d175d18e3a5fa6d3667a7d42effceb1d790718aeb5ce0fc92090`。星星沿用包内 WOW 贴纸。当前未取得安卓原厂服务对该账号下发的远端文件。可追溯的本机源码位于 `reverse/03-webui-source/src/renderer/diary/CharacterPanel.tsx` 与 `reverse/03-webui-source/src/renderer/shared/lib/character-store.ts`。也检索了[官方网站](https://animates.ai/)与[开发者商店页面](https://apps.apple.com/us/app/animates-life-companions/id6758621319)。

## 设置页实现

改动入口在 `work/android_ani_trial/src/local/animates/originalui` 的 SettingsPage、OriginalSettingFields、OriginalRenderer 和 OriginalUiActivity。聊天 API、语音、角色提示词、日记和记忆等自用功能沿用自己的存储与校验回调。界面从应用原有 Compose 树读取主题与组件。密钥编辑器嵌入原 Compose 宿主，沿用系统密码遮罩、密码键盘及原输入框配色。系统麦克风和屏幕捕获授权仍由 Android 绘制。

构建命令为 `work/bridge_env/Scripts/python.exe work/android_ani_trial/tools/build_offline_probe.py --native`；加入 `--validation` 构建隔离验收包。基线为独立 Android 工作副本，保留 697463 历史交付。

## 最终交互与验收

表单使用原版 jw.c.a 顶栏、iw.d.a 输入框、zg.b.n 设置行、mp.o.f 开关、填充及描边操作按钮和 hw.g 底部弹层。内容栏复用原主题 480dp 上限及 24dp 横向边距。SettingsPage 保有各自的滚动状态，原设置首页使用 SaveableStateHolder 在返回时恢复位置。相机提示走应用底部弹层，用户选择系统权限的步骤仍由系统显示。部分保存成功、错误等短反馈仍使用 Android Toast。

11 月 25 日 Android 14 模拟器最终 9 项通过。从会话进入设置、修改并保存角色提示词、重开读取并恢复默认、聊天模型假密钥遮罩及协议和流式切换、语音协议及开关、访问本机记忆、相机暂不可用弹层、横竖屏日记均有操作记录。横屏 1600×900 的角色提示词设置行保存前后坐标同为 [554,377][672,412]。900×1600 察看了日记立绘、角色编辑器、保存及取消按钮。QA 使用独立包名与虚构资料，验收包已卸载并恢复模拟器显示参数。脚本为 `work/android_ani_trial/tools/check_trial_ui_697464.py`，实际截图、表单测试与坐标在 `work/android_ani_trial/evidence/ui-697464-20261125-094622`。

发行包在模拟器由 697463 同签名覆盖升级为 697464，应用 UID 和初装时间一致，从普通入口启动，已取得原主题加载与 Ani 场景载入回调。产物为 `outputs/Ani-Android-Trial-697464/Ani-Android-Trial.apk`，大小 303868238 字节，SHA-256 为 `8191772d97769e6de28b3f2690a5d25e592af99b0526ba929a63112b75f5ef09`。配套文档 ZIP 收录最终测试回执、原图溯源和截图。尚未在实体 Android 手机验收，本轮也未重新做真人语音、屏幕授权后单帧预览或所有管理子项的逐项回归。
