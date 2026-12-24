"""Check diary bubbles, stickers and local CRUD in the disposable Android profile."""
from contextlib import closing
from datetime import datetime, time, timedelta, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import time as wall_time
from xml.etree import ElementTree as ET
import check_trial_ui_697464 as ui

VERSION = 697465
DB = "databases/selfuse_chat.db"
ZONE = timezone(timedelta(hours=8))
MOODS = ("love", "shy", "wow", "cry", "rage")
FOREIGN = "QA-Other-Private-Entry"
DISPLAY_TITLES = {
    "shy": "那句夸奖，我还记着呢。",
    "wow": "那段最难的旋律，终于弹顺了！",
    "legacy-unknown": "一条没有标心情的日记",
    "": "没有填写心情的一天",
}
OUT = ui.ROOT / "evidence" / datetime.now().strftime("ui-697465-diary-%Y%m%d-%H%M%S")
ui.OUT = OUT
DB_LOCAL = OUT / "_disposable.sqlite"
valid_package = False


def command(*args, data=None, required=True, timeout=50):
    run = subprocess.run([str(ui.ADB), "-s", "emulator-5554", *map(str, args)],
                         capture_output=True, input=data, timeout=timeout)
    if required and run.returncode:
        raise RuntimeError(f"ADB failure for {args[:3]}")
    return run.stdout


def fresh_tree(name=None):
    for _ in range(4):
        path = f"/data/local/tmp/ani-diary-{wall_time.time_ns()}.xml"
        status = ui.shell("uiautomator", "dump", path, required=False)
        raw = command("exec-out", "cat", path, required=False)
        ui.shell("rm", "-f", path, required=False)
        try:
            doc = ET.fromstring(raw)
            if name is not None:
                (OUT / (name + ".xml")).write_bytes(raw)
            return doc
        except ET.ParseError:
            wall_time.sleep(.7)
    raise RuntimeError("Cannot read a fresh Android hierarchy: " + status[:120])


ui.tree = fresh_tree


def qa_shell(*args, required=True):
    if not valid_package:
        raise RuntimeError("Validation profile guard is not active")
    return command("shell", "run-as", ui.APP, *args, required=required)


def transfer_to_host():
    ui.shell("am", "force-stop", ui.APP)
    for suffix in ("", "-wal", "-shm"):
        p = DB_LOCAL.with_name(DB_LOCAL.name + suffix)
        if p.exists():
            p.unlink()
        raw = command("exec-out", "run-as", ui.APP, "cat", DB + suffix, required=not suffix)
        if raw:
            p.write_bytes(raw)
    with closing(sqlite3.connect(DB_LOCAL)) as d:
        if d.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise RuntimeError("Cannot read isolated diary SQLite DB")
        if not d.execute("SELECT 1 FROM sqlite_master WHERE name='personal_entries'").fetchone():
            raise RuntimeError("Diary schema missing")


def transfer_to_device():
    if not valid_package:
        raise RuntimeError("Validation profile guard is not active")
    # Android is stopped and this is the newly installed disposable UID.
    staging = "/data/local/tmp/ani-697465-synthetic.sqlite"
    command("push", DB_LOCAL, staging)
    try:
        ui.shell("chmod", "644", staging)
        qa_shell("rm", "-f", DB + "-wal", DB + "-shm", DB + "-journal")
        qa_shell("cp", staging, DB)
        raw = command("exec-out", "run-as", ui.APP, "cat", DB)
        if hashlib.sha256(raw).digest() != hashlib.sha256(DB_LOCAL.read_bytes()).digest():
            raise RuntimeError("Fixture database bytes did not survive synchronous copy")
    finally:
        ui.shell("rm", "-f", staging)


def seed(primary, include_old=False, backfill=False):
    transfer_to_host()
    now = datetime.now(ZONE)
    today, yesterday = now.date(), (now - timedelta(days=1)).date()
    row_time = int(datetime.combine(today, time(12), ZONE).timestamp() * 1000)
    older_time = int(datetime.combine(yesterday, time(12), ZONE).timestamp() * 1000)
    base_time = int(now.timestamp() * 1000)
    title = DISPLAY_TITLES.get(primary, f"QA-{primary}-Newest-Title")
    body = f"QA-{primary or 'empty'}-Newest-Body"
    primary_day = yesterday if backfill else today
    rows = [("qa-primary", "Ani", title, body, primary, str(primary_day), row_time + 2000, base_time)]
    if include_old:
        rows.extend((
            ("qa-same-date", "Ani", "QA-Same-Day-Older", "QA-Same-Day-Body", "shy",
                str(today), row_time + 1000, base_time + 20_000),
            ("qa-old-date", "Ani", "QA-Yesterday-Entry", "QA-Yesterday-Readable", "love",
                str(yesterday), older_time, base_time + 60_000),
            ("qa-other", "OtherRole", FOREIGN, "QA foreign body", "rage",
                str(today), row_time + 10_000, base_time + 90_000),
        ))
    with closing(sqlite3.connect(DB_LOCAL)) as d:
        d.execute("DELETE FROM personal_entries WHERE id LIKE 'qa-%'")
        d.executemany("INSERT INTO personal_entries(id,character,kind,title,body,mood,day,created_ms,updated_ms) "
                      "VALUES(?,?,'diary',?,?,?,?,?,?)", rows)
        d.commit()
        if d.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()[0] != 0:
            raise RuntimeError("Unable to checkpoint the synthetic database")
    transfer_to_device()
    return title, body, yesterday


