"""Exercise real settings and diary UI on the isolated Ani validation UID."""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import sys
import time
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ADB = ROOT.parent / "android_toolchain/sdk/platform-tools/adb.exe"
APP = "inc.animation.animate.selfuse.anitrial.validation"
ACTIVITY = APP + "/local.animates.originalui.OriginalUiActivity"
SYNTHETIC_KEY = "qa-fake-key-disposable-697464"
OUT = ROOT / "evidence" / datetime.now().strftime("ui-697464-%Y%m%d-%H%M%S")
checks = {}
frame_sizes = {}
tree_number = 0


def adb(*args, timeout=35, required=True):
    response = subprocess.run([str(ADB), "-s", "emulator-5554", *map(str, args)],
                              capture_output=True, timeout=timeout)
    if required and response.returncode:
        raise RuntimeError("ADB command failed: " + str(args[:3]))
    return response.stdout


def shell(*args, **kwargs):
    return adb("shell", *args, **kwargs).decode("utf-8", errors="replace").strip()


def tree(name=None):
    global tree_number
    tree_number += 1
    path = f"/data/local/tmp/ani-ui-697464-{tree_number}.xml"
    shell("uiautomator", "dump", path)
    raw = adb("exec-out", "cat", path)
    shell("rm", path)
    if name:
        # Every entered value is a test fixture, but avoid retaining any unmasked key.
        (OUT / (name + ".xml")).write_bytes(raw.replace(SYNTHETIC_KEY.encode(), b"[fixture]"))
    return ET.fromstring(raw)


def screen(name):
    png = adb("exec-out", "screencap", "-p")
    frame_sizes[name] = struct.unpack("!II", png[16:24])
    (OUT / (name + ".png")).write_bytes(png)


def pos(node):
    return tuple(map(int, re.findall(r"\d+", node.get("bounds", ""))))


