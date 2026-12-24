"""Ship the friends APK with a credential-free owner handoff and plain-language usage notes."""
from pathlib import Path
import hashlib,json,re,subprocess,zipfile
from build_friend import ROOT,HERE,BUILD_TOOLS,JAVA,ASSET,PACKAGE,defaults,digest
folder=ROOT/"outputs/Ani-Friends-697469"
apk=folder/"阿妮朋友版.apk"
ev=ROOT/"work/android_ani_trial/evidence/friends-697469"
qa=json.loads((ev/"device.json").read_text("utf8"))
if not (qa["validation_removed"] and len(qa["checks"])==5 and all(v.get("passed")=="true" for v in qa["checks"].values())): raise ValueError("Validation UID still installed")
with zipfile.ZipFile(apk) as z:
    assert z.read(ASSET)==defaults()
    assert hashlib.sha256(z.read(ASSET)).hexdigest()==qa["seed_digest"]
    assert [hashlib.sha256(z.read(f)).hexdigest() for f in ("classes.dex","classes2.dex","classes3.dex","classes4.dex")]==qa["product_dex"]
    assert b"FriendChecks" not in z.read("classes5.dex")
    abis=sorted({n.split("/")[1] for n in z.namelist() if n.startswith("lib/")})
def tool(*cmd):
    return subprocess.run(cmd,capture_output=True,check=True).stdout.decode("utf8","replace")
tool(JAVA,"-jar",BUILD_TOOLS/"lib/apksigner.jar","verify",apk)
tool(BUILD_TOOLS/"zipalign.exe","-c","-P","16","4",apk)
details=tool(BUILD_TOOLS/"aapt2.exe","dump","badging",apk)
assert "name='"+PACKAGE+"'" in details and "versionCode='697469'" in details
assert "application-debuggable" not in details
xml=tool(BUILD_TOOLS/"aapt2.exe","dump","xmltree","--file","AndroidManifest.xml",apk)
assert "FriendChecks" not in xml and "FriendDefaults" in xml
for ref in ("@0x7f140009","@0x7f120106","@0x7f0e0000"):assert ref in xml
receipt={"package":PACKAGE,"sha256":digest(apk),"release_signed_aligned":True,"abis":abis,"debuggable":False,
    "api_seed_same_as_tested":True,"qa_hooks_in_release":False,"base_application_dex_same_as_tested":True}
(ev/"release.json").write_text(json.dumps(receipt,indent=2),"utf8")
install=json.loads((ev/"install.json").read_text("utf8"))
assert install["ani_scene_loaded"] and install["release_sha256"]==receipt["sha256"]
docs={n:ROOT/n for n in ["AGENTS.md","HANDOFF.md","CHANGELOG.md"]}
docs.update({"朋友使用说明.md":HERE/"使用说明.md","朋友版构建与验证.md":ROOT/"apk-reverse/MOBILE_ANI_FRIENDS_697469.md",
    "evidence/install.json":ev/"install.json","evidence/device.json":ev/"device.json","evidence/release.json":ev/"release.json"})
seeds=json.loads(defaults())
docs_zip=folder/"阿妮朋友版-文档.zip"
with zipfile.ZipFile(docs_zip,"w",zipfile.ZIP_DEFLATED) as z:
    for name,path in docs.items():
        data=path.read_bytes()
        assert all(k.encode() not in data for k in (seeds["chat"]["key"],seeds["ttsKey"],seeds["sttKey"]))
        z.writestr("docs/"+name,data)
with zipfile.ZipFile(docs_zip) as z:
    assert z.testzip() is None
    assert all(z.read("docs/"+n)==p.read_bytes() for n,p in docs.items())
(folder/"SHA256SUMS.txt").write_text("".join(digest(p)+"  "+p.name+"\n" for p in (apk,docs_zip)),"utf8")
print(json.dumps(receipt))
