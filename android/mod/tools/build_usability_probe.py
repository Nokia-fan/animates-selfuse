"""Build a tiny signed instrumentation APK restricted to the validation target."""
from pathlib import Path
import datetime,json,os,subprocess,sys
ROOT=Path(__file__).resolve().parents[1];TC=ROOT.parent/'android_toolchain'
def main():
    out=ROOT/'evidence'/('usability-instrumentation-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();classes=out/'classes';classes.mkdir();dex=out/'dex';dex.mkdir()
    manifest=out/'AndroidManifest.xml';manifest.write_text('''<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="local.animates.selfuse.tests" android:versionCode="1" android:versionName="1"><uses-sdk android:minSdkVersion="30" android:targetSdkVersion="36"/><application android:label="Animates validation probes" android:allowBackup="false" android:debuggable="true"><activity android:name="local.animates.selfuse.tests.ScreenFixtureActivity" android:exported="true" android:label="Fixed screen test" android:theme="@android:style/Theme.Material.NoActionBar"/></application><instrumentation android:name="local.animates.selfuse.tests.UsabilityInstrumentation" android:targetPackage="inc.animation.animate.selfuse.validation" android:functionalTest="true"/></manifest>''',encoding='utf-8')
    env=os.environ.copy();env.update(JAVA_HOME=str(TC/'jdk'),TEMP=str(ROOT.parent/'download_tmp/android_toolchain'),TMP=str(ROOT.parent/'download_tmp/android_toolchain'))
    def run(label,cmd):
        p=subprocess.run(list(map(str,cmd)),env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=120);(out/(label+'.txt')).write_bytes(p.stdout)
        if p.returncode:raise RuntimeError(label+' failed: '+p.stdout.decode('utf-8',errors='replace')[:2000])
    java=TC/'jdk/bin/java.exe';jar=TC/'sdk/platforms/android-36/android.jar';bt=TC/'sdk/build-tools/36.1.0'
    run('javac',[TC/'jdk/bin/javac.exe','-J-Duser.language=en','-encoding','UTF-8','--release','11','-cp',jar,'-d',classes,*sorted((ROOT/'tests').glob('*.java'))])
    run('d8',[java,'-Djava.io.tmpdir='+env['TEMP'],'-cp',bt/'lib/d8.jar','com.android.tools.r8.D8','--min-api','30','--lib',jar,'--output',dex,*classes.rglob('*.class')])
    run('aapt',[bt/'aapt2.exe','link','-I',jar,'--manifest',manifest,'-o',out/'resources.apk'])
    import zipfile
    with zipfile.ZipFile(out/'resources.apk') as src,zipfile.ZipFile(out/'unsigned.apk','w') as dst:
        for info in src.infolist():dst.writestr(info,src.read(info))
        dst.write(dex/'classes.dex','classes.dex')
    run('align',[bt/'zipalign.exe','-f','4',out/'unsigned.apk',out/'aligned.apk'])
    run('sign',[java,'-jar',bt/'lib/apksigner.jar','sign','--ks',ROOT/'private/selfuse.p12','--ks-pass','file:'+str(ROOT/'private/signing-password.txt'),'--ks-key-alias','selfuse','--out',out/'Animates-usability-probe.apk',out/'aligned.apk'])
    run('verify',[java,'-jar',bt/'lib/apksigner.jar','verify',out/'Animates-usability-probe.apk'])
    record={'output':str(out),'apk':str(out/'Animates-usability-probe.apk'),'package':'local.animates.selfuse.tests','target':'inc.animation.animate.selfuse.validation'};(out/'build.json').write_text(json.dumps(record,indent=2));(ROOT/'build/usability-probe-latest.json').write_text(json.dumps(record,indent=2));print(json.dumps(record))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
