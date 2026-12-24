"""Exercise actual native diary geometry with fictional entries on the QA profile."""
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
import time

import check_trial_diary_697465 as diary

ui = diary.ui
VERSION = 697466
OUT = ui.ROOT / "evidence" / datetime.now().strftime("ui-697466-geometry-%Y%m%d-%H%M%S")
LANDSCAPE_DPI = 240
CASES = {
    "love": "今天那句温柔的话，我还记着。",
    "shy": "那句夸奖，我还记着呢。",
    "wow": "那段最难的旋律，终于弹顺了！",
    "cry": "今天听见那句话，突然有点想哭。",
    "rage": "下次别一个人扛着，我会生气的。",
}
LONG = ("今天把那段最难的旋律从头到尾练顺了，最开心的是我终于也能听见自己一点点变好了。"
        "我把练习分成 Warm-up、慢速练习和完整演奏三个阶段，并给自己留了一小段休息。"
        "明天想把最后十六小节也清楚地弹出来，再用 Recording Log 记下每一次进步。"
        "其实不急，我愿意多给自己一次机会，把这个开心的晚上好好记住。")
SHORT = "我记住了。"
titles = {}
viewport_dp = {}


def screen_case(orientation, name, mood=None, title=None, frames=0):
    if mood is not None:
        diary.DISPLAY_TITLES[mood] = title
        diary.seed(mood)
    diary.start_diary()
    tag = f"{orientation}-{name}"
    page = diary.save_view(tag)
    diary.require_text(page, "阿妮")
    if title is not None:
        thought = [node for node in page.iter("node") if "此刻的想法" in node.get("text", "")]
        if not thought:
            raise AssertionError("Missing native thought attribution")
        width, height = ui.frame_sizes[tag]
        marker_y = min(ui.pos(node)[1] for node in thought)
        candidates = [node for node in page.iter("node")
                      if node.get("text", "").strip().startswith(title[: min(12, len(title))])
                      and len(ui.pos(node)) == 4 and ui.pos(node)[1] < marker_y]
        if not candidates:
            raise AssertionError("Thought text was not found above the native attribution")
        bubble = min(candidates, key=lambda n: ui.pos(n)[1])
        titles[tag] = {
            "text": bubble.get("text"), "text_bounds": ui.pos(bubble),
            "attribution_bounds": ui.pos(thought[0]), "width": width, "height": height
        }
    elif "此刻的想法" in diary.texts(page):
        raise AssertionError("An empty diary showed a thought bubble")
    if frames:
        started = time.monotonic()
        captured = 0
        while time.monotonic() - started < frames:
            ui.screen(f"{tag}-frame-{captured:02d}")
            captured += 1
            time.sleep(.16)
        if captured < 4:
            raise AssertionError("Not enough frame samples for the animated sticker")


def long_case(orientation, name="long"):
    if len(LONG) < 100:
        raise AssertionError("Long fixture is too short")
    screen_case(orientation, name, "shy", LONG, frames=6 if orientation == "narrow" else 0)
    today = str(datetime.now(diary.ZONE).day)
    ui.tap(ui.find(today, 4))
    opened = diary.save_view(orientation + "-long-detail")
    diary.require_text(opened, LONG)
    ui.tap(ui.find("关闭"))


def reset_fixture():
    diary.transfer_to_host()
    with diary.closing(diary.sqlite3.connect(diary.DB_LOCAL)) as db:
        db.execute("DELETE FROM personal_entries WHERE id LIKE 'qa-%'")
        db.commit()
        db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    diary.transfer_to_device()


def checks_for(orientation):
    ui.step(orientation + "_empty", lambda: screen_case(orientation, "empty"))
    selected = {m: CASES[m] for m in ("love", "wow")} if "--stickers-only" in sys.argv else CASES
    for mood, title in selected.items():
        ui.step(orientation + "_" + mood, lambda m=mood, t=title: screen_case(
            orientation, m, m, t, frames=6 if m in ("love","shy","wow","cry") else 0))
    if "--stickers-only" in sys.argv:
        return
    ui.step(orientation + "_short", lambda: screen_case(orientation, "short", "wow", SHORT))
    ui.step(orientation + "_long", lambda: long_case(orientation))


