"""Sequential same-code Android UI and instrumentation acceptance; synthetic data only."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import argparse,json,re,subprocess,threading,time,sys
import acceptance as qa
v=qa.v;ROOT=qa.ROOT;OUT=qa.OUT;PKG=qa.PKG;REQUESTS=[]
def database_query(sql,args=()):
    import sqlite3
    raw=qa.adb('exec-out','run-as',PKG,'cat','databases/selfuse_chat.db');c=sqlite3.connect(':memory:');c.deserialize(raw)
    try:return c.execute(sql,args).fetchall()
    finally:c.close()
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_POST(self):
        p=json.loads(self.rfile.read(int(self.headers['Content-Length'])));REQUESTS.append(p);q=p['messages'][-1]['content'];length=q.startswith('length_');answer='SYNTHETIC_CUTOFF' if length else 'QA_COMPLETE_'+q;reason='length' if length else 'stop'
        self.send_response(200);self.send_header('Content-Type','text/event-stream' if p['stream'] else 'application/json');self.end_headers()
        try:
            if p['stream']:
                if q=='pending_new_intent':
                    self.wfile.write(b'data: {"choices":[{"delta":{"content":"FIRST_"},"finish_reason":null}]}\n\n');self.wfile.flush();time.sleep(22);answer='AFTER_LAUNCH'
                payload={'choices':[{'delta':{'content':answer},'finish_reason':reason}]};self.wfile.write(('data: '+json.dumps(payload,ensure_ascii=False)+'\n\ndata: [DONE]\n\n').encode())
            else:self.wfile.write(json.dumps({'choices':[{'message':{'content':answer},'finish_reason':reason}]},ensure_ascii=False).encode())
        except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):pass
def wait_partial():v.wait_until(lambda:'回复未完成' in qa.text('selfuse-status'),20)
def ordinary_relaunch():
    qa.config();qa.choose('Yuki');qa.wait_role('Yuki');before=len(qa.history());v.submit('pending_new_intent');v.wait_until(lambda:bool(REQUESTS and REQUESTS[-1]['messages'][-1]['content']=='pending_new_intent'),8)
    qa.adb('shell','input','keyevent','3');qa.adb('shell','am','start','-a','android.intent.action.MAIN','-c','android.intent.category.LAUNCHER','-n',v.COMP)
    v.wait_until(lambda:len(qa.history())==before+2,35);assert qa.history()[-1]['content']=='FIRST_AFTER_LAUNCH';return {'ordinary_new_intent_did_not_cancel_pending_request':True}
def partial_persistence():
    qa.config();before=len(qa.history());v.submit('length_sse');wait_partial();assert len(qa.history())==before
    assert database_query('SELECT answer FROM scratch WHERE character=?',('Yuki',))[0][0]=='SYNTHETIC_CUTOFF'
    oldpid=qa.adb('shell','pidof',PKG).strip();qa.adb('shell','am','force-stop',PKG);time.sleep(2);qa.adb('shell','am','start','-W','-n',v.COMP);assert qa.wait_role('Yuki',75)=='loaded'
    assert qa.adb('shell','pidof',PKG).strip()!=oldpid and '未完成' in qa.text('selfuse-chat') and len(qa.history())==before
    v.click('selfuse-save-partial');v.wait_until(lambda:len(qa.history())==before+2,8);assert qa.history()[-1]['incomplete'];assert not database_query("SELECT answer FROM scratch WHERE character='Yuki'")[0][0]
    qa.screenshot('partial-marked');return {'sse_length_not_auto_archived':True,'new_process_pending_restored':True,'explicit_save_marked_incomplete':True}
def continuation():
    qa.config(stream=False);before=len(qa.history());count=len(REQUESTS);v.submit('length_json');wait_partial();assert len(qa.history())==before and len(REQUESTS)==count+1
    time.sleep(1);assert len(REQUESTS)==count+1;v.click('selfuse-continue');v.wait_until(lambda:len(qa.history())==before+4,25)
    last=REQUESTS[-1];assert '继续' in last['messages'][-1]['content'];assert any(m['content']=='SYNTHETIC_CUTOFF' for m in last['messages']);assert all(set(m)=={'role','content'} for m in last['messages']);assert qa.history()[-3]['incomplete'] and not qa.history()[-1]['incomplete']
    return {'json_length_flagged':True,'no_automatic_extra_model_request':True,'explicit_continuation_has_partial_context':True,'private_archive_metadata_not_sent':True}
def persona():
    qa.config();qa.choose('Yuki');assert qa.wait_role('Yuki')=='loaded';v.click('selfuse-wardrobe');v.click('persona-open');v.click('persona-prompt');qa.adb('shell','input','keycombination','113','29');qa.adb('shell','input','keyevent','67');qa.adb('shell','input','text','QA_PERSONA_YUKI_123');qa.adb('shell','input','keyevent','4');tree=v.dump();qa.tap(next(n for n in tree.iter('node') if n.get('resource-id')=='android:id/button1'));tree=v.dump();qa.tap(next(n for n in tree.iter('node') if n.get('resource-id')=='android:id/button2'))
    qa.send('persona_probe');assert REQUESTS[-1]['messages'][0]['content']=='QA_PERSONA_YUKI_123';qa.choose('Nixie');assert qa.wait_role('Nixie')=='loaded';before=len(qa.history('Nixie'));v.submit('persona_other');v.wait_until(lambda:len(qa.history('Nixie'))==before+2,18);assert 'QA_PERSONA_YUKI_123' not in REQUESTS[-1]['messages'][0]['content'];qa.choose('Yuki');assert qa.wait_role('Yuki')=='loaded'
    return {'persona_ui_saved':True,'actual_request_uses_current_role_prompt':True,'other_role_isolated':True}
def edges(only_persona=False):
    server=ThreadingHTTPServer(('127.0.0.1',qa.PORT),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();qa.adb('reverse',f'tcp:{qa.PORT}',f'tcp:{qa.PORT}')
    try:
        for name,action in [('request_survives_new_launcher_intent',ordinary_relaunch),('truncated_pending_persists_until_explicit_save',partial_persistence),('truncated_reply_explicit_continuation',continuation),('per_character_persona_ui_and_payload',persona)]:
            if only_persona and action!=persona:continue
            row=qa.test(name,action)
            if not row['passed']:raise RuntimeError('Usability edge check failed: '+name)
    finally:server.shutdown();qa.adb('reverse','--remove',f'tcp:{qa.PORT}',check=False)
def instrumentation(phase):
    probe=json.loads((ROOT/'build/usability-probe-latest.json').read_text());assert probe['target']==PKG
    def adb(*args,timeout=300):
        p=subprocess.run([str(v.ADB),'-s','emulator-5554',*map(str,args)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
        if p.returncode:raise RuntimeError(p.stderr.decode(errors='replace')[:1000])
        return p.stdout
    assert b'Success' in adb('install','--no-incremental','-r',probe['apk'])
    filename='instrumentation-'+phase+'.json'
    if (OUT/filename).exists():
        import datetime,shutil
        previous=OUT/'attempts';previous.mkdir(exist_ok=True);shutil.copy2(OUT/filename,previous/(filename[:-5]+'-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.json'))
    adb('shell','run-as',PKG,'rm','-f','files/'+filename)
    if phase=='notifications':adb('shell','pm','revoke',PKG,'android.permission.POST_NOTIFICATIONS')
    adb('shell','am','force-stop',PKG);time.sleep(3)
    raw=adb('shell','am','instrument','-w','-r','-e','phase',phase,probe['package']+'/local.animates.selfuse.tests.UsabilityInstrumentation',timeout=600);(OUT/(filename+'.txt')).write_bytes(raw)
    result=json.loads(adb('exec-out','run-as',PKG,'cat','files/'+filename));(OUT/filename).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    if phase=='voice':(OUT/'voice-settings.png').write_bytes(adb('exec-out','run-as',PKG,'cat','files/voice-settings.png'))
    if phase=='pip' and result['passed']:(OUT/'pip-synthetic.png').write_bytes(adb('exec-out','run-as',PKG,'cat','files/pip-synthetic.png'))
    if phase=='screenpermission':(OUT/'projection-consent.png').write_bytes(adb('exec-out','run-as',PKG,'cat','files/projection-consent.png'))
    if phase=='screen':
        for shot in ['screen-captured.png','screen-local-preview.png']:
            raw=adb('exec-out','run-as',PKG,'cat','files/'+shot)
            if raw.startswith(b'\x89PNG'): (OUT/shot).write_bytes(raw)
    shots=OUT/'wardrobe-screenshots';shots.mkdir(exist_ok=True)
    for name in adb('shell','run-as',PKG,'ls','files').decode().splitlines():
        if re.fullmatch(r'wear-(Ani|Yuki|Mika|Valentine|Jareth|Nixie|Bot|Raccoon)-[A-Za-z0-9-]+\.png',name):
            (shots/name).write_bytes(adb('exec-out','run-as',PKG,'cat','files/'+name))
    assert result['passed'],result.get('error');time.sleep(2);return result
def install():
    p=subprocess.run([str(v.ADB),'-s','emulator-5554','install','--no-incremental','-r',qa.META['apk']],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=600);(OUT/'install.txt').write_bytes(p.stdout);assert p.returncode==0 and b'Success' in p.stdout
    return {'installed_same_dex_validation':True}
def main():
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=['install','edges','persona','archive','wardrobe','restore','recovery','audioformat','drafts','draftpersist','pip','notifications','screenpermission','recreate']);args=parser.parse_args()
    previous=OUT/'results.json'
    if previous.exists():saved=json.loads(previous.read_text(encoding='utf-8'));qa.RESULTS.extend(saved.get('tests',[]));qa.STATE['real_count']=saved.get('real_api_requests',0)
    if args.phase=='install':qa.test('installed_usability_validation',install)
    elif args.phase=='edges':edges()
    elif args.phase=='persona':edges(True)
    else:
        row=qa.test('instrumentation_'+args.phase,lambda:instrumentation(args.phase))
        if not row['passed']:raise RuntimeError('Instrumentation phase failed')
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
