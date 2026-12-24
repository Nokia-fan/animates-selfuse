from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,zipfile,wave
ROOT=Path(__file__).resolve().parents[1];W=ROOT.parent;TC=W/'android_toolchain'
APP='inc.animation.animate.selfuse.anitrial.validation';TEST='local.animates.trialqa'
adbexe=TC/'sdk/platform-tools/adb.exe'
def adb(*args,blob=None,required=True,timeout=180):
    p=subprocess.run([str(adbexe),'-s','emulator-5554',*map(str,args)],input=blob,capture_output=True,timeout=timeout)
    if required and p.returncode:raise RuntimeError('ADB '+str(args[0])+' failed')
    return p.stdout
def run():
    out=ROOT/'evidence'/('acceptance-'+datetime.datetime.now().strftime('%H%M%S%f'));out.mkdir()
    q=json.loads((ROOT/'build/validation-latest.json').read_text());release=json.loads((ROOT/'build/latest.json').read_text())
    assert q['package']==APP and release['package']!=APP and q['engine_sources_sha256']==release['engine_sources_sha256'] and q['src_sha256']==release['src_sha256']
    j=TC/'jdk/bin';bt=TC/'sdk/build-tools/36.1.0';jar=TC/'sdk/platforms/android-36/android.jar';priv=W/'android_mod/private'
    env=os.environ.copy();env.update(JAVA_HOME=str(TC/'jdk'),TEMP=str(W/'download_tmp/android_toolchain'),TMP=str(W/'download_tmp/android_toolchain'))
    def cli(*args):
        r=subprocess.run(list(map(str,args)),capture_output=True,env=env)
        if r.returncode:raise RuntimeError(r.stderr.decode('utf8','replace')[:2000])
    cl=out/'classes';cl.mkdir();dex=out/'dex';dex.mkdir()
    cli(j/'javac.exe','-encoding','UTF-8','--release','11','-cp',os.pathsep.join([str(jar),str(Path(q['apk']).parent/'classes'),str(Path(q['apk']).parent/'compile-only-stubs.jar')]),'-d',cl,ROOT/'tests/TrialChecks.java',ROOT/'tests/EntryChecks.java')
    cli(j/'java.exe','-cp',bt/'lib/d8.jar','com.android.tools.r8.D8','--min-api','30','--lib',jar,'--output',dex,*cl.rglob('*.class'))
    m=out/'AndroidManifest.xml';m.write_text(f'<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="{TEST}"><uses-sdk android:minSdkVersion="30" android:targetSdkVersion="36"/><application/><instrumentation android:name="{TEST}.TrialChecks" android:targetPackage="{APP}"/></manifest>')
    cli(bt/'aapt2.exe','link','-I',jar,'--manifest',m,'-o',out/'base.apk')
    with zipfile.ZipFile(out/'base.apk','a') as z:z.write(dex/'classes.dex','classes.dex')
    apk=out/'qa.apk';cli(j/'java.exe','-jar',bt/'lib/apksigner.jar','sign','--ks',priv/'selfuse.p12','--ks-pass','file:'+str(priv/'signing-password.txt'),'--ks-key-alias','selfuse','--out',apk,out/'base.apk')
    cfg=json.loads((W/'bridge_config.json').read_text('utf-8-sig'));speech=json.loads((priv/'aliyun-speech-20261116.json').read_text('utf-8-sig'))
    speech['api_key']=cfg['tts_api_key']
    llm={'base':cfg['llm_api_base'],'model':cfg['llm_model'],'key':cfg['llm_api_key'],'mode':'off','protocol':'deepseek','stream':True,'maxTokens':600}
    with wave.open(str(ROOT/'resources/ani-base.wav')) as ref:expected=hashlib.sha256(ref.readframes(ref.getnframes())).hexdigest()
    receipt={'release':release['sha256'],'validation':q['sha256'],'sources_equal':True}
    from threading import Event,Thread
    from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
    release_tail=Event()
    class ModelFixture(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_GET(self):
            release_tail.set();self.send_response(200);self.end_headers();self.wfile.write(b"1")
        def do_POST(self):
            assert not self.headers.get("Authorization")
            self.rfile.read(int(self.headers["Content-Length"]))
            self.send_response(200);self.send_header("Content-Type","text/event-stream");self.end_headers()
            for content,finish in [("今天终于弹完啦，我想知道你弹完最后一个音的时候是什么感觉。",None),("我在听。","stop")]:
                data={"choices":[{"delta":{"content":content},"finish_reason":finish}]}
                self.wfile.write(("data: "+json.dumps(data)+"\n\n").encode());self.wfile.flush()
                if finish is None:release_tail.wait(45)
            self.wfile.write(b"data: [DONE]\n\n")
    server=None;port=0
    if "duplex" in sys.argv:
        server=ThreadingHTTPServer(("127.0.0.1",0),ModelFixture);port=server.server_port;Thread(target=server.serve_forever,daemon=True).start()
        adb("reverse",f"tcp:{port}",f"tcp:{port}")
    retry=None
    if "retry" in sys.argv:
        from qa_speech_retry import RetryFixture
        with wave.open(str(ROOT/"resources/ani-base.wav")) as f:retry=RetryFixture(f.readframes(f.getnframes()))
        adb("reverse",f"tcp:{retry.port}",f"tcp:{retry.port}")
    installed=[]
    try:
        for pkg in [APP,TEST]:
            assert not adb('shell','pm','path',pkg,required=False).strip(),'existing QA install; inspect first'
        for pkg,p in [(APP,Path(q['apk'])),(TEST,apk)]:
            assert b'Success' in adb('install','--no-incremental',p,timeout=400)
            installed.append(pkg)
        if 'entry' in sys.argv:adb('shell','pm','grant',APP,'android.permission.POST_NOTIFICATIONS')
        adb('shell','run-as',APP,'mkdir','-p','files')
        for name,data in [('speech-private.json',speech),('selfuse-private.json',llm)]:
            adb('exec-in','run-as',APP,'tee','files/'+name,blob=json.dumps(data).encode())
        for action in (sys.argv[1:] or ['voice','db','persist','chat','background','pip']):
            adb('shell','am','force-stop',APP)
            adb('exec-in','run-as',APP,'tee','files/selfuse-private.json',blob=json.dumps(llm).encode())
            raw=adb('shell','am','instrument','-w','-r','-e','check',action,'-e','retryPort',str(retry.port if retry else 0),'-e','fixturePort',str(port),'-e','expected',expected,TEST+'/'+TEST+'.TrialChecks',timeout=540 if action=='entry' else 430)
            assert not any(v.encode() in raw for v in [llm['key'],speech['api_key']])
            report=next((line.split('checks=',1)[1] for line in raw.decode('utf8','replace').splitlines() if 'checks=' in line),None)
            receipt[action]=json.loads(report) if report else {'passed':False,'runner':raw.decode('utf8','replace')[:400]}
            (out/'results.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),'utf8')
            if action=="retry":
                checks=receipt[action]
                checks["tts_attempts"]=retry.requests
                checks["only_retry_got_complete_visible_text"]=bool(retry.text) and retry.text.strip()==checks.get("synthetic_turn_reply","").strip()
                checks["passed"]=checks.get("passed",False) and retry.requests==2 and checks["only_retry_got_complete_visible_text"]
            if action=="chat" and receipt[action].get("passed"):
                audio=adb("exec-out","run-as",APP,"cat","files/typed-reply.wav")
                if audio.startswith(b"RIFF"):(out/"typed-reply.wav").write_bytes(audio)
            if action in ("chat","duplex","visual","ime"):
                for i in range(3):
                    name=f"{action}-speaking-{i}.png"
                    img=adb("exec-out","run-as",APP,"cat","files/"+name,required=False)
                    if img.startswith(b"\x89PNG"):(out/name).write_bytes(img)
            if action=="visual":
                for name in ("visual-idle-1.png","visual-idle-2.png"):
                    img=adb("exec-out","run-as",APP,"cat","files/"+name,required=False)
                    if img.startswith(b"\x89PNG"):(out/name).write_bytes(img)
            print(action,receipt[action].get('passed'),receipt[action].get('check',''),flush=True)
    finally:
        if retry:
            retry.close();adb("reverse","--remove",f"tcp:{retry.port}",required=False)
        if server:
            release_tail.set();server.shutdown();server.server_close();adb("reverse","--remove",f"tcp:{port}",required=False)
        for pkg in reversed(installed):
            if adb('shell','pm','path',pkg,required=False).strip():adb('uninstall',pkg,required=False)
        receipt['test_uids_removed']=all(not adb('shell','pm','path',pkg,required=False).strip() for pkg in [APP,TEST])
        (out/'results.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),'utf8')
        print(out,flush=True)
    if not receipt["test_uids_removed"] or not all(receipt[k]["passed"] for k in (sys.argv[1:] or ["voice","db","persist","chat","background","pip"])):
        raise SystemExit(1)
if __name__=='__main__':run()
