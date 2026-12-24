# 原客户端主动消息与通知核对

2026-11-14，仅静态代码核查，未触发系统通知、发送消息或调用模型。

## 可确认

- Windows恢复WebUI的renderer/diary/useDiaryUnread.ts读取未读日记数与最新未读情绪；context-menu/CharacterHeader.tsx在头像旁显示UnreadBadge和MoodOverlay，点击打开原日记页。这是应用内未读提示，不证明Windows系统Toast或主动聊天。
- Android原AnimateNotificationServiceExtension.java:33起解析推送自定义数据character_id/push_ref_id，打开MainActivity并路由角色。原AnimatePushNotificationFactory继承PushwooshNotificationFactory，defaultNotification将通知category设置为msg。可证明有角色消息推送接收/展示/点击路由代码；工厂部分方法反编译不完整，未实机验收。
- 手机版另有会话控制、屏幕共享状态通知，属于运行状态提示，不能等同于角色主动关怀。完整来源见apk-reverse/MOBILE_SELF_USE_SPEC_20261114.md的S09–S11。

## 尚不能确认

本轮有界检索Windows shared/renderer/主程序集的proactive、spontaneous、reminder、Notification等关键词，未找到足以证明“LLM自主决定何时找用户聊天”的完整调度/生成实现。原服务端缺失，不推定原产品绝无主动消息，也不将手机推送接收端等同于主动生成算法。动画Timeline的INotification、跨组件Notify调用和引导nudge不是系统消息推送。

## 自用版当前

原Windows日记未读展示保留、本地日记接口已适配，但未进行本轮UI或系统通知验收。未接桌面主动开口、Windows Toast或自有手机远程推送；每日后台日记生成不自动等于发通知，LLM记忆工具也不自动对外发消息。若继续接入，需单独实现触发/消息生成、持久待发、通知许可/免打扰和点击路由；本轮只核对，不默认开启打扰。

本轮同步HANDOFF、CHANGELOG与副本docs，未改运行程序或Android源码，不创建新程序包、不改写历史文档ZIP。
