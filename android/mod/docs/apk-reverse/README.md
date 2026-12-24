# Animates 1.7.2 — Android/XAPK full static reverse engineering

> 2026-11-15后续：[MOBILE_PERSONAL_CANDIDATE_20261115.md](MOBILE_PERSONAL_CANDIDATE_20261115.md)。本机连续性已写入候选并有v10限定运行记录，修正版v11未完成设备回归，正式仍v9；不能把候选编译当全部能力通过。

> 2026-11-15系统功能后续：[MOBILE_SYSTEM_FEATURES_20261115.md](MOBILE_SYSTEM_FEATURES_20261115.md)记录v9实际PiP/本机通知/授权单帧明确发送、自有模型固定图识别和八角色重建；优先于下方旧未实现时点。真实语音/真机/完整后台及记忆日记等仍欠。

> 2026-11-15后续自用更新：[MOBILE_USABILITY_VOICE_20261115.md](MOBILE_USABILITY_VOICE_20261115.md)记录697407/v7换装/完整存档/业务修复及独立TTS/STT配置和合成链验收；优先于下方旧时点。真实语音服务/听感、PiP/视觉通知/长期记忆日记仍未完成。

> 2026-11-15 业务复核补充：[换装与业务审查](MOBILE_WARDROBE_BUSINESS_REVIEW_20261115.md)。12服装/8独立发型对象静态存在，Nixie第二服装未找到，当前手机版换装UI/调用/保存尚未接入。新发现截断完成判定及新Intent取消问题尚未修复；原有通过项不覆盖这些分支。本轮未更改APK。

Current role resources (2026-11-15): [Eight-role Android resource packaging and offline checks](MOBILE_CHARACTER_RESOURCES_20261115.md). Version 697403/v3 is installed with configuration/history preserved. Nine matching Android bundles from the original catalog are local; all eight roles loaded twice without INTERNET permission, and Ani cold-started in a new process. Windows supplemental bundles were not reused. Earlier two-role notes below are historical; speech and other product gaps remain.

Latest acceptance (2026-11-15): [Mobile runtime checks and v2 fix](MOBILE_ACCEPTANCE_20261115.md). Version 697402 is installed with existing self-use configuration/history retained. Yuki/Nixie loaded; six other selections timed out in v1, now clearly marked unavailable and prevented from hanging the local loader. Nineteen checks passed, with the initial 50-second cold-launch timeout retained as a performance observation. Real gateway/short context, lifecycle and cleanup have separate receipts; this remains a text/character preview.

Memory/context investigation (2026-11-15): [Original mobile data flows](MOBILE_MEMORY_DIARY_CONTEXT_20261115.md) traces onboarding fact/summary editing and confirmation, remote diary pagination/read-state APIs, and session/current-input contracts. Server memory extraction/retrieval, diary generation and model-context policy remain unavailable; no new runtime acceptance is claimed.

Portability review (2026-11-15): [Desktop-to-mobile capability comparison](MOBILE_DESKTOP_PORTABILITY_20261115.md) maps current EXE work to Android, including speech, memory/diaries, proactive conversation, PiP, screen sharing and notifications. It identifies the preview's 30-turn retention, missing model-tool/task pipeline and unregistered mobile services; proposed capabilities are not claimed as implemented.

Self-use preview (2026-11-15): [Android phase one](ANDROID_SELF_USE_PHASE1_20261115.md) records the separate `work/android_mod` project, side-by-side package, local startup/API settings and actual own-gateway text replies. Yuki/Nixie rendered through original native callbacks. JDK21/API36/SDK tools are on G:. Speech, PiP, screen understanding, notifications and the complete original UI remain unfinished. Missing-tool/no-modification notes below describe earlier stages.

Runtime update (2026-11-15): [LDPlayer/original APK validation](LDPLAYER14_RUNTIME_VALIDATION_20261115.md) records successful emulator installation and APK startup, with character/voice acceptance still blocked by Google Play licensing and account sign-in. [Toolchain readiness](MOBILE_TOOLCHAIN_READINESS_20261115.md) distinguishes working tools, the preserved corrupt Apktool and its verified replacement, missing compiler/SDK components, and G-drive cache configuration.

