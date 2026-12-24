# Animates 自用改造版（Self-Use Edition）

> **声明：个人自用版 · MIT 开源 · 如有侵权立刻下架**
>
> - 本仓库为 **Animates 自用改造** 项目的原创代码、构建工具、测试脚本与技术研究文档归档，仅供个人学习、交流与自用。
> - **本仓库不包含**原版客户端安装包（`.exe` / `.xapk` / `.apk`）、原厂二进制文件、Unity 资源包（`.bundle`）、角色模型、音频素材、私钥、签名证书或任何真实 API 密钥/私人配置。
> - 本仓库采用 [MIT License](LICENSE) 公开（仅适用于本仓库内的原创代码与文档，不涉及任何第三方专有内容）。
> - **如有侵权，请通过 GitHub Issue 联系，确认后将立刻下架并删除相关内容。**

---

## 目录结构

| 目录 | 说明 |
| :--- | :--- |
| `windows-bridge/` | Windows 本地桥接服务、实时语音流水线（STT/TTS/打断/缓冲）、控制台页面、测试与验证脚本 |
| `android/ani-trial/` | Android 自用体验版（阿妮）Java 源码、工具脚本与单元测试 |
| `android/mod/` | Android 自用改造早期工程源码、测试与阶段文档 |
| `android/original-ui/` | Android 原版界面复用相关源码、工具与验证脚本 |
| `docs/project/` | 脱敏后的项目工作规则（`AGENTS.md`）、交接记录（`HANDOFF.md`）与更新日志（`CHANGELOG.md`） |
| `docs/reports/windows/` | Windows 端改造、语音延迟、窗口交互与复核报告 |
| `docs/reports/android/` | Android 端改造、界面恢复、实时语音延迟与对照测试报告 |

## 隐私与脱敏说明

本仓库在公开前已执行自动与人工核查：

1. 已排除所有真实配置文件（如 `bridge_config.json`）、本地聊天存档、日志、缓存、备份、签名密钥、构建产物（APK/EXE/XAPK/bundle）。
2. 已将文档与代码中的个人网关域名替换为 `api.example.com`，将本机用户目录替换为 `<USER>`。
3. 使用前请自行配置你自己的 API 服务地址、模型与密钥，并确保密钥仅保存在本机安全位置，切勿提交到公开仓库。

## 许可范围与免责

- 本仓库中的原创代码与文档以 **MIT License** 发布，按“原样”提供，不作任何明示或暗示的担保。
- 涉及的第三方产品名称、商标及服务均归各自权利人所有。详见 [NOTICE.md](NOTICE.md)。
- **再次声明：本仓库仅作个人自用归档，如有侵权请立即联系，我将第一时间下架处理。**
