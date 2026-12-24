"""Build an explicitly authorized Ani variant with embedded API defaults."""
from pathlib import Path
import argparse, hashlib, json, os, shutil, struct, subprocess, tempfile, zipfile
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TOOLS = ROOT / "work/android_toolchain"
BUILD_TOOLS = TOOLS / "sdk/build-tools/36.1.0"
SDK = TOOLS / "sdk/platforms/android-36/android.jar"
JAVA = TOOLS / "jdk/bin/java.exe"
BASE = ROOT / "work/android_ani_trial/outputs/20261125-121014-992471"
EXPECTED = "905d872afe823d6df00111e8a3e38de8958f9248b015dffaa71ae04c9320b468"
PACKAGE = "inc.animation.animate.selfuse.anifriends"
PERSONAL_PACKAGE = "inc.animation.animate.selfuse.anitrial"
PERSONAL_QA_PACKAGE = PERSONAL_PACKAGE + ".embedded.validation"
PERSONAL_QA_APK = ROOT / "work/download_tmp/ani-embedded-qa-697470.apk"
PERSONAL_APK = ROOT / "outputs/Ani-Android-Trial-Embedded-697470/Ani-Android-Trial-Embedded.apk"
ANDROID = "{http://schemas.android.com/apk/res/android}"
ET.register_namespace("android", ANDROID[1:-1])
ASSET = "assets/selfuse/friend-api.json"
FRIEND = "local.animates.friends."
CHECKS = FRIEND + "FriendChecks"

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()

def defaults():
    config=json.loads((ROOT/"work/bridge_config.json").read_text("utf-8-sig"))
    chat={"model":config["llm_model"],"base":config["llm_api_base"],"key":config["llm_api_key"],
          "protocol":"deepseek","mode":"off","stream":True}
    data={"chat":chat,"ttsKey":config["tts_api_key"],"sttKey":config.get("stt_api_key") or config["tts_api_key"]}
    if not all((chat["key"],data["ttsKey"],data["sttKey"])): raise ValueError("Missing a required API credential")
    return json.dumps(data,ensure_ascii=False).encode("utf8")

def manifest(tmp, package, validation, personal, base_dir, version):
    tree=ET.parse(base_dir/"decoded/AndroidManifest.xml")
    root=tree.getroot()
    root.set(ANDROID+"versionCode",str(version))
    version_name = "1.7.2-ani-trial."+str(version-697460) if personal else "1.7.2-friends.1"
    root.set(ANDROID+"versionName",version_name)
    app=root.find("application")
    app.set(ANDROID+"label","阿妮体验版" if personal else "阿妮朋友版")
    app.set(ANDROID+"debuggable","true" if validation else "false")
    ET.SubElement(app,"provider",{ANDROID+"name":FRIEND+"FriendDefaults",ANDROID+"authorities":package+".defaults",ANDROID+"exported":"false"})
    if validation: ET.SubElement(root,"instrumentation",{ANDROID+"name":CHECKS,ANDROID+"targetPackage":package})
    tree.write(tmp/"AndroidManifest.xml",encoding="utf-8",xml_declaration=True)
    subprocess.run([BUILD_TOOLS/"aapt2.exe","link","-I",SDK,"--manifest",tmp/"AndroidManifest.xml",
                    "--rename-manifest-package",package,"--no-auto-version","--auto-add-overlay","-o",tmp/"manifest.apk",base_dir/"decoded/build/resources.zip"],check=True)
    with zipfile.ZipFile(tmp/"manifest.apk") as z: return z.read("AndroidManifest.xml")

def compile_dex(tmp,validation,base_dir):
    classes=tmp/"classes"; classes.mkdir()
    cp=os.pathsep.join(map(str,[SDK,base_dir/"classes",base_dir/"compile-only-stubs.jar"]))
    sources=[HERE/"FriendDefaults.java"]
    if validation: sources.append(HERE/"FriendChecks.java")
    subprocess.run([TOOLS/"jdk/bin/javac.exe","-encoding","UTF-8","--release","11","-cp",cp,"-d",classes,*sources],check=True)
    subprocess.run([JAVA,"-Djava.io.tmpdir="+str(tmp),"-cp",BUILD_TOOLS/"lib/d8.jar","com.android.tools.r8.D8",
                    "--min-api","30","--lib",SDK,"--output",tmp,*classes.rglob("*.class")],check=True)
    return (tmp/"classes.dex").read_bytes()

def friend_resources(base, package):
    # Unity resolves named resources using the current application's package.
    # Each ResTable_package has a fixed-size UTF-16 name after the package ID.
    with zipfile.ZipFile(base) as src:
        data=bytearray(src.read("resources.arsc"))
    chunk, offset, length=struct.unpack_from("<HHI",data)
    assert chunk==2 and length==len(data)
    updated=0
    while offset<len(data):
        kind,header,size=struct.unpack_from("<HHI",data,offset)
        assert 8<=header<=size<=len(data)-offset
        if kind==0x0200 and struct.unpack_from("<I",data,offset+8)[0]==0x7f:
            start=offset+12
            old=data[start:start+256].decode("utf-16le").partition(chr(0))[0]
            assert old=="inc.animation.animate.selfuse.anitrial" and header>=268
            name=package.encode("utf-16le")
            assert len(name)<256
            data[start:start+256]=name.ljust(256,bytes(1))
            updated+=1
        offset+=size
    assert updated==1
    return bytes(data)

