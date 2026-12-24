"""Reproducible, G-drive-only self-use universal APK builder. Never edits baselines."""
from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess, zipfile, xml.etree.ElementTree as ET, secrets, datetime, sys

ROOT=Path(__file__).resolve().parents[1]
PROJECT=ROOT.parents[1]
TC=PROJECT/'work/android_toolchain'
BUILD=ROOT/'build'
PACKAGE='inc.animation.animate.selfuse'
VERSION_CODE='697411'
VERSION_NAME='1.7.2-selfuse.11'
ANDROID='{http://schemas.android.com/apk/res/android}'
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return h.hexdigest()
def run(args):
    p=subprocess.run([str(a) for a in args],env=ENV,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    print(p.stdout.decode('utf-8',errors='replace'),flush=True)
    if p.returncode: raise RuntimeError(f'Tool failed ({p.returncode}): {Path(str(args[0])).name}')
def apktool(*args):run([JAVA,f'-Djava.io.tmpdir={ENV["TEMP"]}','-jar',TC/'apktool/apktool_3.0.3.jar',*args,'-p',TC/'apktool/framework'])
def copy_member(z,info,dest):
    rel=Path(info.filename)
    if rel.is_absolute() or '..' in rel.parts: raise ValueError('Unsafe ZIP path')
    target=dest/rel
    data=z.read(info)
    if target.exists():
        if target.read_bytes()!=data: raise ValueError('Conflicting asset: '+str(rel))
    else:target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
def prepare():
    manifest=json.loads((ROOT/'baseline/manifest.json').read_text(encoding='utf-8-sig'))
    rows=manifest if isinstance(manifest,list) else manifest['files']
    for row in rows:
        name=row.get('name',row.get('file'))
        if sha(ROOT/'baseline'/name).lower()!=row['sha256'].lower():raise ValueError('Baseline hash mismatch: '+name)
    base=BUILD/'decoded-base';density=BUILD/'decoded-density'
    if not (base/'AndroidManifest.xml').is_file():apktool('d','-s','-f',ROOT/'baseline/inc.animation.animate.apk','-o',base)
    if not (density/'AndroidManifest.xml').is_file():apktool('d','-s','-f',ROOT/'baseline/config.mdpi.apk','-o',density)
    merged=BUILD/'universal'
    # Only this generated directory can be recreated, never the source/baseline.
    if merged.resolve().parent!=BUILD.resolve() or BUILD.resolve().parent!=ROOT.resolve():raise ValueError('Generated output escaped workspace')
    if merged.exists():shutil.rmtree(merged)
    shutil.copytree(base,merged)
    for path in (density/'res').rglob('*'):
        if not path.is_file() or path.name=='public.xml':continue
        dst=merged/'res'/path.relative_to(density/'res')
        if dst.exists() and dst.read_bytes()!=path.read_bytes():raise ValueError('Density resource conflict: '+str(dst))
        dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dst)
    public=merged/'res/values/public.xml';tree=ET.parse(public);r=tree.getroot()
    ids={x.attrib['id']:x for x in r};names={(x.attrib['type'],x.attrib['name']):x.attrib['id'] for x in r}
    for item in ET.parse(density/'res/values/public.xml').getroot():
        key=(item.attrib['type'],item.attrib['name']);rid=item.attrib['id']
        if rid in ids:
            if (ids[rid].attrib['type'],ids[rid].attrib['name'])!=key:raise ValueError('Resource ID collision')
        elif key in names:raise ValueError('Resource name collision')
        else:r.append(item);ids[rid]=item;names[key]=rid
    tree.write(public,encoding='utf-8',xml_declaration=True)
    stored=[]
    for apk,prefix in [('config.arm64_v8a.apk','lib/'),('models.apk','assets/')]:
        with zipfile.ZipFile(ROOT/'baseline'/apk) as z:
            for member in z.infolist():
                if not member.is_dir() and member.filename.startswith(prefix):
                    copy_member(z,member,merged)
                    if member.compress_type==zipfile.ZIP_STORED:stored.append(member.filename)
    # Native inference uses AssetManager file descriptors/mmap. Preserve split
    # storage contracts; recompressing the .model files silently breaks that.
    with (merged/'apktool.yml').open('a',encoding='utf-8') as y:
        for name in stored:y.write('- '+name+'\n')
    add_character_resources(merged)
    for path in (ROOT/'assets').rglob('*'):
        if not path.is_file():continue
        target=merged/'assets'/path.relative_to(ROOT/'assets')
        if target.exists():raise ValueError('Self-use asset conflicts with original: '+str(path))
        target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,target)
    # Retain only runtime metadata. Self-use startup never registers vendor
    # providers, billing, social login, analytics or push entry points.
    original=ET.parse(base/'AndroidManifest.xml').getroot()
    ET.register_namespace('android',ANDROID[1:-1])
    m=ET.Element('manifest',{'package':PACKAGE,ANDROID+'versionCode':VERSION_CODE,ANDROID+'versionName':VERSION_NAME})
    ET.SubElement(m,'uses-sdk',{ANDROID+'minSdkVersion':'30',ANDROID+'targetSdkVersion':'36'})
    for perm in ['INTERNET','ACCESS_NETWORK_STATE','MODIFY_AUDIO_SETTINGS','WAKE_LOCK','RECORD_AUDIO','POST_NOTIFICATIONS','FOREGROUND_SERVICE','FOREGROUND_SERVICE_MEDIA_PROJECTION','RECEIVE_BOOT_COMPLETED']:
        ET.SubElement(m,'uses-permission',{ANDROID+'name':'android.permission.'+perm})
    ET.SubElement(m,'uses-feature',{ANDROID+'glEsVersion':'0x30000',ANDROID+'required':'true'})
    a=ET.SubElement(m,'application',{ANDROID+'name':'local.animates.selfuse.SelfUseApplication',ANDROID+'label':'Animates 自用预览',ANDROID+'icon':'@mipmap/ic_launcher',ANDROID+'theme':'@android:style/Theme.Material.NoActionBar',ANDROID+'allowBackup':'false',ANDROID+'extractNativeLibs':'true',ANDROID+'largeHeap':'true',ANDROID+'debuggable':'true',ANDROID+'networkSecurityConfig':'@xml/selfuse_network_security'})
    for meta in original.find('application').findall('meta-data'):
        if meta.get(ANDROID+'name','').startswith('unity.'):a.append(meta)
    activity=ET.SubElement(a,'activity',{ANDROID+'name':'local.animates.selfuse.SelfUseActivity',ANDROID+'exported':'true',ANDROID+'launchMode':'singleTask',ANDROID+'hardwareAccelerated':'true',ANDROID+'configChanges':'orientation|screenSize|keyboardHidden|screenLayout|uiMode|density|smallestScreenSize|navigation|keyboard|fontScale|locale'})
    activity.set(ANDROID+'supportsPictureInPicture','true')
    ET.SubElement(a,'service',{ANDROID+'name':'local.animates.selfuse.ScreenCaptureService',ANDROID+'exported':'false',ANDROID+'foregroundServiceType':'mediaProjection'})
    ET.SubElement(a,'service',{ANDROID+'name':'local.animates.selfuse.PersonalJobService',ANDROID+'exported':'true',ANDROID+'permission':'android.permission.BIND_JOB_SERVICE'})
    f=ET.SubElement(activity,'intent-filter');ET.SubElement(f,'action',{ANDROID+'name':'android.intent.action.MAIN'});ET.SubElement(f,'category',{ANDROID+'name':'android.intent.category.LAUNCHER'})
    ET.SubElement(a,'activity',{ANDROID+'name':'local.animates.selfuse.RecoveryActivity',ANDROID+'exported':'false',ANDROID+'process':':recovery',ANDROID+'excludeFromRecents':'true',ANDROID+'theme':'@android:style/Theme.Material.NoActionBar'})
    ET.ElementTree(m).write(merged/'AndroidManifest.xml',encoding='utf-8',xml_declaration=True)
    (merged/'res/xml/selfuse_network_security.xml').write_text('''<?xml version="1.0" encoding="utf-8"?><network-security-config><base-config cleartextTrafficPermitted="false"/><domain-config cleartextTrafficPermitted="true"><domain>localhost</domain><domain>127.0.0.1</domain></domain-config></network-security-config>''',encoding='utf-8')
    return merged