def texts(doc):
    return " ".join(n.get("text", "") + " " + n.get("content-desc", "") for n in doc.iter("node"))


def save_view(name):
    doc = ui.tree(name)
    ui.screen(name)
    if FOREIGN in texts(doc):
        raise AssertionError("Another role's data is visible")
    return doc


def start_diary():
    ui.start()
    for i in range(5):
        doc = ui.tree()
        button = ui.exact(doc, "打开日记")
        if button is not None:
            ui.tap(button)
            return
        wall_time.sleep(1)
    raise AssertionError("Diary entry button is unavailable")


def require_text(doc, value):
    if value not in texts(doc):
        raise AssertionError("Missing expected UI text: " + value)


def empty_diary():
    start_diary()
    doc = save_view("empty")
    require_text(doc, "阿妮")
    if "QA-" in texts(doc) or "此刻的想法" in texts(doc):
        raise AssertionError("Unexpected fictional data on the clean profile")


def mood(mood_name, multiple=False, backfill=False, evidence=None):
    title, body, yesterday = seed(mood_name, multiple, backfill)
    start_diary()
    name = evidence or (mood_name or "empty-mood") + ("-backfill-header" if backfill else "-header")
    doc = save_view(name)
    require_text(doc, title)
    require_text(doc, "此刻的想法")
    _, height = ui.extent(doc)
    if not any(title in n.get("text", "") and len(ui.pos(n)) == 4 and ui.pos(n)[1] < height * .48 for n in doc.iter("node")):
        raise AssertionError("Expected newest diary title in the header bubble")
    return yesterday


def open_existing_yesterday(yesterday):
    label = str(yesterday.day)
    ui.tap(ui.find(label))
    doc = save_view("yesterday-selected")
    require_text(doc, "QA-Yesterday-Entry")
    if "QA-Yesterday-Readable" not in texts(doc):
        ui.tap(ui.find("QA-Yesterday-Entry", 4))
        doc = save_view("entry-readable")
    require_text(doc, "QA-Yesterday-Readable")
    ui.tap(ui.find("关闭"))
    require_text(save_view("header-after-reading"), "QA-rage-Newest-Title")


def manage_list(current_title):
    if ui.exact(ui.tree(), "日记与未读") is None:
        if ui.exact(ui.tree(), "更多选项") is None:
            start_diary()
        ui.tap(ui.find("更多选项"))
        ui.tap(ui.find("关于"))
        ui.tap(ui.find("本机管理", 4))
    ui.tap(ui.find("日记与未读", 4))
    doc = save_view("management-list")
    if "QA-Yesterday-Entry" not in texts(doc) or current_title not in texts(doc):
        raise AssertionError("Existing diary entries unavailable in local management")


def select_manage(fragment):
    doc = ui.tree()
    for node in doc.iter("node"):
        if fragment in node.get("text", ""):
            ui.tap(node)
            return
    raise AssertionError("Management entry is missing: " + fragment)


def return_to_diary(expected, name):
    pid = ui.shell("pidof", ui.APP)
    for _ in range(5):
        doc = ui.tree()
        if ui.exact(doc, "更多选项") is not None and expected in texts(doc):
            if ui.shell("pidof", ui.APP) != pid:
                raise AssertionError("The app restarted while returning from the settings page")
            require_text(save_view(name), expected)
            return
        ui.back()
    raise AssertionError("Diary header did not refresh when returning within the same Activity")


def edit():
    manage_list("QA-rage-Newest-Title")
    select_manage("QA-rage-Newest-Title")
    doc = ui.tree()
    title = next((n for n in doc.iter("node") if n.get("class") == "android.widget.EditText"), None)
    if title is None:
        raise AssertionError("The existing entry cannot be edited")
    ui.replace_value(title, "QA-rage-Edited-Title")
    ui.tap(ui.find("保存", 7))
    return_to_diary("QA-rage-Edited-Title", "after-edit-same-process")
    start_diary()
    require_text(save_view("after-edit"), "QA-rage-Edited-Title")


def delete():
    manage_list("QA-rage-Edited-Title")
    select_manage("QA-rage-Edited-Title")
    ui.tap(ui.find("删除本条", 5))
    ui.tap(ui.find("删除", 5))
    start_diary()
    doc = save_view("after-delete")
    if "QA-rage-Edited-Title" in texts(doc):
        raise AssertionError("Deleted diary entry still appears")
    require_text(doc, "QA-Same-Day-Older")


