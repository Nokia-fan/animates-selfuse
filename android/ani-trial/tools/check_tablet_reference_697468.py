"""Compare the diary on a tablet-sized viewport using a fictional short thought."""
import hashlib
import json
import sys
from pathlib import Path
import check_trial_diary_697466 as fixture

def replay(record):
    ui, diary = fixture.ui, fixture.diary
    meta=json.loads(record.read_text(encoding="utf8"))
    version=meta["version_code"]
    assert version in (697467,697468) and meta["debuggable"] and meta["package"]==ui.APP
    apk=Path(meta["apk"])
    with apk.open("rb") as stream:
        assert hashlib.file_digest(stream,"sha256").hexdigest()==meta["sha256"]
    out=ui.ROOT/"evidence"/("tablet-reference-"+str(version)+"-final")
    out.mkdir(exist_ok=True)
    ui.OUT=diary.OUT=out
    diary.DB_LOCAL=out/"_disposable.sqlite"
    assert not ui.shell("pm","path",ui.APP,required=False)
    initial=ui.setting_values()
    # The guest can draw Compose before am start -W acknowledges Unity.
    # start_diary polls for the actual diary button in a fresh accessibility tree.
    def launch_conversation():
        ui.shell("am","start","-n",ui.ACTIVITY)
    ui.start = launch_conversation
    try:
        assert b"Success" in diary.command("install",apk,timeout=600)
        diary.valid_package=True
        fixture.dimensions("tablet","1067x1536",204)
        if version==697468:
            import time
            start=ui.APP+"/local.animates.originalui.OriginalUiActivity"
            diary.command("shell","am","start","-n",start)
            for index in range(8):
                ui.screen("cold-start-"+str(index))
                time.sleep(0.5)
        fixture.screen_case("tablet","empty")
        fixture.screen_case("tablet","thought","","有点小委屈")
        if version==697468:
            fixture.long_case("tablet")
            fixture.dimensions("phone","900x1600",390)
            fixture.screen_case("phone","shy","shy",fixture.CASES["shy"])
    finally:
        if diary.valid_package: diary.command("uninstall",ui.APP)
        ui.restore(initial)
        for suffix in ("","-wal","-shm"):
            diary.DB_LOCAL.with_name(diary.DB_LOCAL.name+suffix).unlink(missing_ok=True)
    assert initial==ui.setting_values() and not ui.shell("pm","path",ui.APP,required=False)
    (out/"ui.json").write_text(json.dumps({"validation_sha256":meta["sha256"],"titles":fixture.titles,
        "restored":True,"validation_uninstalled":True},ensure_ascii=False,indent=2),encoding="utf8")

if __name__=="__main__":
    replay(Path(sys.argv[1]))
