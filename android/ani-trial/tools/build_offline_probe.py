"""Independent original UI probes, with optional verified Android Unity payload."""
from pathlib import Path
import argparse,datetime,hashlib,json,os,shutil,struct,subprocess,sys,xml.etree.ElementTree as ET,zipfile
from urllib.parse import urlsplit, urlunsplit
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1];MOD=PROJECT/'work/android_mod';TC=PROJECT/'work/android_toolchain';PKG='inc.animation.animate.selfuse.anitrial'
TRIAL_BUNDLES=('ani_', '979ebaa5a17ed2834a47fa1373510580_', 'defaultlocalgroup_')
ANI_ENTRY_BUNDLES=(
    'assets/aa/Android/ani_assets_all_b0223f5ef1feb05d5f918db24d0eaafb_728097e8.bundle',
    'assets/aa/Android/ani_scenes_all_6d23306d69466a07197c325f6b5acaa6_0d3e0806.bundle',
)
VERSION_CODE=697516
VERSION_NAME='1.7.2-ani-trial.56'
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1048576),b''):h.update(block)
    return h.hexdigest()

def definitions(data):
    assert data[:4]==b'dex\n'
    word=lambda off:struct.unpack_from('<I',data,off)[0]
    string_offsets=[word(word(60)+i*4) for i in range(word(56))]
    strings=[]
    for off in string_offsets:
        while data[off]&128:off+=1
        off+=1;strings.append(data[off:data.index(b'\0',off)].decode('utf-8',errors='replace'))
    types=[strings[word(word(68)+i*4)] for i in range(word(64))]
    return {types[word(word(100)+i*32)] for i in range(word(96))}

