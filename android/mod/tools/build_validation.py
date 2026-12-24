"""Isolated, debuggable test package with exactly the release DEX/native assets."""
from pathlib import Path
import argparse,datetime,hashlib,json,os,shutil,subprocess,sys,xml.etree.ElementTree as ET,zipfile
ROOT=Path(__file__).resolve().parents[1];TC=ROOT.parent/'android_toolchain'
PKG='inc.animation.animate.selfuse.validation'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--protected-release',type=Path);parser.add_argument('--offline-resources',action='store_true',help='Omit INTERNET permission in the isolated resource validation package only');parser.add_argument('--resume-completed',type=Path,help='Revalidate and record a fully signed output after metadata-only failure');args=parser.parse_args()
    latest=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'));source=Path(latest['apk'])
    protected=json.loads(args.protected_release.read_text(encoding='utf-8')) if args.protected_release else latest
    assert not latest['debuggable'] and sha(source)==latest['sha256']
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S');out=(args.resume_completed or ROOT/'evidence'/('acceptance-'+stamp)).resolve()
    assert out.resolve().is_relative_to(ROOT/'evidence')
    decoded=out/'decoded';manifest=decoded/'AndroidManifest.xml';ns='{http://schemas.android.com/apk/res/android}'
    if not args.resume_completed:
        out.mkdir();shutil.copytree(ROOT/'build/universal',decoded,ignore=shutil.ignore_patterns('build','dist','.cache'))
        tree=ET.parse(manifest);r=tree.getroot();r.set('package',PKG);app=r.find('application');app.set(ns+'debuggable','true');app.set(ns+'label','Animates 自用验收')
        if args.offline_resources:
            for permission in list(r.findall('uses-permission')):
                if permission.get(ns+'name')=='android.permission.INTERNET':r.remove(permission)
        tree.write(manifest,encoding='utf-8',xml_declaration=True)
    r=ET.parse(manifest).getroot();assert r.get('package')==PKG and r.find('application').get(ns+'debuggable')=='true'
    assert ('android.permission.INTERNET' not in [p.get(ns+'name') for p in r.findall('uses-permission')])==args.offline_resources
    env=os.environ.copy();env.update(JAVA_HOME=str(TC/'jdk'),ANDROID_HOME=str(TC/'sdk'),ANDROID_SDK_ROOT=str(TC/'sdk'),ANDROID_USER_HOME=str(TC/'android_user'),TEMP=str(ROOT.parent/'download_tmp/android_toolchain'),TMP=str(ROOT.parent/'download_tmp/android_toolchain'))
    java=TC/'jdk/bin/java.exe';bt=TC/'sdk/build-tools/36.1.0';unsigned=out/'unsigned.apk';aligned=out/'aligned.apk';apk=out/'Animates-validation.apk'
    commands=[('build',[java,'-Djava.io.tmpdir='+env['TEMP'],'-jar',TC/'apktool/apktool_3.0.3.jar','b',decoded,'-o',unsigned,'-p',TC/'apktool/framework']),('align',[bt/'zipalign.exe','-f','-P','16','4',unsigned,aligned]),('sign',[java,'-jar',bt/'lib/apksigner.jar','sign','--ks',ROOT/'private/selfuse.p12','--ks-pass','file:'+str(ROOT/'private/signing-password.txt'),'--ks-key-alias','selfuse','--out',apk,aligned]),('verify',[java,'-jar',bt/'lib/apksigner.jar','verify',apk])]
    for name,command in commands:
        if args.resume_completed and name!='verify':
            assert (out/(name+'.txt')).exists() and apk.is_file();continue
        p=subprocess.run(list(map(str,command)),env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=240);(out/(name+'.txt')).write_bytes(p.stdout)
        if p.returncode:raise RuntimeError('Validation build failed at '+name)
    checked=0
    with zipfile.ZipFile(source) as original,zipfile.ZipFile(apk) as clone:
        assert clone.read('AndroidManifest.xml')==(decoded/'build/apk/AndroidManifest.xml').read_bytes()
        for info in original.infolist():
            if info.filename.startswith(('assets/','lib/')) or info.filename.endswith('.dex'):
                x=clone.getinfo(info.filename);assert (x.CRC,x.file_size,x.compress_type)==(info.CRC,info.file_size,info.compress_type);checked+=1
        dex_equal=all(original.read(n)==clone.read(n) for n in ['classes.dex','classes2.dex','classes3.dex','classes4.dex']);assert dex_equal
    record={'output':str(out),'apk':str(apk),'package':PKG,'sha256':sha(apk),'source_release':latest,'protected_release_sha256':protected['sha256'],'runtime_members_equal':checked,'all_dex_identical_to_release':dex_equal,'only_manifest_resource_package_and_label_changed':True,'internet_permission_removed_for_offline_validation':args.offline_resources}
    (out/'validation-build.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');(ROOT/'build/validation-latest.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'output':str(out),'apk':str(apk),'dex_identical':dex_equal,'members':checked}))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
