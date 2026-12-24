"""Smoke-test the signed release via the launcher without editing device data."""
from pathlib import Path
import json,re,subprocess,sys,time
from build_friend import ROOT,TOOLS,PACKAGE,digest
adb=[str(TOOLS/"sdk/platform-tools/adb.exe"),"-s",sys.argv[1]]
apk=ROOT/"outputs/Ani-Friends-697469/阿妮朋友版.apk"
ev=ROOT/"work/android_ani_trial/evidence/friends-697469"
def call(*args,timeout=180):
    return subprocess.check_output([*adb,*args],timeout=timeout).decode("utf8","replace").strip()
existing=bool(call("shell","pm","list","packages",PACKAGE))
assert "Success" in call("install","-r","--streaming","--no-incremental",str(apk))
installed=call("shell","pm","path",PACKAGE).removeprefix("package:")
fingerprint=digest(apk)
assert installed.startswith("/data/app/") and call("shell","sha256sum",installed).split()[0]==fingerprint
call("shell","am","force-stop",PACKAGE)
call("shell","am","start","-n",PACKAGE+"/local.animates.originalui.OriginalUiActivity")
theme=scene=False
for _ in range(50):
    time.sleep(1)
    p=subprocess.run([*adb,"shell","pidof",PACKAGE],capture_output=True)
    if p.returncode!=0: continue
    pid=p.stdout.decode().split()[0]
    log=call("logcat","-d","--pid",pid,"OriginalUiProbe:I","SelfUseNative:I","*:S")
    theme="Original screen/theme loaded" in log
    scene="角色已载入：Ani" in log
    if theme and scene: break
result={"release_sha256":fingerprint,"verified_installed_apk":True,"cold_launcher":True,
        "existing_friends_uid_at_install":existing,"original_theme_loaded":theme,"ani_scene_loaded":scene}
(ev/"install.json").write_text(json.dumps(result,indent=2),"utf8")
print(result)
assert scene and theme
