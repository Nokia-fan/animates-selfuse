"""Package a signed trial and the handoff/acceptance documents after device verification."""
import hashlib
import json
from pathlib import Path
import shutil
import zipfile
import sys

TRIAL = Path(__file__).resolve().parents[1]
PROJECT = TRIAL.parents[1]
def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as stream:
        for part in iter(lambda:stream.read(1<<20),b""):
            h.update(part)
    return h.hexdigest()

def main():
    release=json.loads((TRIAL/"build/latest.json").read_text("utf8"))
    source=Path(release["apk"])
    assert sha(source)==release["sha256"] and not release["debuggable"]
    sys.path.insert(0,str(TRIAL/"friends"))
    import build_friend
    output=PROJECT/"outputs"/("Ani-Android-Trial-Embedded-"+str(release["version_code"]))
    output.mkdir(exist_ok=True)
    app=output/"Ani-Android-Trial-Embedded.apk"
    if not app.exists():
        build_friend.build(False,personal=True,base_build=source.parent/"build.json")
    with zipfile.ZipFile(app) as apk, zipfile.ZipFile(source) as base:
        if apk.read(build_friend.ASSET)!=build_friend.defaults() or "classes5.dex" not in apk.namelist():
            raise ValueError("Embedded defaults or initializer missing")
        for name in base.namelist():
            if name!="AndroidManifest.xml" and not name.startswith("META-INF/") and apk.read(name)!=base.read(name):
                raise ValueError("Personal APK differs from the selected trial base")
    entries={"docs/"+name:PROJECT/name for name in ("AGENTS.md","HANDOFF.md","CHANGELOG.md")}
    entries["docs/MOBILE_ANI_TRIAL_20261124.md"]=PROJECT/"apk-reverse/MOBILE_ANI_TRIAL_20261124.md"
    entries["docs/MOBILE_ANI_CONVERSATION_20261125.md"]=PROJECT/"apk-reverse/MOBILE_ANI_CONVERSATION_20261125.md"
    entries["docs/MOBILE_ANI_INTERFACE_697464.md"]=PROJECT/"apk-reverse/MOBILE_ANI_INTERFACE_697464.md"
    entries["docs/MOBILE_ANI_DIARY_MOOD_697465.md"]=PROJECT/"apk-reverse/MOBILE_ANI_DIARY_MOOD_697465.md"
    entries["docs/MOBILE_ANI_DIARY_LAYOUT_697466.md"]=PROJECT/"apk-reverse/MOBILE_ANI_DIARY_LAYOUT_697466.md"
    entries["docs/MOBILE_ANI_NATIVE_DIARY_697467.md"]=PROJECT/"apk-reverse/MOBILE_ANI_NATIVE_DIARY_697467.md"
    entries["docs/MOBILE_ANI_TABLET_REFERENCE_697468.md"]=PROJECT/"apk-reverse/MOBILE_ANI_TABLET_REFERENCE_697468.md"
    entries["docs/USAGE.md"]=TRIAL/"USAGE.md"
    entries["docs/MOBILE_ANI_BAILIAN_COMPARISON_20261203.md"]=PROJECT/"apk-reverse/MOBILE_ANI_BAILIAN_COMPARISON_20261203.md"
    for name in ("prompt-comparison-pass1.json","prompt-comparison.json"):
        entries["docs/evidence/"+name]=TRIAL/"evidence"/name
    media=[]
    for arg in sys.argv[1:]:
        path=Path(arg).resolve()
        assert path.is_relative_to(TRIAL/"evidence"),path
        if path.name=="typed-reply.wav":
            target=output/"阿妮-打字回复实录.wav"
            shutil.copyfile(path,target)
            assert sha(target)==sha(path)
            media.append(target)
        else:
            label=path.name if path.parent==TRIAL/"evidence" else path.parent.name+"-"+path.name
            entries["docs/evidence/"+label]=path
    docs=output/"Ani-Android-Trial-Embedded-docs.zip"
    with zipfile.ZipFile(docs,"w",zipfile.ZIP_DEFLATED) as bundle:
        for name,path in entries.items():
            bundle.write(path,name)
    with zipfile.ZipFile(docs) as bundle:
        assert bundle.testzip() is None
        for name,path in entries.items():
            assert bundle.read(name)==path.read_bytes()
    (output/"SHA256SUMS.txt").write_text("".join(sha(f)+"  "+f.name+"\n" for f in [app,docs,*media]),"utf8")
    print(output)
if __name__=="__main__":
    main()
