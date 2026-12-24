# Windows 原版阿妮头像心情特效

2026-11-25。核对项目保留的 Windows 安装器解包，sq.version 为 1.1.2。公开检索覆盖 Animates、Ani、Windows、diary、mood、sparkles 和对应中文关键词。[Animation Inc. 产品页](https://www.animation.inc/)可确认产品与 Windows 平台；检索到的公开资料没有足以定位五种特效的 Windows 同状态演示。

## 原包与位置

原版 context-menu 的 CharacterHeader 将 MoodOverlay 置于 22 CSS 像素的圆头像上，按左上角为原点将 44×44 设计框缩放 0.5。关联调用见 reverse/03-webui-source/src/renderer/context-menu/CharacterHeader.tsx。日记内页的 CharacterPanel 大立绘没有此调用。useDiaryUnread.ts 从返回的一页日记取未读条目，按 created_at 取最新一条的 emoji；无未读或没有对应心情时不显示特效。未读数字另绘。特效挂载时播放一遍。

| 心情 | 44×44 框内的设计中心 (x,y) | 表现 |
| --- | --- | --- |
| WOW | 小星 (−0.65,−1.40)，大星 (11.85,10.01) | 左上两颗星先后弹出，小星伸出头像边缘 |
| SHY | (22.45,25.92) | 两组红斜线作为一个图层横跨头像中部偏下，轻颤并缩放 |
| LOVE | 大心 (6.56,−2.85)，小心 (11.74,10.72) | 左上双心依次上浮 |
| CRY | (32.57,31.49) | 右下蓝泪滴下落 |
| RAGE | (5.97,4.04) | 左上红色生气符号跳动 |

## 回放与范围

使用未改动的出厂资产 work/extracted/lib/app/WebUI/assets/App-DVeuwf8W.js，在隔离浏览器的本地响应中额外导出原心情组件；使用原 React、CSS、头像、图元和关键帧，传入五种固定情绪、原 22px 尺寸。测试页面将小头像等比放大三倍供查看，未接厂商账户或写入日记。每隔 100ms 取样，0 至 1.7 秒共 18 帧。实测图层数为 2、1、2、1、1。work/android_ani_trial/evidence/windows-mood-effect-20261125/windows-mood-original-component.gif 是组件回放，循环与末帧停留为对照展示设置。没有采集登录状态下的整窗录像。

Android 697468 日记大立绘使用原安卓页头心情图层与最近日记的心情。现有安卓 SHY、WOW 日记截图和 Windows 菜单头像属于两个位置，不能按窗口或等比例头像坐标互相校正。本轮没有验证 697468 会话入口的未读头像特效。无产品改动，无新 APK。

## 点进日记后的大立绘

Windows 1.1.2 的 CharacterPanel 只在立绘上方显示可选的想法文字气泡，五种头像特效没有挂载到大立绘。Android 1.7.2 的 yq/f.java 为日记页另设 240×240 的局部设计画布。以画布左上为原点，星星中心约 (50,89)、(27,68)，双心约 (37,77)、(48,105)，整组害羞线约 (121,145)，泪滴约 (141,176)，生气符号约 (54,57)。图层还受原动画轨道影响。

横屏效果图 work/android_ani_trial/evidence/windows-mood-effect-20261125/android-diary-hero-states.png 由 697465 隔离模拟器五张截图的相同区域裁切拼成。按当前肩像，星星靠左边缘，害羞线偏到下颌和颈侧，泪滴落到下巴下，生气符号接近返回键。这些位置来自旧体验版回放。697468 的平板改动连同心情层缩放立绘，用户提供的日记照片没有可用于对位的心情图案。
