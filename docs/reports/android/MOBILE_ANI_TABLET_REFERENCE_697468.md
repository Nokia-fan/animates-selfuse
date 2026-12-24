# 阿妮平板日记页头实拍对照 · 697468

2026-11-25。参照为用户提供的三张竖屏照片。第一张是居中圆头像和白色加载环，第二张是会话已呈现角色、底部仍显示“正在连接…”的状态，第三张是日记页。本轮使用第三张修正平板日记页头。账号天数、未读数、日期和季节服装都是画面当时的状态。

## 同一句话的对照

用虚构日记标题“有点小委屈”，在 Android 14 模拟器从应用内打开日记。697467 的短气泡随整个页头靠右，在平板上与人物拉开。697468 将原气泡放到立绘右侧，把原两枚尾点转到左上，保留文字方向、入场动画和署名。平板页头按参考图调整立绘尺寸、左边距，并使用项目已有的 Animates 矢量字标居中绘制。普通手机沿用 697467。立绘与整组心情图层一起调整，脸红的形状、相对锚点和动画继续由原安卓组件决定。

参考照片为 889×1280；模拟器用 1067×1536、204dpi 截屏。两张归一到 889×1280 后，气泡白色主体边界（右、下边界不含）分别为 (205,160)–(319,202) 和 (205,160)–(315,203)。拟合现有随包立绘后，两图的左眼中心分别约为 (99,116) 和 (99,117)，右眼均约为 (124,131)。人物构图与照片吻合；原厂下发图片的字节仍未取得。气泡宽度、字体粗细、背景色和返回按钮仍可看出差异。

## 实际验证范围

- Android 隔离包回放平板空日记、同句短标题及 153 字符长标题，长标题页头限两行，进入详情可读全文。两行是保护角色名的本地适配，照片仅展示短句。
- 普通手机尺寸回放 SHY，短标题的文字边界与 697467 同为 (355,352)–(743,414)。第三张照片没有显示 SHY，无法用它核验脸红的视觉落点。设备显示配置已恢复，验收 UID 已卸载。
- 发行包与验收包四个 DEX、阿妮立绘及字标资源一致。发行包从 697467 原位升级为 697468，安装时间、UID 保留，正常入口加载原主题与阿妮场景。独立验收包使用虚构条目。
- 第一、二张图留作启动头像环与会话连接状态的独立参照；本轮没有验收对应的完整画面、万圣节场景和切换时序。实体平板显示及害羞状态与原厂同屏比较仍待验证。

## 修改、构建和交付

修改入口位于 work/android_ani_trial 下的 src/local/animates/originalui/TabletDiaryThought.java、tools/patch_tablet_thought.py、tools/build_offline_probe.py 和 tools/package_ani_trial.py。仅在最小宽度和当前宽度均达到 600dp 时使用宽屏布局。字标取自 work/mod_workspace/WebUI/assets/icons/figma/logo-animates.svg。修改前备份在 work/android_ani_trial/backups/before-tablet-reference-697468。

使用 G 盘既有工具链，从项目根目录执行 work/bridge_env/Scripts/python.exe work/android_ani_trial/tools/build_offline_probe.py --native；验收包另加 --validation。tools/check_tablet_reference_697468.py 接收隔离构建的 build.json。逐机证据见 work/android_ani_trial/evidence/tablet-reference-697468-final/ui.json；对照数值、升级记录与构建校验在 work/android_ani_trial/evidence/tablet-delivery-697468。

交付目录 outputs/Ani-Android-Trial-697468 包含安装包、配套文档 ZIP 和 SHA256SUMS.txt。安装包 SHA-256 为 905d872afe823d6df00111e8a3e38de8958f9248b015dffaa71ae04c9320b468。
