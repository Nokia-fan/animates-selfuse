"""Serialize the actual UI suites on one device; keep each failed attempt."""
from pathlib import Path
import datetime,json,subprocess,sys,time
R=Path(__file__).resolve().parents[1]
def main():
    b=json.loads((R/'build/latest.json').read_text());out=R/'evidence'/('core-blackbox-suite-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();report={'source_sha256':b['sha256'],'passed':False,'stages':[]};path=out/'results.json'
    for name,args in [('business',['--rounds','3']),('voice_interrupt',['--interrupt-only']),('voice',['--rounds','3']),('role',[])]:
        assert json.loads((R/'build/latest.json').read_text())['sha256']==b['sha256'],'Candidate changed during test'
        start=time.monotonic();print(json.dumps({'stage':name,'status':'running','suite':str(out)}),flush=True)
        try:
            p=subprocess.run([sys.executable,str(R/'tools'/('verify_'+('voice' if name=='voice_interrupt' else name)+'_blackbox.py')),*args],capture_output=True,timeout=1200);(out/(name+'.txt')).write_bytes(p.stdout+p.stderr);row={'name':name,'exit_code':p.returncode,'passed':p.returncode==0,'seconds':round(time.monotonic()-start,2)}
        except subprocess.TimeoutExpired as e:
            (out/(name+'.txt')).write_bytes((e.stdout or b'')+(e.stderr or b''));row={'name':name,'passed':False,'error':'suite stage timeout'}
        report['stages'].append(row);path.write_text(json.dumps(report,indent=2));print(json.dumps(row),flush=True)
        if not row['passed']:raise RuntimeError(name+' blackbox failed; see '+str(out))
    report['passed']=True;path.write_text(json.dumps(report,indent=2));print(json.dumps({'passed':True,'evidence':str(out)}),flush=True)
if __name__=='__main__':main()
