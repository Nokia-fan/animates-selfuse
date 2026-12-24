"""Sequential Android UI acceptance in an isolated same-code package."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import argparse,datetime,hashlib,json,re,sqlite3,subprocess,threading,time,sys,traceback,xml.etree.ElementTree as ET
import verify_runtime as v
ROOT=Path(__file__).resolve().parents[1];PKG='inc.animation.animate.selfuse.validation';PORT=18764
v.PKG=PKG;v.COMP=PKG+'/local.animates.selfuse.SelfUseActivity'
META=json.loads((ROOT/'build/validation-latest.json').read_text(encoding='utf-8'));OUT=Path(META['output'])
STATE={'requests':[],'redirect_hits':0};RESULTS=[]
def adb(*args,check=True,input=None):
    p=subprocess.run([str(v.ADB),'-s','emulator-5554',*map(str,args)],input=input,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=600 if args and args[0]=='install' else 60)
    if check and p.returncode:raise RuntimeError('ADB operation failed')
    return p.stdout
v.adb=adb
def fresh_dump():
    for attempt in range(3):
        target='/sdcard/qa-'+str(__import__('os').getpid())+'-'+str(time.monotonic_ns())+'.xml'
        try:
            adb('shell','uiautomator','dump',target);raw=adb('exec-out','cat',target);tree=ET.fromstring(raw.decode('utf-8',errors='replace'));return tree
        except (RuntimeError,ET.ParseError):
            if attempt==2:raise
            time.sleep(.5)
        finally:adb('shell','rm','-f',target,check=False)
v.dump=fresh_dump
def persist():
    (OUT/'results.json').write_text(json.dumps({'time':datetime.datetime.now().isoformat(),'package':PKG,'source_release_sha256':META['source_release']['sha256'],'all_dex_identical':META['all_dex_identical_to_release'],'tests':RESULTS,'real_api_requests':STATE.get('real_count',0)},ensure_ascii=False,indent=2),encoding='utf-8')
def test(name,action):
    started=time.monotonic();row={'name':name}
    try:
        details=action();row.update(passed=True,details=details or {})
    except Exception as e:
        row.update(passed=False,error_type=type(e).__name__)
        (OUT/(name+'-'+str(time.monotonic_ns())+'-failure.txt')).write_text(traceback.format_exc(),encoding='utf-8')
    row['elapsed_s']=round(time.monotonic()-started,2);RESULTS.append(row);persist();print(json.dumps({'test':name,'passed':row['passed'],'elapsed_s':row['elapsed_s']},ensure_ascii=False),flush=True)
    return row
def text(desc):return v.node(desc).get('text','')
def tap(node):
    x1,y1,x2,y2=map(int,re.findall(r'\d+',node.get('bounds')));adb('shell','input','tap',(x1+x2)//2,(y1+y2)//2)
def history(role='Yuki'):
    assert PKG=='inc.animation.animate.selfuse.validation'
    database=adb('exec-out','run-as',PKG,'cat','databases/selfuse_chat.db',check=False)
    if database.startswith(b'SQLite format 3'):
        c=sqlite3.connect(':memory:');c.deserialize(database)
        try:return [{'role':r[0],'content':r[1],'incomplete':bool(r[2]),'finish_reason':r[3]} for r in c.execute('SELECT role,content,incomplete,finish_reason FROM messages WHERE character=? ORDER BY id',(role,))]
        finally:c.close()
    raw=adb('exec-out','run-as',PKG,'cat','shared_prefs/selfuse_chat.xml',check=False)
    if not raw or b'No such file' in raw:return []
    for n in ET.fromstring(raw.decode('utf-8',errors='replace')):
        if n.get('name')==role:return json.loads(n.text or '[]')
    return []
def current_config():
    raw=adb('exec-out','run-as',PKG,'cat','shared_prefs/selfuse_config.xml')
    nodes={n.get('name'):n.text for n in ET.fromstring(raw.decode('utf-8'))};c=json.loads(nodes.get('current','{}'))
    if 'character' in nodes:c['character']=nodes['character']
    return c
def config(**overrides):
    c={'base':f'http://127.0.0.1:{PORT}/v1','model':'qa','key':'dummy-acceptance-key','protocol':'default','mode':'default','effort':'default','character':'Yuki','stream':True,'contextTurns':2,'budgetBytes':24000,'maxTokens':256,'temperature':0.7};c.update(overrides);v.provision(c);time.sleep(.15);return c
def clear_chat():
    v.click('selfuse-clear');tree=v.dump();tap(next(n for n in tree.iter('node') if n.get('resource-id')=='android:id/button1'));v.wait_until(lambda:not history(),5)
def send(question):
    before=len(history());v.submit(question);v.wait_until(lambda:len(history())==before+2,18);return history()[-1]['content']
def choose(name):
    v.click('selfuse-character')
    for n in v.dump().iter('node'):
        if n.get('text')==name:tap(n);return
    raise AssertionError('Missing character item')
def wait_role(name,timeout=75):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        try:s=text('selfuse-engine')
        except (RuntimeError,ET.ParseError):
            time.sleep(.5);continue
        if s=='角色已载入：'+name:return 'loaded'
        if '失败' in s or '错误' in s:return 'failed'
        time.sleep(.5)
    return 'timeout'
def screenshot(name):
    remote='/sdcard/acceptance-'+name+'.png';adb('shell','screencap','-p',remote);adb('pull',remote,OUT/(name+'.png'));adb('shell','rm','-f',remote)
class Handler(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.0'
    def log_message(self,*args):pass
    def do_GET(self):STATE['redirect_hits']+=1;self.send_response(200);self.end_headers()
    def do_POST(self):
        p=json.loads(self.rfile.read(int(self.headers['Content-Length'])));STATE['requests'].append(p);q=p['messages'][-1]['content']
        if q.startswith('HTTP_'):
            code=int(q[5:]);self.send_response(code);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(b'{"error":{"message":"synthetic"}}');return
        if q=='redirect_test':
            self.send_response(302);self.send_header('Location',f'http://127.0.0.1:{PORT}/redirect-sink');self.end_headers();return
        reply='你好，验收通过。' if q=='unicode_stream' else 'QA_OK_'+q
        if not p['stream']:
            body=json.dumps({'choices':[{'message':{'content':reply},'finish_reason':'stop'}]},ensure_ascii=False).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(body);return
        self.send_response(200);self.send_header('Content-Type','text/event-stream; charset=utf-8');self.end_headers()
        try:
            if q=='malformed_stream':self.wfile.write(b'data: {not-json}\n\n');return
            parts=[reply[:3],reply[3:]]
            for i,part in enumerate(parts):
                if q in ['cancel_late','switch_late'] and i==1:time.sleep(10)
                data={'choices':[{'delta':{'content':part},'finish_reason':None}]};self.wfile.write(('data: '+json.dumps(data,ensure_ascii=False)+'\n\n').encode());self.wfile.flush();time.sleep(.1)
                if q=='truncated_stream':return
            self.wfile.write(b'data: [DONE]\n\n');self.wfile.flush()
        except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):pass
def start():
    adb('shell','am','start','-n',v.COMP);assert wait_role('Yuki',50)=='loaded';assert not history();screenshot('fresh-yuki')
    assert not any('SignIn' in n.get('class','') for n in v.dump().iter('node'))
    return {'fresh_no_vendor_login':True,'yuki_loaded':True,'fresh_history_empty':True}
def clean_start():
    # This constant test UID is the only package whose data may be cleared.
    assert PKG=='inc.animation.animate.selfuse.validation'
    assert b'Success' in adb('shell','pm','clear',PKG);time.sleep(2)
    began=time.monotonic();adb('shell','am','start','-W','-n',v.COMP);assert wait_role('Yuki',90)=='loaded';assert not history();screenshot('clean-data-yuki')
    return {'clean_validation_data_only':True,'no_vendor_login':True,'yuki_native_loaded':True,'startup_s':round(time.monotonic()-began,2)}
def stream_test():
    config();assert send('unicode_stream')=='你好，验收通过。';p=STATE['requests'][-1];assert p['max_tokens']==256 and p['temperature']==0.7 and p['stream'];return {'unicode':True}
def context_test():
    clear_chat();config(contextTurns=1);send('context_first');send('context_second');send('context_third');m=STATE['requests'][-1]['messages'];assert len(m)==4 and m[1]['content']=='context_second' and m[-1]['content']=='context_third';return {'complete_previous_pairs':1,'messages_in_request':len(m)}
def protocols():
    for protocol,mode in [('deepseek','off'),('deepseek','on'),('openai','off'),('openai','on')]:
        config(protocol=protocol,mode=mode,effort='high');send('protocol_'+protocol+'_'+mode);p=STATE['requests'][-1]
        if protocol=='deepseek':assert p['thinking']['type']==('enabled' if mode=='on' else 'disabled') and p['max_tokens']==256
        else:assert 'max_completion_tokens' in p and 'max_tokens' not in p and p['reasoning_effort']==('none' if mode=='off' else 'high')
        assert ('temperature' in p)==(protocol=='deepseek' and mode=='off')
    return {'profiles_checked':4}
def json_reply():config(stream=False);assert send('json_reply')=='QA_OK_json_reply';return {'nonstream':True}
def errors():
    config();before=len(history())
    for code in [401,402,429,503]:
        count=len(STATE['requests']);v.submit('HTTP_'+str(code));v.wait_until(lambda:len(STATE['requests'])==count+1,10);v.wait_until(lambda:str(code) in text('selfuse-status'),10);assert len(history())==before;assert adb('shell','pidof',PKG).strip()
    return {'http_statuses':[401,402,429,503],'no_failed_turn_saved':True}
def broken_streams():
    config();before=len(history())
    for q in ['malformed_stream','truncated_stream']:
        count=len(STATE['requests']);v.submit(q);v.wait_until(lambda:len(STATE['requests'])==count+1,10);v.wait_until(lambda:v.node('selfuse-send').get('enabled')=='true',15);assert len(history())==before
    return {'malformed_and_eof_not_archived':True}
def no_redirect():
    config();count=len(STATE['requests']);v.submit('redirect_test');v.wait_until(lambda:len(STATE['requests'])==count+1,10);v.wait_until(lambda:'302' in text('selfuse-status'),10);assert STATE['redirect_hits']==0;return {'followed_redirects':0}
def budget():
    config(budgetBytes=1000);before=len(history());count=len(STATE['requests']);v.submit('Q'*1500);assert '字节预算' in text('selfuse-status');assert len(STATE['requests'])==count and len(history())==before;config();return {'rejected_before_network':True}
def cancel():
    config();before=len(history());count=len(STATE['requests']);v.submit('cancel_late');v.wait_until(lambda:len(STATE['requests'])==count+1,10);v.click('selfuse-cancel');time.sleep(11);assert len(history())==before;send('after_cancel');return {'late_reply_not_saved':True,'next_request_works':True}
def switch_cancel():
    config();before=len(history());other=len(history('Nixie'));count=len(STATE['requests']);v.submit('switch_late');v.wait_until(lambda:len(STATE['requests'])==count+1,10);choose('Nixie');assert wait_role('Nixie')=='loaded';time.sleep(10);assert len(history())==before and len(history('Nixie'))==other;choose('Yuki');assert wait_role('Yuki')=='loaded';return {'histories_not_cross_written':True}
def settings():
    config(protocol='deepseek',mode='off');original=current_config();v.click('selfuse-settings');tree=v.dump();assert any(n.get('password')=='true' for n in tree.iter('node'))
    field=next(n for n in tree.iter('node') if n.get('content-desc')=='config-API 基础地址');tap(field);adb('shell','input','keycombination','113','29');adb('shell','input','text','http://example.com/v1');adb('shell','input','keyevent','4');tree=v.dump();tap(next(n for n in tree.iter('node') if n.get('resource-id')=='android:id/button1'));assert current_config()==original
    tree=v.dump();tap(next(n for n in tree.iter('node') if n.get('resource-id')=='android:id/button2'))
    raw=adb('exec-out','run-as',PKG,'cat','shared_prefs/selfuse_config.xml');assert b'dummy-acceptance-key' not in raw
    assert b'selfuse-private.json' not in adb('shell','run-as',PKG,'ls','files')
    return {'insecure_remote_rejected':True,'dummy_key_encrypted':True,'staging_removed':True,'masked_field':True}
def lifecycle():
    adb('shell','am','start','-W','-n',v.COMP);assert wait_role('Yuki',50)=='loaded'
    before=history();pid=adb('shell','pidof',PKG).strip();adb('shell','input','keyevent','3');time.sleep(2);adb('shell','am','start','-W','-n',v.COMP);assert wait_role('Yuki')=='loaded';assert adb('shell','pidof',PKG).strip()==pid
    # Back on a launcher root can merely background the task. Force the standard
    # "Don't keep activities" lifecycle, restoring the emulator setting exactly.
    old=adb('shell','settings','get','global','always_finish_activities').decode().strip();observation={'home_resume':True}
    try:
        adb('shell','settings','put','global','always_finish_activities','1');adb('shell','input','keyevent','3');time.sleep(2);adb('shell','am','start','-n',v.COMP);state=wait_role('Yuki',25)
        observation.update(recreated_role_state=state,same_process=adb('shell','pidof',PKG).strip()==pid,history_preserved=history()==before);screenshot('activity-recreated')
    finally:
        if old=='null':adb('shell','settings','delete','global','always_finish_activities')
        else:adb('shell','settings','put','global','always_finish_activities',old)
        observation['emulator_setting_restored']=adb('shell','settings','get','global','always_finish_activities').decode().strip()==old
        (OUT/'lifecycle-observation.json').write_text(json.dumps(observation,indent=2),encoding='utf-8')
    assert observation['recreated_role_state']=='loaded' and observation['history_preserved'] and observation['emulator_setting_restored']
    return observation
def cold():
    adb('shell','am','start','-W','-n',v.COMP);assert wait_role('Yuki',50)=='loaded'
    before=history();cfg=current_config();old_pid=adb('shell','pidof',PKG).strip();adb('shell','am','force-stop',PKG);time.sleep(2);adb('shell','am','start','-W','-n',v.COMP);assert wait_role('Yuki',50)=='loaded';assert history()==before and current_config()==cfg
    new_pid=adb('shell','pidof',PKG).strip();assert new_pid and new_pid!=old_pid
    log=adb('logcat','-d','--pid='+new_pid.decode(),'-s','SelfUseNative:I','*:S').decode('utf-8',errors='replace');(OUT/'cold-native.txt').write_text(log,encoding='utf-8');assert '角色已载入：Yuki' in log
    return {'cold_restart':True,'pid_changed':True,'new_process_native_callback_confirmed':True}
def rotation():
    old={name:adb('shell','settings','get','system',name).decode().strip() for name in ['accelerometer_rotation','user_rotation']};initial=v.dump().get('rotation');observation={}
    try:
        adb('shell','settings','put','system','accelerometer_rotation','0');adb('shell','settings','put','system','user_rotation','1');time.sleep(3)
        actual=v.dump().get('rotation');observation={'initial_rotation':initial,'observed_rotation':actual,'role_state':wait_role('Yuki',15)};screenshot('rotated')
    finally:
        for name,value in old.items():
            if value=='null':adb('shell','settings','delete','system',name)
            else:adb('shell','settings','put','system',name,value)
        observation['settings_restored']=all(adb('shell','settings','get','system',k).decode().strip()==v for k,v in old.items())
        (OUT/'rotation-observation.json').write_text(json.dumps(observation,indent=2),encoding='utf-8')
    assert observation['observed_rotation']!=initial and observation['role_state']=='loaded' and observation['settings_restored'];return observation
def characters():
    rows=[]
    for role in ['Nixie','Yuki','Bot','Raccoon','Jareth','Ani','Mika','Valentine']:
        choose(role);state=wait_role(role,20);screenshot('character-'+role);row={'role':role,'result':state};rows.append(row)
        print(json.dumps({'character':role,'result':state}),flush=True)
        if state!='loaded':
            choose('Yuki');recovery=wait_role('Yuki',10);row['recovered_to_yuki']=recovery
            if recovery!='loaded':adb('shell','am','force-stop',PKG);adb('shell','am','start','-n',v.COMP);row['recovery_after_restart']=wait_role('Yuki',40)
    choose('Yuki');assert wait_role('Yuki',40)=='loaded';(OUT/'character-matrix.json').write_text(json.dumps(rows,indent=2),encoding='utf-8');return {'characters':rows}
def real():
    choose('Yuki');clear_chat();cfg=v.desktop_config();v.provision(cfg);answers=[];errors=[]
    for question in ['Reply_only_with_MOBILE_VALIDATION_OK','Return_only_the_exact_marker_from_the_previous_user_message']:
        before=len(history());v.submit(question);STATE['real_count']=STATE.get('real_count',0)+1;end=time.monotonic()+100
        while time.monotonic()<end:
            if len(history())==before+2:answers.append(history()[-1]['content']);break
            status=text('selfuse-status');match=re.search(r'HTTP (\d{3})',status)
            if match or '鉴权失败' in status:errors.append(int(match.group(1)) if match else 401);break
            time.sleep(1)
        else:errors.append('timeout')
        if errors:break
    screenshot('real-api');observation={'real_reply_completed':len(answers)==2,'first_marker_ok':bool(answers and 'MOBILE_VALIDATION_OK' in answers[0]),'short_context_followup_ok':len(answers)==2 and 'MOBILE_VALIDATION_OK' in answers[1],'http_errors':errors,'private_history_used':False}
    (OUT/'real-api-observation.json').write_text(json.dumps(observation,indent=2),encoding='utf-8');assert observation['real_reply_completed'] and observation['first_marker_ok'] and observation['short_context_followup_ok'];return observation
def guarded_characters():
    rows=[]
    for name in ['Yuki','Nixie']:
        choose(name);assert wait_role(name,30)=='loaded';screenshot('available-'+name);rows.append({'role':name,'loaded':True})
    choose('Yuki');assert wait_role('Yuki')=='loaded';before=history();pid=adb('shell','pidof',PKG).strip()
    for name in ['Bot','Raccoon','Jareth','Ani','Mika','Valentine']:
        v.click('selfuse-character');tree=v.dump();n=next(x for x in tree.iter('node') if x.get('text','').startswith(name+' · '));label=n.get('text');tap(n)
        tree=v.dump()
        if not any(x.get('content-desc')=='selfuse-engine' for x in tree.iter('node')):adb('shell','input','keyevent','4')
        assert text('selfuse-engine')=='角色已载入：Yuki' and history()==before;rows.append({'role':name,'resource_notice_present':'本地资源未安装' in label,'invalid_load_prevented':True})
    assert adb('shell','pidof',PKG).strip()==pid
    (OUT/'guarded-character-matrix.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');return {'characters':rows,'valid_character_not_unloaded':True}
def legacy_role():
    before=history();adb('shell','am','force-stop',PKG);time.sleep(2);raw=adb('exec-out','run-as',PKG,'cat','shared_prefs/selfuse_config.xml');tree=ET.fromstring(raw.decode('utf-8'))
    n=next((x for x in tree if x.get('name')=='character'),None)
    if n is None:n=ET.SubElement(tree,'string',{'name':'character'})
    n.text='Mika';adb('exec-in','run-as',PKG,'tee','shared_prefs/selfuse_config.xml',input=ET.tostring(tree,encoding='utf-8',xml_declaration=True))
    adb('shell','am','start','-W','-n',v.COMP);assert wait_role('Yuki',45)=='loaded' and history()==before;return {'unavailable_saved_role_falls_back_without_deleting_history':True}
def integrity(final=False):
    records={}
    for pkg in ['inc.animation.animate.selfuse','inc.animation.animate']:
        paths=[x.split(':',1)[1].strip() for x in adb('shell','pm','path',pkg).decode().splitlines() if x.startswith('package:')]
        hashes=[adb('shell','sha256sum',p).decode().split()[0] for p in paths];records[pkg]=hashes
    expected=META['source_release']['sha256'] if final else META.get('protected_release_sha256',META['source_release']['sha256'])
    assert records['inc.animation.animate.selfuse']==[expected]
    assert set(records['inc.animation.animate'])=={r['sha256'] for r in META['source_release']['baseline']['files']}
    return {'installed_release_sha256_match':True,'original_four_splits_match':True,'installed_hashes':records}
def cleanup():
    result=adb('uninstall',PKG,check=False).decode(errors='replace');assert 'Success' in result
    adb('reverse','--remove',f'tcp:{PORT}',check=False);adb('shell','am','start','-n','inc.animation.animate.selfuse/local.animates.selfuse.SelfUseActivity');return {'validation_package_removed':True,'existing_release_opened':True}
def main():
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=['core','characters','guarded','legacy','lifecycle','rotation','fresh','real','cleanup']);args=parser.parse_args()
    previous=OUT/'results.json'
    if previous.exists():
        saved=json.loads(previous.read_text(encoding='utf-8'));RESULTS.extend(saved.get('tests',[]));STATE['real_count']=saved.get('real_api_requests',0)
    if args.phase=='core':
        test('installed_release_and_original_fidelity',integrity);test('fresh_launch_without_vendor_login',start)
        server=ThreadingHTTPServer(('127.0.0.1',PORT),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();adb('reverse',f'tcp:{PORT}',f'tcp:{PORT}')
        try:
            for name,func in [('unicode_sse',stream_test),('complete_turn_context_window',context_test),('four_reasoning_profiles',protocols),('nonstream_json',json_reply),('http_errors_no_purchase_route',errors),('broken_streams_no_archive',broken_streams),('redirect_not_followed',no_redirect),('byte_budget_before_network',budget),('cancel_late_reply_then_next_turn',cancel),('switch_role_cancels_and_isolates',switch_cancel),('settings_and_encryption',settings)]:test(name,func)
        finally:server.shutdown();adb('reverse','--remove',f'tcp:{PORT}',check=False)
    elif args.phase=='characters':test('all_character_options_runtime_matrix',characters)
    elif args.phase=='guarded':test('local_character_availability_guard',guarded_characters);test('legacy_unavailable_selection_restore',legacy_role)
    elif args.phase=='legacy':test('legacy_unavailable_selection_restore',legacy_role)
    elif args.phase=='lifecycle':test('activity_background_and_recreation',lifecycle);test('cold_restart_config_history',cold)
    elif args.phase=='rotation':test('rotation_and_native_surface',rotation)
    elif args.phase=='fresh':test('clean_data_launch_90s_observation',clean_start)
    elif args.phase=='real':test('real_gateway_and_short_context',real)
    else:test('validation_cleanup',cleanup);test('final_existing_apps_fidelity',lambda:integrity(final=True))
    persist()
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
