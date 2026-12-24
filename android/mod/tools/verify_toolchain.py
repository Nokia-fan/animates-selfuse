"""Check newly downloaded SDK tools against actual compiled classes and APK."""
import datetime,hashlib,json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];TC=ROOT.parent/'android_toolchain'
def main():
    out=ROOT/'evidence'/datetime.datetime.now().strftime('toolchain-%Y%m%d-%H%M%S');out.mkdir()
    env=os.environ.copy();env.update({'JAVA_HOME':str(TC/'jdk'),'ANDROID_HOME':str(TC/'sdk'),'ANDROID_SDK_ROOT':str(TC/'sdk'),'ANDROID_USER_HOME':str(TC/'android_user'),'GRADLE_USER_HOME':str(TC/'gradle_user'),'TEMP':str(ROOT.parent/'download_tmp/android_toolchain'),'TMP':str(ROOT.parent/'download_tmp/android_toolchain')})
    java=TC/'jdk/bin/java.exe';bt=TC/'sdk/build-tools/36.1.0';latest=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'));dex=out/'dex';dex.mkdir()
    checks=[('javac_version',[TC/'jdk/bin/javac.exe','-version']),('sdk36_actual_d8',[java,'-Djava.io.tmpdir='+env['TEMP'],'-cp',bt/'lib/d8.jar','com.android.tools.r8.D8','--min-api','30','--lib',TC/'sdk/platforms/android-36/android.jar','--output',dex,*sorted((ROOT/'build/java-classes').rglob('*.class'))]),('sdk36_verify_apk',[java,'-jar',bt/'lib/apksigner.jar','verify','--verbose',latest['apk']]),('sdk36_check_alignment',[bt/'zipalign.exe','-c','-P','16','4',latest['apk']])]
    results=[]
    for name,cmd in checks:
        p=subprocess.run(list(map(str,cmd)),env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=45)
        (out/(name+'.txt')).write_bytes(p.stdout);results.append({'name':name,'exit_code':p.returncode});assert p.returncode==0,name
    assert (dex/'classes.dex').stat().st_size>1000
    report={'checks':results,'environment':{k:env[k] for k in ['JAVA_HOME','ANDROID_HOME','ANDROID_USER_HOME','GRADLE_USER_HOME','TEMP','TMP']},'dex_bytes':(dex/'classes.dex').stat().st_size,'cli23_version_probe':'sdkmanager deprecation and bootstrap pending; unknown output is not a version success','build_script_sdk36_available':True}
    (out/'results.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    metadata=TC.parent/'download_cache/android_toolchain/metadata.json';m=json.loads(metadata.read_text(encoding='utf-8-sig'));m['android_sdk']['license_text']['acceptance']='User explicitly accepted on 2026-11-15';m['android_sdk']['cli_runtime_note']=report['cli23_version_probe'];metadata.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
    paths=TC/'toolchain.json';c=json.loads(paths.read_text(encoding='utf-8-sig'));c.update(java=str(java),javac=str(TC/'jdk/bin/javac.exe'),androidJar=str(TC/'sdk/platforms/android-36/android.jar'),buildTools=str(bt),sdkManager=str(TC/'sdk/cmdline-tools/latest/bin/sdkmanager.bat'),status='JDK21/platform36 Java and SDK36 D8 exercised; APK signature/alignment checked; sdkmanager CLI bootstrap remains unverified',validation=str(out/'results.json'));paths.write_text(json.dumps(c,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'evidence':str(out),'checks':results,'dex_bytes':report['dex_bytes']}))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