def aligned_member(z,name,compression):
    info=zipfile.ZipInfo(name)
    info.compress_type=compression
    if compression==zipfile.ZIP_STORED:
        alignment=16384 if name.startswith("lib/") and name.endswith(".so") else 4
        offset=z.fp.tell()+30+len(name.encode("utf8"))
        if offset%alignment:
            padding=(-offset-4)%alignment
            info.extra=struct.pack("<HH",0xffff,padding)+bytes(padding)
    return info

def build(validation, personal=False, base_build=None):
    base_dir, base, expected = BASE, BASE/"Ani-trial.apk", EXPECTED
    version = 697470 if personal else 697469
    if base_build is not None:
        build_info = json.loads(base_build.read_text("utf8"))
        if not personal or build_info["package"] != PERSONAL_PACKAGE or build_info["debuggable"] or build_info["version_code"] < 697471:
            raise ValueError("Expected a signed updated trial base for a personal package")
        base_dir = base_build.resolve().parent
        base = Path(build_info["apk"]).resolve()
        if base.parent != base_dir:
            raise ValueError("Use the build record beside the signed APK")
        expected, version = build_info["sha256"], build_info["version_code"]
    if digest(base)!=expected: raise ValueError("Base APK changed")
    allowed=defaults()
    if personal:
        package = PERSONAL_QA_PACKAGE if validation else PERSONAL_PACKAGE
        dest = (ROOT/f"work/download_tmp/ani-embedded-qa-{version}.apk" if validation
                else ROOT/f"outputs/Ani-Android-Trial-Embedded-{version}/Ani-Android-Trial-Embedded.apk")
    else:
        package = PACKAGE + (".validation" if validation else "")
        dest = ROOT / ("work/download_tmp/friend-qa-697469.apk" if validation else "outputs/Ani-Friends-697469/阿妮朋友版.apk")
    if dest.exists(): raise FileExistsError(dest)
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT/"work/download_tmp",prefix="friend-build-") as work:
        tmp=Path(work)
        additions={"AndroidManifest.xml":manifest(tmp,package,validation,personal,base_dir,version),"classes5.dex":compile_dex(tmp,validation,base_dir),
                   ASSET:allowed}
        if package != PERSONAL_PACKAGE:
            additions["resources.arsc"] = friend_resources(base,package)
        unsigned=tmp/"unsigned.apk"
        with zipfile.ZipFile(base) as src, zipfile.ZipFile(unsigned,"w") as z:
            for old in src.infolist():
                name=old.filename
                if name in additions or (name.startswith("META-INF/") and name.upper().endswith((".MF",".RSA",".SF",".DSA",".EC"))): continue
                with src.open(old) as inp,z.open(aligned_member(z,name,old.compress_type),"w") as out:
                    shutil.copyfileobj(inp,out,1<<20)
            for name,data in additions.items(): z.writestr(aligned_member(z,name,zipfile.ZIP_STORED),data)
        subprocess.run([BUILD_TOOLS/"zipalign.exe","-c","-P","16","4",unsigned],check=True)
        signing=ROOT/"work/android_mod/private"
        signer_jar=BUILD_TOOLS/"lib/apksigner.jar"
        subprocess.run([TOOLS/"jdk/bin/javac.exe","-encoding","UTF-8","-cp",signer_jar,"-d",tmp,HERE/"SignFriend.java"],check=True)
        pending=tmp/"signed.apk"
        subprocess.run([JAVA,"-Xmx800m","-cp",os.pathsep.join(map(str,[tmp,signer_jar])),"SignFriend",
                        unsigned,pending,signing/"selfuse.p12",signing/"signing-password.txt"],check=True)
        pending.rename(dest)
        subprocess.run([JAVA,"-jar",BUILD_TOOLS/"lib/apksigner.jar","verify",dest],check=True)
    with zipfile.ZipFile(dest) as apk, zipfile.ZipFile(base) as baseline:
        assert apk.read(ASSET)==allowed and apk.testzip() is None
        assert all(apk.getinfo(i.filename).CRC==i.CRC for i in baseline.infolist() if i.filename not in ("AndroidManifest.xml","resources.arsc") and not i.filename.startswith("META-INF/"))
    print(dest, digest(dest))
    return dest
if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validation", action="store_true")
    parser.add_argument("--personal", action="store_true", help="Build the private in-place Ani trial upgrade")
    parser.add_argument("--base-build", type=Path, help="Use the build.json beside the updated signed personal trial base")
    args = parser.parse_args()
    build(args.validation, personal=args.personal, base_build=args.base_build)

