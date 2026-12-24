"""Replay the original Ani diary header with fictional entries on the isolated UID."""
import hashlib
import json
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree as ET

import check_trial_diary_697466 as fixture

diary, ui = fixture.diary, fixture.ui
OUT = ui.ROOT / "evidence" / "native-diary-697467"
REF = ui.ROOT / "evidence" / "ui-697465-diary-20261125-102357"

def bounds(tree, text):
    return [ui.pos(n) for n in tree.iter("node") if n.get("text") == text]

def compare_short(orientation, mood):
    title = fixture.CASES[mood]
    fixture.screen_case(orientation, mood, mood, title)
    actual = ET.parse(OUT / f"{orientation}-{mood}.xml")
    baseline = ET.parse(REF / f"{mood}-{'header' if orientation == 'landscape' else 'portrait'}.xml")
    new = bounds(actual,title)
    old = bounds(baseline,title)
    assert old and new and any(max(abs(a-b) for a,b in zip(r,s))<=2 for r in new for s in old), (old,new)
    return {"actual_bounds":new[0], "reference_bounds":old[0]}

def main():
    meta = json.loads((ui.ROOT / "build/validation-latest.json").read_text(encoding="utf8"))
    assert meta["version_code"] == 697467 and meta["package"] == ui.APP and meta["debuggable"]
    apk = Path(meta["apk"])
    with apk.open("rb") as data:
        assert hashlib.file_digest(data,"sha256").hexdigest() == meta["sha256"]
    assert not ui.shell("pm","path",ui.APP,required=False)
    OUT.mkdir(exist_ok=True)
    initial = ui.setting_values()
    ui.OUT = diary.OUT = OUT
    diary.DB_LOCAL = OUT / "_disposable.sqlite"
    assert b"Success" in diary.command("install", apk, timeout=600)
    diary.valid_package = True
    observed={}
    try:
        for orientation,size,dpi in (("landscape","1600x900",240),("portrait","900x1600",390)):
            fixture.dimensions(orientation,size,dpi)
            if orientation=="portrait":
                fixture.reset_fixture()
            fixture.screen_case(orientation,"empty")
            for mood in ("shy","wow"):
                observed[f"{orientation}-{mood}"]=compare_short(orientation,mood)
        diary.DISPLAY_TITLES["shy"] = fixture.LONG
        diary.seed("shy")
        diary.start_diary()
        page=diary.save_view("portrait-long")
        diary.require_text(page,fixture.LONG)
        ui.tap(ui.find(str(datetime.now(diary.ZONE).day),4))
        diary.require_text(diary.save_view("portrait-long-detail"),fixture.LONG)
        observed["long_detail_chars"]=len(fixture.LONG)
    finally:
        diary.command("uninstall",ui.APP)
        ui.restore(initial)
        for suffix in ("","-wal","-shm"):
            diary.DB_LOCAL.with_name(diary.DB_LOCAL.name+suffix).unlink(missing_ok=True)
    assert ui.setting_values()==initial and not ui.shell("pm","path",ui.APP,required=False)
    (OUT/"ui-check.json").write_text(json.dumps({"qa_sha256":meta["sha256"],"short_title_comparisons":observed,
        "empty_hides_thought_both_sizes":True,"display_restored":True,"validation_uninstalled":True},ensure_ascii=False,indent=2),encoding="utf8")

if __name__=="__main__":
    main()