def validate_db():
    transfer_to_host()
    with closing(sqlite3.connect(DB_LOCAL)) as d:
        primary = d.execute("SELECT title, deleted, revision FROM personal_entries WHERE id='qa-primary'").fetchone()
        foreign = d.execute("SELECT character, title, deleted FROM personal_entries WHERE id='qa-other'").fetchone()
        read = d.execute("SELECT read_ms FROM personal_entries WHERE id='qa-old-date'").fetchone()
    if primary is None or primary[0] != "QA-rage-Edited-Title" or primary[1] != 1 or primary[2] < 3:
        raise AssertionError("No durable edit and deletion revision")
    if foreign != ("OtherRole", FOREIGN, 0):
        raise AssertionError("Other role's private entry was modified")
    if read is None or read[0] <= 0:
        raise AssertionError("Opened existing diary was not marked read")


def capture_cry():
    mood("cry")
    start = wall_time.monotonic()
    count = 0
    while wall_time.monotonic() - start < 5:
        ui.screen(f"cry-continuous-{count:02d}")
        count += 1
        wall_time.sleep(.14)
    if count < 4:
        raise AssertionError("Incomplete CRY sampling window")


def portrait_examples():
    ui.shell("settings", "put", "system", "accelerometer_rotation", 0)
    ui.shell("settings", "put", "system", "user_rotation", 0)
    ui.shell("wm", "size", "900x1600")
    ui.shell("wm", "density", 390)
    for name in ("shy", "wow"):
        def check(mood_name=name):
            mood(mood_name, evidence=mood_name + "-portrait")
            dims = ui.frame_sizes[mood_name + "-portrait"]
            if dims != (900, 1600):
                raise AssertionError("Portrait evidence is not the requested 900x1600")
        ui.step("portrait_"+name, check)


def main():
    global valid_package
    OUT.mkdir(parents=True)
    index = ui.ROOT / "build/validation-latest.json"
    meta = json.loads(index.read_text(encoding="utf-8"))
    if meta["version_code"] != VERSION or meta["package"] != ui.APP or not meta["debuggable"]:
        raise RuntimeError("Expected current signed 697465 validation APK")
    apk = Path(meta["apk"])
    with apk.open("rb") as verify:
        calculated = hashlib.file_digest(verify, "sha256").hexdigest()
    if calculated != meta["sha256"]:
        raise RuntimeError("APK hash does not match build record")
    if ui.shell("pm", "path", ui.APP, required=False):
        raise RuntimeError("Existing validation install; refusing to overwrite")
    original = ui.setting_values()
    try:
        if "--stage-apk" in sys.argv:
            staging = f"/data/local/tmp/ani-diary-apk-{meta['sha256'][:14]}.apk"
            remote = ui.shell("sha256sum", staging, required=False)
            try:
                if not remote.startswith(meta["sha256"]):
                    command("push", "-Z", apk, staging, timeout=300)
                    remote = ui.shell("sha256sum", staging)
                if not remote.startswith(meta["sha256"]):
                    raise RuntimeError("Staged APK checksum differs")
                installed = command("shell", "pm", "install", staging, timeout=180)
            finally:
                ui.shell("rm", "-f", staging, required=False)
        else:
            installed = command("install", apk, timeout=180)
        if b"Success" not in installed:
            raise RuntimeError("Validation installation failed")
        valid_package = True
        ui.step("empty", empty_diary)
        if "--portrait-examples" not in sys.argv:
            for value in MOODS[:3]:
                ui.step(value, lambda mood_name=value: mood(mood_name))
            ui.step("cry_continuous_capture", capture_cry)
            ui.step("backfill_created_newest", lambda: mood("wow", True, True))
            ui.step("unknown_mood_keeps_bubble", lambda: mood("legacy-unknown"))
            ui.step("empty_mood_keeps_bubble", lambda: mood(""))
            holder = {}
            def combined():
                holder["yesterday"] = mood("rage", True)
            ui.step("rage_and_latest", combined)
            calendar_day = holder.get("yesterday", datetime.now(ZONE).date() - timedelta(days=1))
            ui.step("calendar_open_and_read", lambda: open_existing_yesterday(calendar_day))
            ui.step("edit_existing", edit)
            ui.step("delete_existing", delete)
            ui.step("durable_role_isolation_and_read_flag", validate_db)
        portrait_examples()
    finally:
        if valid_package:
            command("uninstall", ui.APP, required=False)
        for suffix in ("", "-wal", "-shm"):
            local = DB_LOCAL.with_name(DB_LOCAL.name + suffix)
            if local.exists():
                local.unlink()
        ui.restore(original)
        (OUT / "results.json").write_text(json.dumps({"apk_sha256": meta["sha256"],
            "qa_uid_removed": not ui.shell("pm", "path", ui.APP, required=False), "display_before": original,
            "display_after": ui.setting_values(), "checks": ui.checks, "frame_sizes": ui.frame_sizes},
            ensure_ascii=False, indent=2), encoding="utf-8")
        print(OUT, flush=True)
    if not all(value["passed"] for value in ui.checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
