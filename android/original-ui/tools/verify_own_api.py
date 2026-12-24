"""Fresh QA original UI -> own configured real model; never log key, always remove UID."""
from pathlib import Path
import datetime,json,re,subprocess,sys,zipfile
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1];PKG='inc.animation.animate.selfuse.validation';ADB='G:/animates/work/android_toolchain/sdk/platform-tools/adb.exe'
def adb(*args,input=None,timeout=90,check=True):
    r=subprocess.run([ADB,'-s','emulator-5554',*map(str,args)],input=input,capture_output=True,timeout=timeout)
    if check and r.returncode:raise RuntimeError('ADB step failed')
    return r.stdout
def main():
    b=json.loads((ROOT/'build/latest.json').read_text());p=json.loads((ROOT/'build/own-api-probe-latest.json').read_text());assert b['native_payload'] and b['package']==p['target']==PKG
    desktop=json.loads((PROJECT/'work/bridge_config.json').read_text(encoding='utf-8-sig'));sys.path.insert(0,str(PROJECT/'work'));from model_protocol import reasoning_profile
    profile=reasoning_profile(desktop);cfg={'base':desktop['llm_api_base'],'model':desktop['llm_model'],'key':desktop['llm_api_key'],'protocol':profile['protocol'],'mode':profile['mode'],'effort':profile['effort'],'maxTokens':128,'contextTurns':0,'budgetBytes':4096,'temperature':desktop['temperature'],'stream':True,'character':'Yuki'};key=cfg['key'].encode();assert key
    out=ROOT/'evidence'/('own-api-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();result={'passed':False,'source_sha256':b['sha256'],'model':cfg['model'],'fixed_synthetic_input':True}
    try:
        adb('uninstall',PKG,check=False);assert b'Success' in adb('install','--no-incremental','-r',b['apk'],timeout=600);adb('install','--no-incremental','-r',p['apk']);adb('shell','run-as',PKG,'mkdir','-p','files')
        with zipfile.ZipFile(p['apk']) as z:assert all(key not in z.read(n) for n in z.namelist())
        adb('exec-in','run-as',PKG,'tee','files/selfuse-private.json',input=json.dumps(cfg).encode());raw=adb('shell','am','instrument','-w',p['package']+'/local.animates.originalui.tests.OwnApiInstrumentation',timeout=180);assert key not in raw;(out/'instrumentation.txt').write_bytes(raw);m=re.search(rb'INSTRUMENTATION_RESULT: receipt=(.+)',raw);assert m,'No instrumentation receipt';receipt=json.loads(m.group(1));result['runtime']=receipt;result['passed']=receipt['passed']
    except Exception as e:result['failure_class']=type(e).__name__
    finally:
        for package in [PKG,p['package']]:
            try:adb('uninstall',package,check=False)
            except Exception:pass
        for package,label in [(PKG,'validation_removed'),(p['package'],'probe_removed')]:
            try:result[label]=not adb('shell','pm','path',package,check=False).strip()
            except Exception:result[label]=False
        assert key not in json.dumps(result).encode();(out/'results.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({'passed':result['passed'],'evidence':str(out),'validation_removed':result['validation_removed'],'failure_class':result.get('failure_class')}),flush=True);assert result['passed'] and result['validation_removed'] and result['probe_removed']
if __name__=='__main__':main()
