"""Execute the installed APK's real ApiClient under Android app_process.

Only synthetic localhost requests; no application data, credentials or UI touched.
"""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import argparse,datetime,hashlib,json,os,shlex,subprocess,sys,threading
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1];TC=ROOT.parent/'android_toolchain';ADB=Path('G:/LDPlayer14/adb.exe');PORT=18765
JAVA_SOURCE='''import local.animates.selfuse.*;
import java.util.*;
import org.json.*;
public class MobileApiAudit {
 public static void main(String[] args) throws Exception {
  JSONArray rows=new JSONArray();
  for(String name:new String[]{"sse_stop","sse_length","json_stop","json_length"}) {
   ClientConfig c=new ClientConfig();c.base=args[0];c.model="synthetic";c.stream=name.startsWith("sse");
   JSONObject row=new JSONObject().put("case",name);rows.put(row);
   new ApiClient().execute(c,new ArrayList<JSONObject>(),name,new ApiClient.Listener(){
    public void delta(String text){}
    public void complete(String text){try{row.put("complete",true).put("answer",text);}catch(Exception e){throw new RuntimeException(e);}}
    public void incomplete(String text,String reason){try{row.put("complete",false).put("incomplete",true).put("answer",text).put("reason",reason);}catch(Exception e){throw new RuntimeException(e);}}
    public void error(String text){try{row.put("complete",false).put("error",text);}catch(Exception e){throw new RuntimeException(e);}}
   });
  }
  System.out.println(rows.toString());
 }
}'''
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_POST(self):
        payload=json.loads(self.rfile.read(int(self.headers['Content-Length'])));case=payload['messages'][-1]['content'];reason=case.split('_')[1];reply='SYNTHETIC_FULL' if reason=='stop' else 'SYNTHETIC_CUTOFF'
        self.send_response(200);self.send_header('Content-Type','text/event-stream' if payload['stream'] else 'application/json');self.end_headers()
        choice={'finish_reason':reason,('delta' if payload['stream'] else 'message'):{'content':reply}}
        body=json.dumps({'choices':[choice]})
        self.wfile.write(('data: '+body+'\n\ndata: [DONE]\n\n' if payload['stream'] else body).encode())
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--package',choices=['inc.animation.animate.selfuse','inc.animation.animate.selfuse.validation'],default='inc.animation.animate.selfuse.validation');args=parser.parse_args()
    out=ROOT/'evidence'/('business-edge-probe-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();classes=out/'classes';classes.mkdir();dex=out/'dex';dex.mkdir()
    source=out/'MobileApiAudit.java';source.write_text(JAVA_SOURCE,encoding='utf-8');env=os.environ.copy();env.update(TEMP=str(PROJECT/'work/download_tmp/android_toolchain'),TMP=str(PROJECT/'work/download_tmp/android_toolchain'),JAVA_HOME=str(TC/'jdk'))
    def run(command,timeout=120):
        p=subprocess.run(list(map(str,command)),env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
        if p.returncode:raise RuntimeError(p.stderr.decode('utf-8',errors='replace')[:1500])
        return p.stdout
    def adb(*args,timeout=90):return run([ADB,'-s','emulator-5554',*args],timeout)
    jar=TC/'sdk/platforms/android-36/android.jar';java=TC/'jdk/bin/java.exe'
    run([TC/'jdk/bin/javac.exe','-encoding','UTF-8','--release','11','-cp',str(jar)+os.pathsep+str(ROOT/'build/java-classes'),'-d',classes,source])
    run([java,'-Djava.io.tmpdir='+env['TEMP'],'-cp',TC/'sdk/build-tools/36.1.0/lib/d8.jar','com.android.tools.r8.D8','--min-api','30','--lib',jar,'--output',dex,*classes.glob('*.class')])
    installed=adb('shell','pm','path',args.package).decode().strip().split(':',1)[1]
    expected=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'));expected_installed=expected
    if args.package.endswith('.validation'):
        expected_installed=json.loads((ROOT/'build/validation-latest.json').read_text(encoding='utf-8'));assert expected_installed['all_dex_identical_to_release'] and expected_installed['source_release']['sha256']==expected['sha256']
    installed_hash=adb('shell','sha256sum',installed).decode().split()[0];assert installed_hash==expected_installed['sha256']
    server=ThreadingHTTPServer(('127.0.0.1',PORT),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();remote='/data/local/tmp/animates-business-probe.dex'
    try:
        adb('push',dex/'classes.dex',remote);adb('reverse',f'tcp:{PORT}',f'tcp:{PORT}')
        command='CLASSPATH='+shlex.quote(installed+':'+remote)+' app_process /data/local/tmp MobileApiAudit '+shlex.quote(f'http://127.0.0.1:{PORT}/v1')
        raw=adb('shell',command).decode('utf-8',errors='replace');rows=json.loads(next(line for line in raw.splitlines() if line.startswith('[{')))
        assert len(rows)==4 and all((x.get('complete') if x['case'].endswith('_stop') else x.get('incomplete') and not x.get('complete')) for x in rows)
        record={'date':datetime.datetime.now().isoformat(),'method':'Android app_process loads real ApiClient from the installed same-DEX validation APK; runner has synthetic inputs only','installed_package':args.package,'installed_apk_sha256':installed_hash,'source_release_sha256':expected['sha256'],'app_data_modified':False,'vendor_or_real_model_requests':0,'cases':rows,'truncation_fixed_in_parser':True,'ui_onnewintent_cancellation':'separately exercised by UI acceptance'}
        (out/'results.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');(ROOT/'build/business-probe-latest.json').write_text(json.dumps({'output':str(out)},indent=2),encoding='utf-8')
        print(json.dumps({'evidence':str(out),'cases':rows,'truncation_fixed_in_parser':True}),flush=True)
    finally:
        server.shutdown()
        try:adb('reverse','--remove',f'tcp:{PORT}');adb('shell','rm','-f',remote)
        except Exception:pass
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