def desktop_ani_voice():
    config=json.loads((PROJECT/'work/bridge_config.json').read_text(encoding='utf-8-sig'))
    voice=config['tts_voice_profiles']['ani']['default']
    endpoint=urlsplit(config['tts_api_base'])
    if config['tts_provider']!='bailian' or endpoint.scheme!='https' or not endpoint.hostname or endpoint.username or endpoint.password:
        raise ValueError('Desktop Ani requires a supported CosyVoice service')
    if not voice['model'].startswith('cosyvoice-') or not voice['voice'] or voice.get('instruction') or voice.get('volume') is not None:
        raise ValueError('Desktop Ani voice parameters need review')
    profile={'base':urlunsplit(('wss',endpoint.netloc,'/api-ws/v1/inference','','')),
             'model':voice['model'],'voice':voice['voice'],'pitch':float(voice.get('pitch',1)),'rate':float(voice.get('rate',1))}
    reference=PROJECT/'work/voice_samples/ani-timbre-1124/selected-base.json'
    selected=json.loads(reference.read_text(encoding='utf-8'))
    registration=selected['registration']
    if any(profile[name]!=registration[name] for name in ('model','voice')) or any(profile[name]!=selected[name] for name in ('pitch','rate')):
        raise ValueError('The offline sample does not match the current Windows Ani voice')
    check=selected['comparisons']['check']
    sample=reference.parent/check['candidate']
    if sha(sample)!=check['source_sha256'][1]:raise ValueError('Windows Ani offline sample changed')
    return profile,sample
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--speech',action='store_true');parser.add_argument('--client',action='store_true');parser.add_argument('--native',action='store_true');parser.add_argument('--validation', action='store_true');parser.add_argument('--compact-decoded',action='store_true');args=parser.parse_args();args.native=True;args.client=True;network=True
    package=PKG+'.validation' if args.validation else PKG
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f');out=ROOT/'outputs'/stamp;out.mkdir(parents=True);decoded=out/'decoded';decoded.mkdir();classes=out/'classes';classes.mkdir();stubs=out/'stubs';stubs.mkdir();dex=out/'dex';dex.mkdir();original=MOD/'build/universal'
    if args.compact_decoded:
        if os.name!='nt' or not args.validation:parser.error('Compressed decoded staging is available for Windows validation builds')
        subprocess.run(['compact.exe','/c','/i','/q','/s:'+str(decoded)],check=True,capture_output=True)
    shutil.copytree(original/'res',decoded/'res');shutil.copy2(original/'apktool.yml',decoded/'apktool.yml')
    source=json.loads((MOD/'build/latest.json').read_text(encoding='utf-8'));assert source['version_code']==697411
    payload=[]
    if args.native:assert sha(Path(source['apk']))==source['sha256'],'protected source APK drift'
    with zipfile.ZipFile(source['apk']) as apk:
        for name in ['classes.dex','classes2.dex','classes3.dex']:(decoded/name).write_bytes(apk.read(name))
        for info in apk.infolist():
            if info.filename.startswith('assets/aa/Android/') and info.filename.endswith('.bundle'):
                bundle=Path(info.filename).name
                if not bundle.startswith(TRIAL_BUNDLES):continue
            if not info.is_dir() and (info.filename.startswith('assets/licenses/') or args.native and info.filename.startswith(('assets/','lib/'))):
                path=decoded/info.filename;path.parent.mkdir(parents=True,exist_ok=True)
                with apk.open(info) as stream,path.open('wb') as target:shutil.copyfileobj(stream,target,1024*1024)
                if args.native:payload.append({'path':info.filename,'bytes':path.stat().st_size,'sha256':sha(path)})
    with (decoded/'apktool.yml').open('a', encoding='utf-8') as config:
        for asset in ('assets/selfuse/ambient.wav',*ANI_ENTRY_BUNDLES):
            config.write(f'\n- {asset}')
        config.write('\n')
    wardrobe=decoded/'assets/selfuse/wardrobe.json'
    wardrobe_data=json.loads(wardrobe.read_text(encoding='utf-8'))
    wardrobe_data['roles']={'Ani':wardrobe_data['roles']['Ani']}
    wardrobe.write_text(json.dumps(wardrobe_data,ensure_ascii=False,indent=2),encoding='utf-8')
    manifest='''<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="inc.animation.animate.selfuse.validation" android:versionCode="697412" android:versionName="1.7.2-original-ui-offline"><uses-sdk android:minSdkVersion="30" android:targetSdkVersion="36"/><application android:name="local.animates.originalui.OriginalUiApplication" android:label="Animates Original UI Offline" android:icon="@mipmap/ic_launcher" android:theme="@style/Theme.Animate" android:debuggable="false" android:allowBackup="false"><activity android:name="local.animates.originalui.OriginalUiActivity" android:exported="true" android:screenOrientation="portrait"><intent-filter><action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/></intent-filter></activity></application></manifest>'''
    manifest=manifest.replace('697412','697414').replace('1.7.2-original-ui-offline','1.7.2-original-ui-settings-probe')
    if network:
        manifest=manifest.replace('<application','<uses-permission android:name="android.permission.INTERNET"/><uses-permission android:name="android.permission.MODIFY_AUDIO_SETTINGS"/><application',1).replace('697414','697415')
        manifest=manifest.replace('<application','<application android:networkSecurityConfig="@xml/selfuse_network_security"',1)
        legal=decoded/'assets/licenses';legal.mkdir(parents=True,exist_ok=True)
        shutil.copy2(ROOT/'dependencies/Java-WebSocket-LICENSE.txt',legal/'selfuse-java-websocket.txt')
        with zipfile.ZipFile(ROOT/'dependencies/slf4j-api-2.0.13.jar') as z:(legal/'selfuse-slf4j.txt').write_bytes(z.read('META-INF/LICENSE.txt'))
    # Convert the shipped single-path wordmark into a native vector drawable.
    logo=PROJECT/'work/mod_workspace/WebUI/assets/icons/figma/logo-animates.svg'
    svg=ET.parse(logo).getroot()
    assert svg.get('viewBox')=='0 0 96 24' and len(svg)==1 and svg[0].get('fill')=='white'
    drawable=ET.Element('vector',{'xmlns:android':'http://schemas.android.com/apk/res/android','android:width':'96dp','android:height':'24dp','android:viewportWidth':'96','android:viewportHeight':'24'})
    ET.SubElement(drawable,'path',{'android:pathData':svg[0].attrib['d'],'android:fillColor':'#FFFFFFFF'})
    ET.ElementTree(drawable).write(decoded/'res/drawable/selfuse_diary_wordmark.xml',encoding='utf-8',xml_declaration=True)
    ui_assets=[]
    if args.client:
        manifest=manifest.replace('697415','697458').replace('1.7.2-original-ui-settings-probe','1.7.2-original-ui-character-metadata-probe').replace('Animates Original UI Offline','Animates 原版角色页验证')
        manifest=manifest.replace('android:screenOrientation="portrait"','android:screenOrientation="portrait" android:launchMode="singleTop" android:supportsPictureInPicture="true" android:configChanges="orientation|screenSize|smallestScreenSize|screenLayout"')
        manifest=manifest.replace('<application',''.join('<uses-permission android:name="android.permission.'+p+'"/>' for p in ['ACCESS_NETWORK_STATE','POST_NOTIFICATIONS','RECEIVE_BOOT_COMPLETED','FOREGROUND_SERVICE','FOREGROUND_SERVICE_MEDIA_PROJECTION','FOREGROUND_SERVICE_MICROPHONE','FOREGROUND_SERVICE_MEDIA_PLAYBACK'])+'<application',1)
        manifest=manifest.replace('</application>','<receiver android:name="local.animates.originalui.TrialReminders" android:exported="false"><intent-filter><action android:name="android.intent.action.BOOT_COMPLETED"/><action android:name="android.intent.action.MY_PACKAGE_REPLACED"/><action android:name="android.intent.action.TIMEZONE_CHANGED"/><action android:name="android.intent.action.TIME_SET"/></intent-filter></receiver><service android:name="local.animates.originalui.TrialBackgroundService" android:exported="false" android:foregroundServiceType="microphone|mediaPlayback"/><service android:name="local.animates.selfuse.ScreenCaptureService" android:exported="false" android:foregroundServiceType="mediaProjection"/><service android:name="local.animates.selfuse.PersonalJobService" android:exported="true" android:permission="android.permission.BIND_JOB_SERVICE"/></application>')
        catalog_source=ROOT/'resources/character-catalog.json';catalog=json.loads(catalog_source.read_text(encoding='utf-8'))
        expected={'Ani'}
        assert len(catalog['characters'])==1 and {r['id'] for r in catalog['characters']}==expected
        target_catalog=decoded/'assets/selfuse/character-catalog.json';target_catalog.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(catalog_source,target_catalog)
        ui_assets.append({'path':'assets/selfuse/character-catalog.json','origin':str(catalog_source),'sha256':sha(catalog_source),'purpose':'Presentation metadata; provenance retained, not a model system prompt'})
        for row in catalog['characters']:
            video=row.get('video','')
            if video:
                relative=Path(video);assert not relative.is_absolute() and '..' not in relative.parts and relative.parts[0]=='videos'
                source_video=ROOT/'resources'/relative;assert source_video.is_file(),'Missing explicitly configured preview video'
                assert sha(source_video)==row['video_sha256'],'Preview video drift'
                destination=decoded/'assets/selfuse'/relative;destination.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source_video,destination)
                ui_assets.append({'path':'assets/selfuse/'+relative.as_posix(),'origin':str(source_video),'sha256':sha(source_video),'purpose':'Locally supplied character introduction video'})
        shutil.copy2(ROOT/'resources/ambient.wav',decoded/'assets/selfuse/ambient.wav')
        voice_profile,voice_sample=desktop_ani_voice()
        profile_asset=decoded/'assets/selfuse/windows-ani-voice.json'
        profile_asset.write_text(json.dumps(voice_profile,ensure_ascii=False),encoding='utf-8')
        ui_assets.append({'path':'assets/selfuse/windows-ani-voice.json','origin':'work/bridge_config.json:tts_voice_profiles.ani.default','sha256':sha(profile_asset),'purpose':'Desktop Ani voice route fields only'})
        shutil.copy2(voice_sample,decoded/'assets/selfuse/ani-base.wav')
        ui_assets.append({'path':'assets/selfuse/ani-base.wav','origin':str(voice_sample),'sha256':sha(voice_sample),'purpose':'Offline preview of the approved base voice'})
        for category,ext in [('icons','png'),('previews','png'),('characters','webp')]:
            folder=decoded/'assets/selfuse'/category;folder.mkdir(parents=True,exist_ok=True)
            for role in ['ani']:
                source_image=PROJECT/'work/mod_workspace/WebUI/assets'/category/('char-'+role+'.'+ext);assert source_image.is_file();shutil.copy2(source_image,folder/source_image.name)
                ui_assets.append({'path':'assets/selfuse/'+category+'/'+source_image.name,'origin':str(source_image),'sha256':sha(source_image),'purpose':'Original desktop diary illustration' if category=='characters' else 'Original selector UI image'})
    if args.native:
        manifest=manifest.replace('697458','697459').replace('1.7.2-original-ui-character-metadata-probe','1.7.2-original-ui-native-character-metadata-probe').replace('Animates 原版角色页验证','Animates 原版界面自用验证')
        perms=['WAKE_LOCK','RECORD_AUDIO']
        manifest=manifest.replace('<application',''.join('<uses-permission android:name="android.permission.'+p+'"/>' for p in perms)+'<uses-feature android:glEsVersion="0x30000" android:required="true"/><application android:extractNativeLibs="true" android:largeHeap="true"',1)
        vendor=ET.parse(original/'AndroidManifest.xml').getroot();ns='{http://schemas.android.com/apk/res/android}'
        metas=[ET.tostring(m,encoding='unicode') for m in vendor.find('application').findall('meta-data') if m.get(ns+'name','').startswith('unity.')]
        manifest=manifest.replace('</application>',''.join(metas)+'</application>')
    manifest=manifest.replace('inc.animation.animate.selfuse.validation',package).replace('697459',str(VERSION_CODE)).replace('1.7.2-original-ui-native-character-metadata-probe',VERSION_NAME).replace('Animates 原版界面自用验证','阿妮体验版')
    if args.validation:manifest=manifest.replace('android:debuggable="false"','android:debuggable="true"')
    (decoded/'AndroidManifest.xml').write_text(manifest,encoding='utf-8')
    env=os.environ.copy();tmp=PROJECT/'work/download_tmp/android_toolchain';env.update(JAVA_HOME=str(TC/'jdk'),TEMP=str(tmp),TMP=str(tmp),ANDROID_USER_HOME=str(TC/'android_user'));java=TC/'jdk/bin/java.exe';jar=TC/'sdk/platforms/android-36/android.jar';bt=TC/'sdk/build-tools/36.1.0'
    def run(name,cmd):
        p=subprocess.run(list(map(str,cmd)),env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=900 if args.native else 300);(out/(name+'.txt')).write_bytes(p.stdout)
        if p.returncode:raise RuntimeError(name+' failed: '+p.stdout.decode('utf-8',errors='replace')[:1600])
    # A local no-login client has no vendor account to sign out or delete. Guard only
    # that original section before its first Compose group; preserve all other code.
    original_dex=out/'original-classes.dex';shutil.copy2(decoded/'classes.dex',original_dex)
    original_smali=PROJECT/'apk-reverse/03-java-source/smali/classes/mp/n.smali'
    source_smali=original_smali.read_text(encoding='utf-8')
    anchor='    packed-switch v1, :pswitch_data_988\n'
    assert source_smali.count(anchor)==1
    patched=source_smali.replace(anchor,anchor+'''\n    iget-object v0, v9, Lmp/k1;->c:Ljava/lang/String;
    if-nez v0, :selfuse_account_present
    return-object v6
    :selfuse_account_present
''')
    if args.client:patched=patched.replace('    return-object v6\n    :selfuse_account_present','    invoke-static/range {p2 .. p2}, Llocal/animates/originalui/OriginalSettings;->composeLocalSection(Ljava/lang/Object;)V\n    return-object v6\n    :selfuse_account_present',1)
    patchdir=out/'account-patch/mp';patchdir.mkdir(parents=True);(patchdir/'n.smali').write_text(patched,encoding='utf-8')
    changed_classes=['Lmp/n; no-user account section omitted'+('; local API settings rows substituted' if args.client else '')];allowed='Lmp/n;'
    if args.client:
        # The release optimizer erased the empty debug capability's constructor.
        # Restore only an Object constructor so the unchanged pure screen can receive
        # its required non-null, behavior-free debug capability without unsafe allocation.
        debug=(PROJECT/'apk-reverse/03-java-source/smali/classes/qr/a.smali').read_text(encoding='utf-8');assert '.method' not in debug
        debug+='''\n.method public constructor <init>()V
    .registers 1
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method
'''
        debugdir=out/'account-patch/qr';debugdir.mkdir();(debugdir/'a.smali').write_text(debug,encoding='utf-8')
        allowed+=',Lqr/a;';changed_classes.append('Lqr/a; add empty Object constructor for original no-op debug capability')
        compose_path=Path('androidx/compose/ui/platform/AndroidComposeView.smali')
        compose=(PROJECT/'apk-reverse/03-java-source/smali/classes'/compose_path).read_text(encoding='utf-8')
        input_signature='(Landroid/view/inputmethod/EditorInfo;)Landroid/view/inputmethod/InputConnection;'
        anchor='.method public final onCreateInputConnection'+input_signature
        assert compose.count(anchor)==1
        compose=compose.replace(anchor,'.method private final selfuseOriginalInputConnection'+input_signature)
        compose+='''\n.method public final onCreateInputConnection(Landroid/view/inputmethod/EditorInfo;)Landroid/view/inputmethod/InputConnection;
    .registers 3
    invoke-direct {p0, p1}, Landroidx/compose/ui/platform/AndroidComposeView;->selfuseOriginalInputConnection(Landroid/view/inputmethod/EditorInfo;)Landroid/view/inputmethod/InputConnection;
    move-result-object v0
    invoke-static {p0, p1, v0}, Llocal/animates/originalui/TrialKeyboard;->wrap(Landroid/view/View;Landroid/view/inputmethod/EditorInfo;Landroid/view/inputmethod/InputConnection;)Landroid/view/inputmethod/InputConnection;
    move-result-object v0
    return-object v0
.end method
'''
        key_signature='(Landroid/view/KeyEvent;)Z'
        anchor='.method public final dispatchKeyEventPreIme'+key_signature
        assert compose.count(anchor)==1
        compose=compose.replace(anchor,'.method private final selfuseOriginalKeyEventPreIme'+key_signature)
        compose+='''\n.method public final dispatchKeyEventPreIme(Landroid/view/KeyEvent;)Z
    .registers 3
    invoke-static {p0, p1}, Llocal/animates/originalui/TrialKeyboard;->preIme(Landroid/view/View;Landroid/view/KeyEvent;)Z
    move-result v0
    if-eqz v0, :selfuse_unhandled_key
    return v0
    :selfuse_unhandled_key
    invoke-direct {p0, p1}, Landroidx/compose/ui/platform/AndroidComposeView;->selfuseOriginalKeyEventPreIme(Landroid/view/KeyEvent;)Z
    move-result v0
    return v0
.end method
'''
        target=out/'account-patch'/compose_path
        target.parent.mkdir(parents=True)
        target.write_text(compose,encoding='utf-8')
        allowed+=',Landroidx/compose/ui/platform/AndroidComposeView;'
        changed_classes.append('AndroidComposeView input connection adapter for Ani chat')
    camera_source=(PROJECT/'apk-reverse/03-java-source/smali/classes/mn/m.smali').read_text(encoding='utf-8')
    camera_cast="""    check-cast p0, Lpr/k;

    invoke-virtual {p0, p1}, Lpr/k;->b(Ljava/lang/Object;)V"""
    assert camera_source.count(camera_cast)==1
    camera_local="""    instance-of v0, p0, Lpr/k;

    if-nez v0, :vendor_camera

    invoke-static {}, Llocal/animates/originalui/OriginalConversation;->unavailableCamera()V

    goto :camera_complete

    :vendor_camera
"""+camera_cast+"""

    :camera_complete"""
    camera_dir=out/'account-patch/mn'
    camera_dir.mkdir()
    (camera_dir/'m.smali').write_text(camera_source.replace(camera_cast,camera_local),encoding='utf-8')
    allowed+=',Lmn/m;'
    changed_classes.append('Lmn/m; local camera callback opens unavailable dialog')
    from patch_tablet_thought import patch_tablet_thought
    tablet_patch = ROOT/'tools/patch_tablet_thought.py'
    tablet_patch_sha = sha(tablet_patch)
    patch_tablet_thought(PROJECT/'apk-reverse/03-java-source/smali/classes',out/'account-patch')
    allowed+=',Lcr/m0;'
    changed_classes.append('Lcr/m0; wide-window diary thought placement')
    cp=os.pathsep.join(str(p) for p in (PROJECT/'apk-reverse/toolchain/maven').glob('*.jar'))
    run('assemble-account',[java,'-Djava.io.tmpdir='+str(tmp),'-cp',cp,'org.jf.smali.Main','assemble',out/'account-patch','-o',out/'account-patch.dex','--api','30'])
    patchclasses=out/'patch-tool';patchclasses.mkdir()
    run('compile-patch-tool',[TC/'jdk/bin/javac.exe','-encoding','UTF-8','-cp',cp,'-d',patchclasses,ROOT/'tools/DexClassReplace.java'])
    run('replace-account',[java,'-Djava.io.tmpdir='+str(tmp),'-cp',str(patchclasses)+os.pathsep+cp,'DexClassReplace',original_dex,out/'account-patch.dex',decoded/'classes.dex',allowed])
    run('stubs',[TC/'jdk/bin/javac.exe','-J-Duser.language=en','-encoding','UTF-8','--release','11','-cp',jar,'-d',stubs,*sorted((ROOT/'stubs').rglob('*.java'))])
    stubjar=out/'compile-only-stubs.jar'
    with zipfile.ZipFile(stubjar,'w') as z:
        for path in stubs.rglob('*.class'):z.write(path,path.relative_to(stubs).as_posix())
    dependency=[];sources=[p for p in sorted((ROOT/'src').rglob('*.java')) if args.client or p.name not in ['OriginalConversation.java','OriginalCharacters.java','OriginalDiary.java','LocalApiDialogs.java','OriginalMobile.java','OriginalAppearance.java','OriginalLocalData.java','TrialReminders.java','TrialKeyboard.java']]
    if network:
        dependencies=json.loads((ROOT/'dependencies/manifest.json').read_text(encoding='utf-8'))
        for row in dependencies['artifacts']:
            path=ROOT/'dependencies'/Path(row['file']).name;assert sha(path)==row['sha256'];dependency.append(path)
        if args.client:sources.extend(sorted((ROOT/'engine/src').rglob('*.java')))
        else:
            for name in ['VoiceConfig','SpeechApi','BailianRealtime','SpeechSecrets']:sources.append(ROOT/'engine/src/local/animates/selfuse'/(name+'.java'))
    input_hashes={p:sha(p) for p in sources}
    run('javac',[TC/'jdk/bin/javac.exe','-J-Duser.language=en','-encoding','UTF-8','--release','11','-cp',os.pathsep.join(map(str,[jar,stubjar,*dependency])),'-d',classes,*sources])
    run('d8',[java,'-Djava.io.tmpdir='+str(tmp),'-cp',bt/'lib/d8.jar','com.android.tools.r8.D8','--min-api','30','--lib',jar,'--lib',stubjar,'--output',dex,*classes.rglob('*.class'),*dependency]);shutil.copy2(dex/'classes.dex',decoded/'classes4.dex')
    run('apktool',[java,'-Djava.io.tmpdir='+str(tmp),'-jar',TC/'apktool/apktool_3.0.3.jar','b',decoded,'-o',out/'unsigned.apk','-p',TC/'apktool/framework'])
    run('align',[bt/'zipalign.exe','-f','-P','16','4',out/'unsigned.apk',out/'aligned.apk'])
    (out/'unsigned.apk').unlink()
    apk=out/('Ani-trial-validation.apk' if args.validation else 'Ani-trial.apk');run('sign',[java,'-jar',bt/'lib/apksigner.jar','sign','--ks',MOD/'private/selfuse.p12','--ks-pass','file:'+str(MOD/'private/signing-password.txt'),'--ks-key-alias','selfuse','--out',apk,out/'aligned.apk']);run('verify',[java,'-jar',bt/'lib/apksigner.jar','verify',apk])
    # The verified signed APK is the deliverable. Release large unsigned intermediates on G:.
    (out/'aligned.apk').unlink()
    with zipfile.ZipFile(apk) as z:
        assert all(z.getinfo(asset).compress_type==zipfile.ZIP_STORED for asset in ANI_ENTRY_BUNDLES)
        # The ABI stubs must never replace the shipped framework or enter the APK.
        assert all(not n.startswith('stubs/') for n in z.namelist())
        with zipfile.ZipFile(source['apk']) as baseline:
            assert all(z.read(n)==baseline.read(n) for n in ['classes2.dex','classes3.dex'])
            assert definitions(z.read('classes.dex'))==definitions(baseline.read('classes.dex'))
        groups={n:definitions(z.read(n)) for n in ['classes.dex','classes2.dex','classes3.dex','classes4.dex']}
        seen=set()
        for name,items in groups.items():assert not seen.intersection(items),'duplicate DEX definitions';seen.update(items)
        assert not groups['classes4.dex'].intersection({'Ld/l;','Lo4/a;','Lx2/g0;'}),'ABI stubs packaged'
        audit={'duplicate_definitions':0,'stub_definitions_in_added_dex':0,'counts':{n:len(v) for n,v in groups.items()}}
        keys=[]
        speech=MOD/'private/aliyun-speech-20261116.json'
        if speech.is_file():keys.append(json.loads(speech.read_text(encoding='utf-8'))['api_key'].encode())
        bridge=PROJECT/'work/bridge_config.json'
        if bridge.is_file():
            raw=json.loads(bridge.read_text(encoding='utf-8-sig'))
            def secrets(value):
                if isinstance(value,dict):
                    for k,v in value.items():
                        if k.lower() in ['key','api_key','apikey'] and isinstance(v,str) and len(v)>12:keys.append(v.encode())
                        elif isinstance(v,(dict,list)):secrets(v)
                elif isinstance(value,list):
                    for v in value:secrets(v)
            secrets(raw)
        for info in z.infolist():
            assert not info.filename.endswith('.p12') and '/private/' not in info.filename
            with z.open(info) as stream:
                tail=b''
                while chunk:=stream.read(1024*1024):
                    data=tail+chunk;assert all(key not in data for key in keys),'private credential embedded';tail=data[-max([len(k) for k in keys]+[1]):]
    record={'date':datetime.date.today().isoformat(),'apk':str(apk),'sha256':sha(apk),'bytes':apk.stat().st_size,'package':package,'version_code':VERSION_CODE,'debuggable':args.validation,'component':package+'/local.animates.originalui.OriginalUiActivity','no_internet_permission':not network,'speech_probe':args.speech,'client_probe':args.client,'native_payload':args.native,'private_credentials_absent':True,'original_three_dex_unchanged':False,'original_dex_changes':{'classes.dex':changed_classes,'classes2.dex':'unchanged','classes3.dex':'unchanged'},'source_engine_sha256':source['sha256'],'screen':'original licenses/settings/conversation/character selector (--client); local state adapters','dex_definition_audit':audit,'compiled_stubs_packaged':False,'runtime_verified':False,'src_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in sources if p.is_relative_to(ROOT/'src')}}
    (out/'ui-assets.json').write_text(json.dumps(ui_assets,ensure_ascii=False,indent=2),encoding='utf-8');record['ui_image_assets']=len(ui_assets)
    if args.native:(out/'native-payload.json').write_text(json.dumps(payload,indent=2),encoding='utf-8');record['native_payload_members']=len(payload)
    assert all(sha(p)==expected for p,expected in input_hashes.items()),'Source changed during build; output is not publishable'
    assert sha(tablet_patch)==tablet_patch_sha
    record['tablet_patch_sha256']=tablet_patch_sha
    record['engine_sources_sha256']={p.relative_to(ROOT).as_posix():sha(p) for p in sources if 'engine' in p.parts}
    (out/'build.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');(ROOT/'build').mkdir(exist_ok=True);(ROOT/'build'/('validation-latest.json' if args.validation else 'latest.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(record,ensure_ascii=False))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
