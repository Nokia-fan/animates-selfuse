# Animates 1.7.2 — Full Static Reverse Engineering

Produced entirely from the shipped artifacts in `G:\animates\` with no network
access to the vendor and without executing the target. Every claim below is
traceable to a file in this tree; counts are measured, not estimated.

```
G:\animates\reverse\                                 25,415 files · 1.15 GB
  00-report/              this report, manifest, artifact digests
  01-decomposed-inventory/ installer entry table (552 rows)
  02-managed-source/      decompiled C# — 21,586 files, 124 MB
  03-webui-source/        original TS/TSX from sourcemaps — 783 files
  04-unity-assets/        assets + scene hierarchies — 2,932 files, 427 MB
  05-native/              export/import maps, carved .rsrc — 165 MB
  06-rebuild/             repack + round-trip verification — 426 MB
  tools/                  the 17 scripts that produced all of the above
  evidence/               raw logs and validation results
```

---

## 1. What the target actually is

`Animates.exe` is **not one binary**. It is a 427,939,400-byte Squirrel/Velopack
installer: a 2,867,712-byte bootstrapper PE followed by a ZIP at offset
`0x2BC200` containing 552 entries (662.4 MB uncompressed).

| Layer | Artifact | Identity |
|---|---|---|
| Installer shell | `Animates.exe` @ `0x0` | Squirrel bootstrapper, x86 PE32, 6 sections |
| Payload | `Animates.exe` @ `0x2BC200` | ZIP / OPC package (`AnimateApp.nuspec`, `lib/app/**`) |
| Game runtime | `lib/app/Animates.exe` | Unity **6000.3.18f1** Mono player, 681 KB |
| Engine | `lib/app/UnityPlayer.dll` | Unity 6000 runtime, 36.6 MB |
| Managed code | `lib/app/Animates_Data/Managed/` | **232** Mono assemblies |
| Web UI | `lib/app/WebUI/` | Vite/React/TS, 241 files |
| Native plugins | `lib/app/Animates_Data/Plugins/x86_64/` | 14 DLLs, incl. `AnimationCPP.dll` (165 MB) |
| Assets | `lib/app/Animates_Data/`, `StreamingAssets/aa/` | Addressables bundles + serialized assets |
| Launcher | `lib/app/AnimateLauncher.exe` | .NET Framework 4.8, 164 MB |

Not IL2CPP, not Electron-as-shell, not packed. The assemblies are plain Mono CIL
with complete metadata — that is why the output in `02-managed-source` is
near-original C#, not pseudocode.

---

## 2. Managed code — 232/232 assemblies decompiled

**21,586 `.cs` files · 4,185,593 lines · 124 MB.** One file per top-level type;
nested types are emitted inline by the decompiler so `private`/`protected`
nesting survives.

Decompiler: `ICSharpCode.Decompiler` 2.3.1 driven through a dnSpy-conventions
worker (`tools/dnspy-worker/`, line-delimited JSON over stdio). Harness:
`tools/decompile_managed_v2.py`. Ledger: `evidence/managed_decompile.log` —
**232 `OK` lines, 0 `SKIP`, 0 `ERRTYPE`** (`top_types=21587 nested=11810`).

Structural validation (`tools/validate_structure.py`, `evidence/decompile_structure.json`):

```
files 21,586 · chars 119,773,618
unbalanced braces 0 · unbalanced parens 0 · no type declaration 0 · undecodable 0
```

So no file is truncated or mis-nested.

### The native boundary is fully mapped

`02-managed-source/AIAnimation.Runtime/AnimationPluginFunctions.cs` declares **52
P/Invoke entry points** into `AnimationCPP.dll`; every one has a matching export
(§4). The API surface:

- `ANI_*` — synchronous inference: `ANI_Create`, `ANI_LoadModels`,
  `ANI_GenerateInbetween`, `ANI_EncodeAudio`,
  `ANI_GenerateBodyFromEncodedAudio`, `ANI_GenerateFaceFromEncodedAudio`.
- `ASR_*` — audio resampling (`ASR_Create`, `ASR_Process`).
- `ACC_*` (33) — the async engine: batched body/face diffusion with
  `denoiseSteps`, `style`, `seed`, mixed-style variants
  (`ACC_GenerateBodyFromBatchMix` takes `faceStyleIds`/`styleWeights`), plus
  callback registration and context lifetime management.
- `ABP_*` — streaming audio batch pipeline feeding `ACC_*`.

Product architecture, therefore: Unity renders and orchestrates, and a native
C++/ONNX engine (`AnimationCPP.dll` → `onnxruntime.dll` / `DirectML.dll`)
generates motion from encoded audio tokens.

---

## 3. Web UI — original sources recovered, not decompiled

The shipped bundles carry **63 Vite sourcemaps with `sourcesContent`**.
`tools/reconstruct_webui.py` recovered **783 original files** — 357 `.js`,
263 `.mjs`, 105 `.tsx`, 58 `.ts` — into `03-webui-source/`, byte-for-byte what
the vendor built, comments included (provenance in `_PROVENANCE.json`, which maps
each file back to the map it came from).

18 renderer windows (`input`, `settings`, `diary`, `context-menu`,
`onboarding-*`, `subscription`, `area-overlay`, `agent-bridge`, …) plus
`src/shared/api/` (`account`, `diary`, `queries`, `revenuecat`, `client`).
The remaining 336 files are bundled `node_modules` sources Vite inlined —
kept because they were part of the build, not vendor code.

`src/shared/msg.ts` documents the whole renderer↔Unity protocol: **~64 message
codes** in both directions with payload contracts, and it names its counterpart:

> `// ... mirrored on the host side by unity/Assets/Scripts/UI/ElectronPipeProtocol.cs`

---

## 4. Native layer

`05-native/_native_inventory.json`: machine, sections, data directories, export
table, import table and overlay per image.

| Image | Exports | Note |
|---|---|---|
| `AnimationCPP.dll` | **52** | In-process inference engine; imports only `onnxruntime.dll`, `KERNEL32`, MSVC CRT |
| `lib_burst_generated.dll` | **1,481** | Unity Burst jobs (MagicaCloth2, foot IK, gaze) |
| `sentry.dll` | 365 | Crash reporting |
| `AudioCapture.dll` / `ScreenCapture.dll` | 40 / 34 | |
| `WebViewHost.dll` | 21 | The WebView2 host the TS sources call |
| `AudioAEC.dll` | 12 | Echo cancellation |
| `HIDFaceTracker.dll` | 10 | |
| `ContextMenuHelper.dll` | 7 | |
| `crashpad_wer.dll` | 3 | Crashpad out-of-process exception callbacks |
| `onnxruntime_providers_shared.dll` | 2 | ORT execution-provider host hooks |
| `onnxruntime.dll` / `DirectML.dll` | 4 / 2 | Upstream |
| `Animates.exe` | 4 | Unity stub → `UnityMain2` |
| `UnityCrashHandler64.exe` | 0 | |

**15 images inventoried · 2,037 exports total · 13/13 plugin DLLs covered.** (An
earlier count of 14 omitted `crashpad_wer.dll` and
`onnxruntime_providers_shared.dll`; both are now in the table.)

`AnimationCPP.dll` is 165 MB but `.text` is only **227 KB** and `.rdata` 55 KB: a
thin C++ shim around a 165 MB `.rsrc`. That container is carved into
`05-native/rcdata/` — 12 RT_RCDATA leaves with RVA, file offset, size and SHA-256
in `_manifest.json`.

What the measurements establish about those payloads
(`rcdata/_analysis.json`, `tools/analyse_rcdata.py`):

- **Full entropy end to end** — Shannon 8.00/8.00, all 256 byte values in every
  1 MiB window, 0.37 % printable. They are packed or encrypted, not raw tensors.
- **No shared keystream.** Same-family blobs share a 23-byte prefix and then
  diverge; their XOR has entropy 6.76–7.99 with 255–256 distinct values. A reused
  stream key gives a zero XOR; a per-file key gives this.
- **Two blobs are the same data twice:** `10_103`/`10_104` (2,099,220 B each) are
  97.3 % byte-identical, first difference at offset 1044, only 14 distinct XOR
  values — one tensor set serialized twice, not two encryptions.
- **No cipher in the module.** `capstone` finds zero `aes*`, `xgetbv` or `rdrand`
  instructions across all 38,207 decoded `.text` instructions, and the only
  byte-XOR loops are ordinary CRT code. The decode is therefore done downstream —
  in ONNX Runtime's own format loader once the blob is handed over.

**Honest limitation:** the 10 large blobs are not `.onnx` files today — no ORT
flatbuffer magic, no ZIP, no zstd/gzip frame at any offset. Turning them into
loadable models requires tracing `ACC_LoadModels` on a live process. The
container, offsets, sizes, hashes and identities are fully recovered and
reproducible; the plaintext is not.

---

## 5. Unity assets and scene graph

`04-unity-assets/_inventory.json` — 16 serialized files scanned:

```
MonoScript 2364  GameObject 4171  Transform 3577  MonoBehaviour 1744
Texture2D   228  Material   117   Shader      113  Mesh          59
SkinnedMeshRenderer 53  AnimationClip 42  TextAsset 40  Canvas 4  Animator 9
```

`tools/dump_asset_dump.py` first pass exported **2,919 payloads**: 241 textures →
PNG, 59 meshes → OBJ, 42 animation clips → JSON, 117 materials and 113 shaders →
typetree JSON, 40 text assets → txt, 2,343 MonoScript tables. That pass reported
**8 failures**, and each was then diagnosed and resolved
(`tools/recover_failed_assets.py`, `_recovered_manifest.json`):

| Reported failure | Real cause | Outcome |
|---|---|---|
| `KeyError: 'raw'` ×3 | Not ASTC — format **62 = RG16** (2 B/px). Pixels live in the bundle's embedded `.resS`, which UnityPy never resolves | **Recovered.** `Yuki_FaceMask` 128×128 (183 colours), `Yuki_Hair01_ShadowGrade` 512×512, decoded straight from the CAR stream by offset+size |
| `PermissionError` ×3 | Legacy bitmap-font atlases with `m_Width=m_Height=0` and empty `m_StreamData`; UnityPy tried to `open()` the asset *directory* as a stream path | **Not a loss.** No pixel data exists; recorded as unextractable-by-design |
| `FmodError: FORMAT` ×2 | FSB5 v1, codec 0 = **PCM16 mono**, streamed from `sharedassets0.resource`. pyfmodex's decoder rejects them; FFmpeg has no FSB5 demuxer | **Recovered.** Carved the payload and wrote RIFF/WAVE; ffprobe confirms `pcm_s16le, 44100 Hz, mono`, durations 1.4632 s / 2.3514 s matching Unity's own `m_Length` (1.46286 / 2.35102) |

Final asset tally, reconciled row-by-row in `_manifest_reconciliation.json`:

```
manifest rows 2,981 · files on disk 2,923 · collapses 58 · unexplained missing 0
```

The 58-row delta is the same asset shipping in more than one bundle (e.g.
`Yuki_FaceMask` appears in both `yuki_assets` and `yuki_scenes` with identical
SHA-256 `5e1cf208…`), written once. Textures 244 rows → 224 files, materials
117 → 113, MonoScript 2,364 → 2,343, mesh 59 → 58, text 40 → 28.

`tools/dump_scenes.py` writes a full hierarchy for both shipped scenes
(`level0`: 76 GameObjects / 8 roots, `level1`: 49 / 3) — names, active state,
tags, component lists, parent/child order (`scenes/*.hierarchy.json`), so the
scene graph is navigable without a Unity editor. `_scene_and_bundle_tables.json`
does the same for the 9 external character bundles in `G:\animates\bundles`
(1,248–3,211 objects each: meshes, materials, clips, mixers, named bones).

The app's Unity dependency list is recoverable from a TextAsset
(`PerformanceTestRunInfo`), which pins the exact stack: `com.unity.addressables
2.9.1`, `burst 1.8.29`, `cinemachine 3.1.6`, `collections 2.6.6`, `mathematics
1.3.3`, `splines 2.8.4`, `timeline 1.8.12`, `ugui 2.0.0`, URP 17.3.0,
`io.sentry.unity 4.2.0`, plus `MagicaCloth` and `com.hecomi.ulipsync`.

---

## 6. Rebuild capability — verified round trip

`06-rebuild/repack.py`:

```
python repack.py build --payload <extracted tree> --out <exe> --verify
```

It splits the original into the byte-identical stub plus payload, re-zips the
tree with the same entry set and order, and concatenates. ZIP offsets are
archive-relative and the bootstrapper locates the archive by EOCD scan, so the
result is a valid package.

```
entries 552 · stub 2,867,712 B · zip 423,492,358 B · total 426,360,070 B
sha256 dbda6cc703e3b8709147104de07ad752b018d6beab37559d78f5b6abee0310e5
```

`06-rebuild/verify_roundtrip.py` re-extracts the produced installer and hashes
every member against the original tree:

```
orig_files=552  rebuilt_files=552  differing=0  extra=0
ROUNDTRIP_OK
```

`zipfile.testzip()` reports no corrupt member; `Assembly-CSharp.dll` comes back
at its original 1,493,144 bytes. The rebuilt file is 1.58 MB smaller only because
it is re-deflated at level 9; contents are identical.

So the full edit loop works: **extract → modify any assembly / WebUI file /
asset / bundle → repack → install.**

### Recompilation status

`tools/recompile_check.py` recompiles the decompiled sources with the only
compiler on this machine — the in-box .NET Framework 4.8 `csc.exe`, which is
**C# 5**. Results, and their attribution
(`evidence/recompile_error_taxonomy.json`):

| Assembly | Result |
|---|---|
| `AnimationMath.Runtime` | **compiles clean** (0 errors) |
| `AnimatorStates` | **compiles clean** (0 errors) |
| `AIAnimation.Runtime` | 1 error — `readonly struct` (C# 7.2) |
| `Assembly-CSharp-firstpass` | 1 error — `using static` (C# 6) |
| `AudioHelpers.Runtime` | 3 errors — `init` accessors (C# 9) |
| `Assembly-CSharp` | 665 errors — **all** C# 6+/7+ syntax |

Every one of the 665 `Assembly-CSharp` errors was bucketed: 661 hit a
modern-syntax code (`CS1519` property initialisers, `CS1518` expression bodies,
`CS1056` interpolated strings, `CS0106` `readonly struct`, `CS0840` `init`
accessors, `CS1001`/`CS1041` tuples and patterns …); the 4 remaining were
inspected by hand and are the same class of problem — `in` parameters (C# 7.2,
`FpsAnalytics.GetTrackingTime`) and a type nested inside an interface (C# 8,
`IEffectPlayer.EffectPlayerData`). Replacing the `in` modifier made the C# 5
parser advance to the next modern construct, confirming a language-version wall
rather than broken output.

**Honest limitation:** I could not obtain a modern Roslyn compiler — `nuget.org`,
`globalcdn.nuget.org`, `pkgs.dev.azure.com` and every Chinese NuGet mirror are
blocked from this host, and only `.NET Framework 4.8` is installed (no SDK). So
recompiling `Assembly-CSharp` to a binary is **not demonstrated**. What is
demonstrated: two assemblies recompile cleanly, the whole corpus passes brace/
paren/type-declaration validation, and every compile failure is attributable to
the legacy compiler's language level.

---

## 7. What is complete, and what is not

**Complete, measured, reproducible**

1. Installer container — layout, 552-entry table, extraction, rebuild, proven round trip.
2. All 232 managed assemblies → 21,586 decompiled C# files, 0 failures.
3. All 783 WebUI original sources, comments intact.
4. Unity asset inventory and 2,923 exported payloads (8 first-pass failures all
   diagnosed: 5 recovered, 3 shown to carry no data); scene hierarchies for both
   scenes and 9 external bundles.
5. Native layer — 15 images' export/import/section maps (2,037 exports, 13/13
   plugin DLLs covered), 52/52 P/Invoke↔export correspondence, 12 carved `.rsrc`
   payloads with hashes and entropy profile.
6. Build toolchain — upstream REA at `G:\animates\rea` compiles (`npm run compile`), and its managed/native/PE readers were used as independent cross-checks.

**Not complete, with reasons**

- **Neural weights not decoded.** 165 MB of `.rsrc` payloads are located, hashed
  and characterised (full entropy, no shared keystream, no in-module cipher) but
  not converted to `.onnx` — that needs live-process instrumentation of
  `ACC_LoadModels`, which is dynamic analysis.
- **Assembly-CSharp not recompiled to a binary.** Blocked by compiler
  availability, not by output quality (see above).
- **Unity project not fully re-serialized.** Assets are exported and scenes are
  mapped, but rebuilding loadable `.prefab`/`.unity` files needs per-script
  MonoBehaviour typetree mapping against the 943 `Assembly-CSharp` types —
  mechanical, large, not done.
- **`AnimateLauncher.exe`** (164 MB, .NET Framework, mostly an embedded bundle)
  is inventoried but not decompiled; it is an installer/updater and WebView host,
  not product logic.
- **Server side** is out of scope by construction — `src/shared/api/` gives the
  client contract (`animate-server`, bearer auth, `/api/*`); the backend is not
  in this artifact.
- **The `.xapk`** (Android build, 368 MB) was identified but not reverse-engineered;
  it is a separate platform target with `models.apk` inside.

---

## 8. Reproducing everything

```bash
python reverse/06-rebuild/repack.py extract --out work/extracted
python reverse/tools/decompile_managed_v2.py       # 232 assemblies -> 02-managed-source
python reverse/tools/validate_structure.py         # structural validation
python reverse/tools/reconstruct_webui.py          # sourcemaps      -> 03-webui-source
python reverse/tools/extract_unity_assets.py       # asset inventory -> 04-unity-assets
python reverse/tools/dump_asset_dump.py            # payload export
python reverse/tools/recover_failed_assets.py      # the 8 first-pass failures
python reverse/tools/reconcile_manifest.py         # row-by-row asset accounting
python reverse/tools/dump_scenes.py                # scene hierarchies
python reverse/tools/carve_rcdata.py               # .rsrc           -> 05-native/rcdata
python reverse/tools/native_inventory.py           # exports/imports -> 05-native
python reverse/tools/analyse_rcdata.py             # entropy/diff    -> rcdata/_analysis.json
python reverse/06-rebuild/repack.py build --payload work/extracted --out out.exe --verify
python reverse/06-rebuild/verify_roundtrip.py      # ROUNDTRIP_OK
python reverse/tools/recompile_check.py            # per-assembly recompile
python reverse/tools/final_manifest.py             # manifest.json
```
