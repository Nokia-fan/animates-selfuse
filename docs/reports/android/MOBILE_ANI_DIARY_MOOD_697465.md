# 安卓阿妮 697465 · 日记页心情与想法

## 对照原版

安卓客户端的日记分页按 createdAt 从新到旧排列。DiaryContentUi 取第一条的 mood，经 wq.x 传给日记头的 heroEmotion。缺少日记或首条没有可用心情时，贴纸留空。LOVE、SHY、WOW、CRY、RAGE 都有原版动画素材，happy 和 sad 是兼容输入。条目是否已读、日历目前选中哪一天都不参与选择。可查原安装包反编译中的 ra/k.java:31、wq/b0.java:69、wq/x.java:29、sb/f.java 与 cr/m0.java:345，公共路径为 apk-reverse/03-java-source/with-res/sources。

安卓原版 cr.m0.f 实现了文字、气泡和“此刻的想法”标签。这份 APK 的远端 DTO 有 current_thought，但转换为摘要时只读取相伴和连续天数，zq/x.smali 构造分页内容时把 teaser 置空。Windows 日记 App.tsx 读取 summary.current_thought.title；CharacterPanel.tsx 用带尾点的气泡显示它。自用 Windows 适配 work/local_store.py 的 diary 状态从当前角色最新未删除日记取标题和情绪。这里没有厂商服务器内部生成算法的依据。

## 体验版行为

697464 固定传 WOW，想法为空。697465 用当前角色的本机日记填同一套原版安卓组件。按创建时刻倒序，时间完全相同按 ID 稳定排序。编辑老日记不会把它推到首位，补写旧日期的新条目按实际创建时刻排序。未知心情不猜测，也不借用旧条目的表情。气泡取首条标题，旧版自动日记保存时添加的日期前缀仅在气泡中去掉。手动标题和存档保持原样。独立记忆条目及摘要不会替换日记页头。默认自动日记提示词要求用有对话依据的一句心里话做标题，已有自定义模板优先。

PersonalStore 在本机日记事务成功后通知当前角色的活动日记页。页面按条目 ID 保留打开的详情；被删除的详情退回列表。离开页面和销毁 Activity 时解除监听。渲染只使用本机数据；自动整理仍需原有许可。核心修改在 OriginalDiary、OriginalRenderer、OriginalAbi、PersonalStore。使用独立工程 work/android_ani_trial/tools/build_offline_probe.py --native 构建，隔离包增加 --validation。此前版本留在 outputs/Ani-Android-Trial-697464。

## 验证记录

Android 14 隔离模拟器使用虚构日记、独立包名，不读取真实用户资料，无模型调用。首轮横屏查看了空态、五种心情、含中文标题的原“此刻的想法”气泡、未知心情、按创建时间选择补写旧日日记以及角色隔离。LOVE 显示爱心，SHY 显示羞红线，WOW 显示金色星光，CRY 显示蓝泪滴，RAGE 显示生气符号。泪滴有隐藏阶段，连续采样时已拍到纯蓝色填色。编辑和删除均经本机管理的真实操作，点选昨天可以阅读昨天的正文。

本轮发现详情右上“关闭”与数据刷新使用了同一回调。已将原 CloseEntry 事件专门接到关闭当前详情；后台数据变化仍保留用户的阅读位置。隔离测试工具为 work/android_ani_trial/tools/check_trial_diary_697465.py。用户资料区不写入演示日记。


最终签名发行 APK 的 SHA-256 为 `24c255f1952ae6980ca97ace0e31fd445f4447b4b4327b3ffa80e22b137abcb0`，隔离验收版为 `c3690fb0606c3901c283e72242a0a42e6c2117f6661bcb5e01496c631818ebba`。两包的产品源码哈希一致，原始阿妮立绘校验相同。最终 15 项设备检查通过，包括最终 CloseEntry、同进程保存刷新、删除后回退到下一篇、后台生成所使用的同一存档格式、无效心情的无贴纸对照、五种贴纸与横竖屏中文气泡。最终回执、像素比较及截图在 `work/android_ani_trial/evidence/ui-697465-diary-20261125-102357`。900×1600 的两张示例为虚构标题，未调用模型写入用户存档。尚未在实体手机验收，未等待一次自然跨日的自动任务，也未连接厂商云端 current_thought 服务。

模拟器上的用户体验版已从 697464 覆盖升级为 697465，应用 UID、首次安装时间保留，普通启动收到原主题及阿妮场景加载回调。