def tap(node):
    x1, y1, x2, y2 = pos(node)
    shell("input", "tap", (x1 + x2) // 2, (y1 + y2) // 2)
    time.sleep(.4)


def back():
    shell("input", "keyevent", "KEYCODE_BACK")
    time.sleep(.45)


def field(node, name):
    return node.get("text") == name or node.get("content-desc") == name


def exact(root, name):
    return next((n for n in root.iter("node") if field(n, name)), None)


def extent(root):
    spans = [pos(n) for n in root.iter("node") if len(pos(n)) == 4]
    return max(x[2] for x in spans), max(x[3] for x in spans)


def swipe(up=True, doc=None):
    width, height = extent(tree() if doc is None else doc)
    ys = (height * 4 // 5, height // 4) if up else (height // 4, height * 4 // 5)
    shell("input", "swipe", width // 2, ys[0], width // 2, ys[1], 420)
    time.sleep(.4)


def find(name, scroll=0):
    for attempt in range(abs(scroll) + 1):
        doc = tree()
        node = exact(doc, name)
        if node is not None:
            return node
        if attempt < abs(scroll):
            swipe(scroll > 0, doc)
    raise AssertionError("UI item missing: " + name)


def assert_view(name, evidence):
    result = tree(evidence)
    if exact(result, name) is None:
        raise AssertionError("Unexpected screen: " + name)
    screen(evidence)


def edit_node():
    return next(n for n in tree().iter("node") if n.get("class") == "android.widget.EditText")


def switch_node(label, scroll=0):
    row = find(label, scroll)
    result = tree()
    hit = exact(result, label)
    parents = {child: parent for parent in result.iter() for child in parent}
    current = hit
    while current is not None:
        selected = next((n for n in current.iter("node") if n.get("checkable") == "true"), None)
        if selected is not None:
            return selected
        current = parents.get(current)
    if row.get("checkable") == "true":
        return row
    raise AssertionError("Switch semantics absent: " + label)


def replace_value(node, text):
    tap(node)
    shell("input", "keycombination", "113", "29")
    shell("input", "text", text)
    back()


def entry(name):
    try:
        node = find(name, 7)
    except AssertionError:
        node = find(name, -7)
    tap(node)
    return pos(node)


def scene_ready(pid, seconds=170):
    until = time.monotonic() + seconds
    while time.monotonic() < until:
        logs = adb("logcat", "-d", "--pid=" + pid, "-s", "SelfUseNative:I")
        if "角色已载入：Ani".encode() in logs:
            return
        time.sleep(2)
    raise AssertionError("No Ani Unity load callback")


def gear(doc):
    _, height = extent(doc)
    candidates = [n for n in doc.iter("node") if n.get("clickable") == "true"
                  and n.get("package") == APP and len(pos(n)) == 4]
    possible = []
    for node in candidates:
        x1, y1, x2, y2 = pos(node)
        if y1 < height * .20 and y2 < height * .32 and 35 < x2-x1 < 150 and 35 < y2-y1 < 150:
            possible.append(node)
    if not possible:
        raise AssertionError("Conversation settings affordance not found")
    tap(min(possible, key=lambda n: pos(n)[0]))


def start(route=None):
    shell("am", "force-stop", APP)
    args = ["am", "start", "-W", "-n", ACTIVITY]
    if route:
        args.extend(("--es", "screen", route))
    output = shell(*args, timeout=90)
    with (OUT / "start-activity.txt").open("a", encoding="utf-8") as log:
        log.write(output + "\n")
    until = time.monotonic() + 16
    while time.monotonic() < until:
        pids = shell("pidof", APP, required=False).split()
        if pids:
            return pids[0]
        time.sleep(.5)
    raise AssertionError("Activity process missing: " + output.replace("\n", " ")[:300])


def setting_values():
    return {
        "size": shell("wm", "size"),
        "density": shell("wm", "density"),
        "accelerometer_rotation": shell("settings", "get", "system", "accelerometer_rotation"),
        "user_rotation": shell("settings", "get", "system", "user_rotation"),
    }


def restore(original):
    for param in ("size", "density"):
        override = re.search(r"Override .*?: ([^\s]+)", original[param])
        shell("wm", param, override.group(1) if override else "reset")
    for param in ("accelerometer_rotation", "user_rotation"):
        if original[param] == "null":
            shell("settings", "delete", "system", param)
        else:
            shell("settings", "put", "system", param, original[param])


def step(name, action):
    try:
        action()
        checks[name] = {"passed": True}
        print(name, "PASS", flush=True)
    except Exception as error:
        checks[name] = {"passed": False, "error": str(error)}
        print(name, "FAIL", str(error), flush=True)
        try:
            tree(name + "-failure")
            screen(name + "-failure")
        except Exception:
            pass


def persona():
    before = entry("角色提示词")
    assert_view("阿妮 · 角色设定", "persona-initial")
    editor = edit_node()
    if "阿妮" not in editor.get("text", ""):
        raise AssertionError("Default prompt is missing")
    replace_value(editor, "QA_persona_697464")
    tap(find("保存", 6))
    find("设置")
    settings = tree("persona-return-settings")
    after = exact(settings, "角色提示词")
    center = lambda bounds: (bounds[1] + bounds[3]) // 2
    delta = abs(center(before) - center(pos(after))) if after is not None else None
    restored = delta is not None and delta < max(65, extent(settings)[1] // 11)
    checks["persona_return_position"] = {
        "passed": restored, "before": before, "after": pos(after) if after is not None else None,
        "vertical_change_pixels": delta,
    }
    if after is not None:
        screen("persona-return-settings")
        tap(after)
    else:
        entry("角色提示词")
    if edit_node().get("text") != "QA_persona_697464":
        raise AssertionError("Saved prompt was not displayed verbatim")
    assert_view("阿妮 · 角色设定", "persona-persisted")
    tap(find("恢复默认", 6))
    tap(find("保存", 6))
    find("设置")


def model_api():
    entry("聊天模型 API")
    assert_view("自有聊天 API", "llm-open")
    replace_value(find("llm-key", 4), SYNTHETIC_KEY)
    key = find("llm-key", -4)
    if key.get("password") != "true" or SYNTHETIC_KEY in key.get("text", ""):
        raise AssertionError("Key is not masked")
    screen("llm-key-masked")
    mode = find("default", 3)
    tap(mode)
    tap(find("deepseek"))
    assert_view("自有聊天 API", "llm-protocol")
    toggle = switch_node("流式回复", 6)
    initial = toggle.get("checked")
    tap(toggle)
    if switch_node("流式回复").get("checked") == initial:
        raise AssertionError("Stream checkbox did not toggle")
    screen("llm-stream-switch")
    tap(find("取消", 14))
    find("设置")


def voice():
    entry("语音 TTS / STT API")
    assert_view("自有语音 API", "voice-open")
    enabled = switch_node("启用 TTS API")
    initial = enabled.get("checked")
    tap(enabled)
    if switch_node("启用 TTS API").get("checked") == initial:
        raise AssertionError("TTS checkbox did not toggle")
    tap(find("语音协议"))
    tap(find("阿妮 A · 百炼 CosyVoice"))
    find("tts-key", 4)
    if find("tts-key").get("password") != "true":
        raise AssertionError("Voice key is not masked")
    assert_view("自有语音 API", "voice-cosyvoice")
    tap(find("取消", 14))


def memory():
    entry("手机功能与本机资料")
    tap(find("本机记忆与日记"))
    tap(find("记忆条目"))
    assert_view("Ani · 记忆", "memory-list")
    tap(find("关闭", 8))


def diary(name):
    tap(find("打开日记"))
    assert_view("阿妮", name)


def conversation():
    start()
    time.sleep(1)
    return tree()


def main():
    OUT.mkdir(parents=True)
    metadata = json.loads((ROOT / "build/validation-latest.json").read_text())
    apk = Path(metadata["apk"])
    assert metadata["package"] == APP and metadata["version_code"] == 697464 and metadata["debuggable"]
    assert hashlib.sha256(apk.read_bytes()).hexdigest() == metadata["sha256"]
    if shell("pm", "path", APP, required=False):
        raise AssertionError("Existing validation install; refusing to overwrite")
    original = setting_values()
    try:
        if b"Success" not in adb("install", "--no-incremental", apk, timeout=240):
            raise AssertionError("Unable to install independent validation package")
        pid = start()
        scene_ready(pid)
        only = set(sys.argv[1:])
        if not only or "landscape_diary" in only:
            step("landscape_diary", lambda: diary("diary-landscape"))
            back()
        callbacks = {"persona_edit": persona, "chat_api": model_api,
                     "voice_settings": voice, "local_memory": memory}
        if not only or only.intersection(callbacks):
            step("settings_via_chat", lambda: gear(tree()))
        for name, action in callbacks.items():
            if not only or name in only:
                step(name, action)
        def camera():
            scene_ready(start())
            doc = tree()
            field_node = next(n for n in doc.iter("node") if n.get("class") == "android.widget.EditText")
            _, _, end, bottom = pos(field_node)
            candidate = min((n for n in doc.iter("node") if n.get("clickable") == "true"
                             and len(pos(n)) == 4 and end <= pos(n)[0] < end + 100
                             and abs(bottom - pos(n)[3]) < 85), key=lambda n: pos(n)[0])
            tap(candidate)
            assert_view("摄像头暂不可用", "camera-unavailable")
        if not only or "camera" in only:
            step("camera", camera)
        def narrow():
            shell("settings", "put", "system", "accelerometer_rotation", 0)
            shell("settings", "put", "system", "user_rotation", 0)
            shell("wm", "size", "900x1600")
            shell("wm", "density", 390)
            scene_ready(start())
            w, h = extent(tree())
            if w >= h:
                raise AssertionError("Emulator did not enter portrait")
            diary("diary-narrow")
            back()
            gear(tree())
            entry("角色提示词")
            assert_view("阿妮 · 角色设定", "persona-narrow")
            back()
        if not only or "portrait_diary" in only:
            step("portrait_diary", narrow)
    finally:
        if shell("pm", "path", APP, required=False):
            adb("uninstall", APP, required=False)
        restore(original)
        result = {"apk_sha256": metadata["sha256"], "display_before": original,
                  "display_after": setting_values(), "checks": checks, "frame_sizes": frame_sizes,
                  "qa_uid_removed": not shell("pm", "path", APP, required=False)}
        (OUT / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(OUT, flush=True)
    if not all(value["passed"] for value in checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