def dimensions(orientation, size, dpi):
    ui.shell("settings", "put", "system", "accelerometer_rotation", 0)
    ui.shell("settings", "put", "system", "user_rotation", 0)
    ui.shell("wm", "size", size)
    ui.shell("wm", "density", dpi)
    configured = re.search(r"\bw(\d+)dp\b", ui.shell("am", "get-config", required=False))
    viewport_dp[orientation] = {"width": int(configured.group(1)) if configured else None, "dpi": dpi}


def install(apk, expected):
    if "--stage-apk" not in sys.argv:
        return diary.command("install", apk, timeout=600, required=False)
    path = f"/data/local/tmp/ani-697466-{expected[:12]}.apk"
    try:
        if not ui.shell("sha256sum", path, required=False).startswith(expected):
            diary.command("push", "-Z", apk, path, timeout=300)
        if not ui.shell("sha256sum", path).startswith(expected):
            raise RuntimeError("Staged APK hash mismatch")
        return diary.command("shell", "pm", "install", path, timeout=600)
    finally:
        ui.shell("rm", "-f", path, required=False)


def main():
    OUT.mkdir(parents=True)
    ui.OUT = diary.OUT = OUT
    diary.DB_LOCAL = OUT / "_disposable.sqlite"
    record = Path(sys.argv[sys.argv.index("--build-record") + 1]) if "--build-record" in sys.argv else ui.ROOT / "build/validation-latest.json"
    metadata = json.loads(record.read_text(encoding="utf-8"))
    if metadata["version_code"] != VERSION or metadata["package"] != ui.APP or not metadata["debuggable"]:
        raise RuntimeError("Only the signed 697466 validation profile is permitted")
    apk = Path(metadata["apk"])
    with apk.open("rb") as raw:
        calculated = hashlib.file_digest(raw, "sha256").hexdigest()
    if calculated != metadata["sha256"]:
        raise RuntimeError("Validation APK hash differs from its build result")
    if ui.shell("pm", "path", ui.APP, required=False):
        raise RuntimeError("Existing validation profile cannot be overwritten")
    initial = ui.setting_values()
    display_changed = False
    try:
        outcome = install(apk, calculated)
        (OUT / "install.txt").write_bytes(outcome)
        if b"Success" not in outcome:
            raise RuntimeError("Could not install the disposable validation APK: " + outcome.decode("utf8", "replace"))
        diary.valid_package = True
        display_changed = True
        dimensions("landscape", "1600x900", LANDSCAPE_DPI)
        checks_for("landscape")
        dimensions("portrait", "900x1600", 390)
        reset_fixture()
        checks_for("portrait")
        if "--stickers-only" in sys.argv:
            return
        dimensions("narrow", "684x1280", 360)
        reset_fixture()
        ui.step("narrow_empty", lambda: screen_case("narrow", "empty"))
        ui.step("narrow_wow_short", lambda: screen_case("narrow", "wow-short", "wow", SHORT))
        ui.step("narrow_shy_long", lambda: long_case("narrow", "shy-long"))
    finally:
        if diary.valid_package:
            diary.command("uninstall", ui.APP, required=False)
        for suffix in ("", "-wal", "-shm"):
            diary.DB_LOCAL.with_name(diary.DB_LOCAL.name + suffix).unlink(missing_ok=True)
        if display_changed:
            ui.restore(initial)
        output = {
            "apk_hash": calculated, "before": initial, "restored": ui.setting_values(),
            "validation_uninstalled": not ui.shell("pm", "path", ui.APP, required=False),
            "checks": ui.checks, "frames": ui.frame_sizes, "titles": titles, "viewport_dp": viewport_dp
        }
        (OUT / "results.json").write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
        print(OUT, flush=True)
    if not all(check["passed"] for check in ui.checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