def character_manifest():
    pointer=json.loads((BUILD/'character-resources.json').read_text(encoding='utf-8'))
    path=Path(pointer['manifest'])
    if not path.resolve().is_relative_to(ROOT/'evidence'):raise ValueError('Resource manifest outside evidence')
    return json.loads(path.read_text(encoding='utf-8'))
def add_character_resources(merged):
    resource=character_manifest();catalog=merged/'assets/aa/catalog.bin'
    if sha(catalog)!=resource['original_catalog_sha256']:raise ValueError('Unexpected baseline catalog')
    patch=Path(resource['patched_catalog'])
    if sha(patch)!=resource['patched_catalog_sha256']:raise ValueError('Patched catalog changed')
    if resource['missing_external_references']:raise ValueError('Missing bundle dependencies')
    shutil.copy2(patch,catalog)
    # A local catalog must not be replaced by the original remote-only catalog.
    settings=merged/'assets/aa/settings.json';data=json.loads(settings.read_text(encoding='utf-8'))
    data['m_DisableCatalogUpdateOnStart']=True
    settings.write_text(json.dumps(data,separators=(',',':')),encoding='utf-8')
    (merged/'assets/aa/catalog.hash').write_text(hashlib.md5(catalog.read_bytes()).hexdigest(),encoding='ascii')
    for row in resource['downloads']:
        src=Path(row['file'])
        if src.drive.upper()!='G:' or sha(src)!=row['sha256'] or not all(a['platform']==13 for a in row['assets']):raise ValueError('Unverified Android resource')
        dest=merged/'assets/aa/Android'/src.name
        if dest.exists():raise ValueError('Supplemental resource collision')
        shutil.copy2(src,dest)
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--prepare-only',action='store_true');parser.add_argument('--release',action='store_true');parser.add_argument('--reuse-prepared',action='store_true');parser.add_argument('--sign-only',action='store_true');args=parser.parse_args()
    merged=BUILD/'universal' if args.reuse_prepared or args.sign_only else prepare()
    prepared_manifest=ET.parse(merged/'AndroidManifest.xml').getroot()
    if prepared_manifest.get(ANDROID+'versionCode')!=VERSION_CODE or prepared_manifest.get(ANDROID+'versionName')!=VERSION_NAME:raise ValueError('Prepared APK version differs; rebuild required')
    if args.reuse_prepared or args.sign_only:
        for row in manifest_data()['files']:
            if sha(ROOT/'baseline'/row['file'])!=row['sha256']:raise ValueError('Baseline hash changed')
    if args.prepare_only:return
    jar=TC/'sdk/platforms/android-36/android.jar'
    if not jar.is_file():raise RuntimeError('SDK API36 not installed')
    classes=BUILD/'java-classes'
    if classes.resolve().parent!=BUILD.resolve():raise ValueError('Generated classes escaped build directory')
    if classes.exists():shutil.rmtree(classes)
    classes.mkdir()
    sources=sorted((ROOT/'src').rglob('*.java'))
    source_snapshot={str(p.relative_to(ROOT)):sha(p) for p in sources}
    asset_snapshot={str(p.relative_to(ROOT)):sha(p) for p in (ROOT/'assets').rglob('*') if p.is_file()}
    bt=TC/'sdk/build-tools/36.1.0'
    if not bt.is_dir():bt=PROJECT/'apk-reverse/toolchain/android-15'
    unsigned=BUILD/'selfuse-unsigned.apk';aligned=BUILD/'selfuse-aligned.apk'
    if not args.sign_only:
        run([TC/'jdk/bin/javac.exe','-J-Duser.language=en','-encoding','UTF-8','--release','11','-classpath',jar,'-d',classes,*sources])
        dex=BUILD/'dex';dex.mkdir(exist_ok=True)
        run([JAVA,f'-Djava.io.tmpdir={ENV["TEMP"]}','-cp',bt/'lib/d8.jar','com.android.tools.r8.D8','--min-api','30','--lib',jar,'--output',dex,*sorted(classes.rglob('*.class'))])
        shutil.copy2(dex/'classes.dex',merged/'classes4.dex')
        t=ET.parse(merged/'AndroidManifest.xml');t.getroot().find('application').set(ANDROID+'debuggable','false' if args.release else 'true');t.write(merged/'AndroidManifest.xml',encoding='utf-8',xml_declaration=True)
        apktool('b',merged,'-o',unsigned)
        run([bt/'zipalign.exe','-f','-P','16','4',unsigned,aligned])
        (BUILD/'prepared-apk.json').write_text(json.dumps({'aligned_sha256':sha(aligned),'debuggable':not args.release,'sources':{str(p.relative_to(ROOT)):sha(p) for p in sources}},indent=2),encoding='utf-8')
    else:
        is_debug=ET.parse(merged/'AndroidManifest.xml').getroot().find('application').get(ANDROID+'debuggable')=='true'
        if is_debug==args.release:raise ValueError('Sign-only mode does not match prepared manifest')
        prepared=json.loads((BUILD/'prepared-apk.json').read_text(encoding='utf-8'))
        if prepared['aligned_sha256']!=sha(aligned) or prepared['debuggable']!=is_debug or prepared['sources']!={str(p.relative_to(ROOT)):sha(p) for p in sources}:raise ValueError('Prepared APK/source mismatch; rebuild required')
    private=ROOT/'private';private.mkdir(exist_ok=True)
    passwordfile=private/'signing-password.txt';keystore=private/'selfuse.p12'
    if not passwordfile.exists():passwordfile.write_text(secrets.token_urlsafe(32),encoding='ascii')
    if not keystore.exists():run([TC/'jdk/bin/keytool.exe','-genkeypair','-keystore',keystore,'-storetype','PKCS12','-storepass:file',passwordfile,'-keypass:file',passwordfile,'-alias','selfuse','-keyalg','RSA','-keysize','3072','-validity','3650','-dname','CN=Animates Local Self Use'])
    out=ROOT/'outputs'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S');out.mkdir(parents=True)
    signed=out/('Animates-selfuse-release.apk' if args.release else 'Animates-selfuse-debug.apk')
    run([JAVA,'-jar',bt/'lib/apksigner.jar','sign','--ks',keystore,'--ks-pass','file:'+str(passwordfile),'--ks-key-alias','selfuse','--out',signed,aligned])
    run([JAVA,'-jar',bt/'lib/apksigner.jar','verify','--verbose',signed]);run([bt/'zipalign.exe','-c','-P','16','4',signed])
    fidelity={'verified_members':0,'stored_contracts':0,'intentional_catalog_changes':[],'added_android_bundles':[]}
    with zipfile.ZipFile(signed) as final:
        for apk in ['inc.animation.animate.apk','config.arm64_v8a.apk','models.apk']:
            with zipfile.ZipFile(ROOT/'baseline'/apk) as original:
                for info in original.infolist():
                    if info.is_dir() or not (info.filename.startswith(('assets/','lib/')) or info.filename in ('classes.dex','classes2.dex','classes3.dex')):continue
                    current=final.getinfo(info.filename)
                    if info.filename in ('assets/aa/catalog.bin','assets/aa/catalog.hash','assets/aa/settings.json'):
                        fidelity['intentional_catalog_changes'].append({'file':info.filename,'before_sha256':hashlib.sha256(original.read(info)).hexdigest(),'after_sha256':hashlib.sha256(final.read(info.filename)).hexdigest()})
                        continue
                    if (current.CRC,current.file_size)!=(info.CRC,info.file_size):raise ValueError('Runtime member fidelity failed: '+info.filename)
                    if info.compress_type==zipfile.ZIP_STORED:
                        if current.compress_type!=zipfile.ZIP_STORED:raise ValueError('Runtime storage contract changed: '+info.filename)
                        fidelity['stored_contracts']+=1
                    fidelity['verified_members']+=1
        resource=character_manifest()
        for row in resource['downloads']:
            name='assets/aa/Android/'+Path(row['file']).name
            if hashlib.sha256(final.read(name)).hexdigest()!=row['sha256']:raise ValueError('Packaged supplemental bundle mismatch')
            fidelity['added_android_bundles'].append({'file':name,'sha256':row['sha256'],'bytes':row['bytes']})
        assert final.read('assets/aa/catalog.bin')==Path(resource['patched_catalog']).read_bytes()
        assert json.loads(final.read('assets/aa/settings.json'))['m_DisableCatalogUpdateOnStart'] is True
        for name,h in asset_snapshot.items():
            if hashlib.sha256(final.read(name.replace('\\','/'))).hexdigest()!=h:raise ValueError('Self-use asset mismatch: '+name)
    if source_snapshot!={str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'src').rglob('*.java'))} or asset_snapshot!={str(p.relative_to(ROOT)):sha(p) for p in (ROOT/'assets').rglob('*') if p.is_file()}:raise ValueError('Source/assets changed during build; discard this intermediate APK and rebuild')
    record={'apk':str(signed),'sha256':sha(signed),'bytes':signed.stat().st_size,'package':PACKAGE,'version_code':int(VERSION_CODE),'version_name':VERSION_NAME,'debuggable':not args.release,'source_sha256':source_snapshot,'asset_sha256':asset_snapshot,'baseline':manifest_data(),'runtime_member_fidelity':fidelity,'build_tools':str(bt),'character_resources_manifest':str(BUILD/'character-resources.json')}
    (out/'build.json').write_text(json.dumps(record,indent=2,ensure_ascii=False),encoding='utf-8');(BUILD/'latest.json').write_text(json.dumps(record,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({k:record[k] for k in ['apk','sha256','bytes','package','debuggable']},ensure_ascii=False),flush=True)
def manifest_data():return json.loads((ROOT/'baseline/manifest.json').read_text(encoding='utf-8-sig'))
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
    if ROOT.drive.upper()!='G:':raise RuntimeError('All Android files must remain on G:')
    ENV=os.environ.copy();ENV.update({'JAVA_HOME':str(TC/'jdk'),'ANDROID_HOME':str(TC/'sdk'),'ANDROID_SDK_ROOT':str(TC/'sdk'),'ANDROID_USER_HOME':str(TC/'android_user'),'GRADLE_USER_HOME':str(TC/'gradle_user'),'TEMP':str(PROJECT/'work/download_tmp/android_toolchain'),'TMP':str(PROJECT/'work/download_tmp/android_toolchain')})
    Path(ENV['TEMP']).mkdir(parents=True,exist_ok=True)
    JAVA=TC/'jdk/bin/java.exe'
    main()