Source-level reconstruction of `Animates_1.7.2_APKPure.xapk`, kept **separate**
from the Windows desktop reconstruction in `../reverse` and `../work`.
Nothing here overwrites or depends on the desktop tree; the only cross-read is a
read-only comparison in `tools/09_cross_reference_desktop.py`.

Read `STATUS.md` first, then [MOBILE_SELF_USE_SPEC_20261114.md](MOBILE_SELF_USE_SPEC_20261114.md) for the current mobile feature inventory, confirmed self-use goals and staged acceptance requirements. [SELF_USE_ASSESSMENT_20261114.md](SELF_USE_ASSESSMENT_20261114.md) preserves the initial Android/desktop comparison; the newer mobile specification takes precedence on scope and references the latest November 14 desktop memory/diary/vision policy.
`toolchain/pyenv/Scripts/python.exe tools/verify_apk.py .` checks selected file counts, ZIP integrity, and existing evidence JSON/logs. It does not rerun every analysis or verify installation/runtime behaviour.

## Directory map

| dir | contents |
|---|---|
| `00-extract/` | the four APK splits unpacked verbatim out of the XAPK |
| `01-il2cpp-bin/` | `libil2cpp.so` + `global-metadata.dat`, Cpp2IL `dll_il_recovery` output (104 assemblies), and `out_isil/` (per-type ARM64 disassembly + recovered ISIL) |
| `02-managed-source/` | **9,607 decompiled C# files**, one per top-level type, namespace-named |
| `03-java-source/` | `with-res/` = jadx Java (13,454 files, includes AndroidManifest.xml and resources); `smali/` = baksmali sources for all three dex; `dex/` = the original dex |
| `04-unity-assets/` | every addressable bundle + player-data file, exported with name-resolved MonoBehaviours (1,774 objects, one JSON each), textures, meshes, shaders, TextAssets |
| `05-evidence/` | every machine-readable proof: decompile ledger, coverage diffs, dex round-trip, asset manifest, crypto analysis, repack and signing reports |
| `06-models/` | the 15 `models.apk` payloads in their shipped encrypted form, plus `partial-plaintext/` (5.63% of the keystream recovered and validated) |
| `07-rebuild/` | rebuilt splits, reassembled dex, local signing key, three XAPK variants |
| `tools/` | one script per pipeline stage, plus `verify_apk.py` + `claims.json` (the gate) |
| `toolchain/` | JDK21-JRE, jadx 1.5.3, baksmali/smali 2.5.2, Android build-tools 35, Cpp2IL, and a `pyenv` with UnityPy + TypeTreeGenerator |

## Reproduce

```powershell
# G:/animates/apk-reverse
python tools/decompile_managed.py            # 01 -> 02
python tools/05_model_crypto.py              # models.apk payload analysis
python tools/01_enum_types.py                # type inventory
python tools/02_check_managed_coverage.py    # completeness gate
python tools/extract_unity_assets.py         # 04 (needs toolchain/pyenv)
python tools/03_check_dex_roundtrip.py       # baksmali -> smali -> dex proof
python tools/06_repack.py modified           # 07 + per-member verification
python tools/07_sign.py                      # sign + apksigner verify
python tools/check_export_reconciliation.py  # enumerated == written + failed
python tools/verify_apk.py .                 # all claims
```

Java stages need the bundled JRE on PATH; the Unity stage needs
`toolchain/pyenv/Scripts/python.exe`, because the system Python lacks
UnityPy/TypeTreeGeneratorAPI.

## Rebuild outputs

`07-rebuild/Animates_1.7.2_signed.xapk` contains splits signed with the local key in
`07-rebuild/keys` (CN=Animates Repack). All four signed splits passed a fresh
apksigner verification on 2026-11-14; installation and startup remain untested.
The vendor signature is not preserved, so this key cannot update the vendor-signed app.
See `STATUS.md` and `SELF_USE_ASSESSMENT_20261114.md` for verification limits.
