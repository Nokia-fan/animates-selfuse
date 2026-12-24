"""Exercise the isolated friends APK. The user and ordinary trial UIDs are never targeted."""
import hashlib,json,re,subprocess,sys,time,zipfile
from pathlib import Path
from build_friend import ROOT,TOOLS,PACKAGE,CHECKS,digest
serial=sys.argv[1]
pkg=PACKAGE+".validation"
apk=ROOT/"work/download_tmp/friend-qa-697469.apk"
out=ROOT/"work/android_ani_trial/evidence/friends-697469"
out.mkdir(exist_ok=True)
def adb(*args,timeout=140):
    r=subprocess.run([TOOLS/"sdk/platform-tools/adb.exe","-s",serial,*args],timeout=timeout,capture_output=True,check=True)
    return r.stdout.decode("utf8","replace")
def launch():
    adb("shell","am","start","-n",pkg+"/local.animates.originalui.OriginalUiActivity","--es","screen","settings")
    time.sleep(4)
    adb("shell","am","force-stop",pkg)
    time.sleep(1)
def phases(action):
    result=adb("shell","am","instrument","-w","-e","action",action,pkg+"/"+CHECKS,timeout=190)
    fields=dict(re.findall(r"INSTRUMENTATION_RESULT: (\w+)=([\w.]+)",result))
    return fields
if adb("shell","pm","list","packages",pkg).strip(): raise RuntimeError("Validation package already installed")
data={"qa_sha256":digest(apk),"checks":{}}
with zipfile.ZipFile(apk) as z:
    data["seed_digest"]=hashlib.sha256(z.read("assets/selfuse/friend-api.json")).hexdigest()
    data["product_dex"]=[hashlib.sha256(z.read(name)).hexdigest() for name in ("classes.dex","classes2.dex","classes3.dex","classes4.dex")]
try:
    msg=adb("install","--no-incremental","--streaming",str(apk),timeout=300)
    if "Success" not in msg: raise RuntimeError("Cannot install isolated QA: "+msg[:250])
    apk.unlink()
    launch()
    for action in ("defaults","chat","voice","edit","edited"):
        if action=="edited":
            adb("shell","am","force-stop",pkg)
            launch()
        result=phases(action)
        if result.get("passed")!="true":
            time.sleep(1)
            result=phases(action)
        data["checks"][action]=result
        print(action,result,flush=True)
finally:
    if adb("shell","pm","list","packages",pkg).strip(): adb("uninstall",pkg)
    data["validation_removed"]=not adb("shell","pm","list","packages",pkg).strip()
    (out/"device.json").write_text(json.dumps(data,indent=2),"utf8")
assert all(v.get("passed")=="true" for v in data["checks"].values()) and len(data["checks"])==5
