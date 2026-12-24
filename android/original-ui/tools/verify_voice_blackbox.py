"""Actual settings/chat UI -> mock TTS -> observable AudioTrack; no microphone or real key."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import argparse,datetime,hashlib,io,json,re,threading,time,wave
from verify_business_blackbox import adb,tree,visible,PKG,nav,tap,textnode,enter,send,dimensions,box
R=Path(__file__).resolve().parents[1]
def seek(key,value):
    for _ in range(16):
        t=tree();found=[n for n in t.iter('node') if n.get(key)==value]
        if found:return found[0]
        w,h=dimensions(t);adb('shell','input','swipe',w//2,int(h*.77),w//2,int(h*.3),250)
    raise AssertionError('Missing UI control: '+value)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--rounds',type=int,default=3);ap.add_argument('--interrupt-only',action='store_true');ap.add_argument('--resume-permission',type=Path);args=ap.parse_args();b=json.loads((R/'build/latest.json').read_text());out=R/'evidence'/('voice-blackbox-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();checks=[];requests=[];mode={'tts_fail':False};result={'passed':False,'source_sha256':b['sha256'],'UI_driven':True,'interrupt_only':args.interrupt_only,'real_microphone':False,'real_provider':False,'checks':checks}
    if args.resume_permission:
        previous=json.loads(args.resume_permission.read_text(encoding='utf-8'))
        assert previous['source_sha256']==b['sha256'] and not previous['passed']
        assert previous['checks'][-1]=={'name':'real_microphone_permission_dialog_shown','passed':False}
        assert all(c['passed'] for c in previous['checks'][:-1])
        checks.extend(previous['checks'][:-1]);requests.extend(previous['requests'])
        result['prior_three_rounds']={'path':str(args.resume_permission),'sha256':hashlib.sha256(args.resume_permission.read_bytes()).hexdigest(),'reason':'Second permission dialog uses deny_and_dont_ask_again resource ID; original failed attempt preserved.'}
    with wave.open(str(R/'evidence/android-speech-20261116-122926/bailian-android-fixed.wav'),'rb') as w:params=w.getparams();pcm=w.readframes(w.getnframes())
    wav=io.BytesIO()
    with wave.open(wav,'wb') as w:w.setparams(params);w.writeframes(pcm*4)
    audio=wav.getvalue();audio_observations=[]
    def save():(out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    def check(v,n):checks.append({'name':n,'passed':bool(v)});save();assert v,n
    def wait(pred,seconds=25):
        end=time.monotonic()+seconds
        while time.monotonic()<end:
            if pred():return True
            time.sleep(.3)
        return False
    def playing():
        dump=adb('shell','dumpsys','audio').decode(errors='replace');current=dump.split('PlaybackActivityMonitor dump time:',1)[-1].split('Events log:',1)[0]
        own=[s for s in current.splitlines() if 'AudioPlaybackConfiguration' in s and 'type:android.media.AudioTrack' in s and 'CONTENT_TYPE_SPEECH' in s and re.search(r'\b'+uid+r'/',s)]
        audio_observations.append({'time':time.monotonic(),'speech_players':own})
        (out/'audio-observation.txt').write_text('\n'.join(own),encoding='utf-8');return any('state:started' in s for s in own)
    def tts_count():return sum(x['kind']=='tts' for x in requests)
    def settings():nav(tree())
    def speech(auto,configure=False):
        settings();tap(seek('text','语音 TTS / STT API'))
        if configure:
            n=seek('content-desc','tts-enabled')
            if n.get('checked')!='true':tap(n)
            seek('content-desc','tts-base');enter('http://127.0.0.1:'+str(port)+'/v1','tts-base');seek('content-desc','tts-model');enter('voice-fixture','tts-model');seek('content-desc','tts-key');enter('','tts-key')
        n=seek('content-desc','voice-auto')
        if (n.get('checked')=='true')!=auto:tap(n)
        tap(textnode(tree(),'保存'));nav(tree())
    class Server(BaseHTTPRequestHandler):
        def log_message(self,*a):pass
        def do_POST(self):
            body=json.loads(self.rfile.read(int(self.headers['Content-Length'])));tts=self.path.endswith('/audio/speech');q=body.get('input','') if tts else body['messages'][-1]['content'];requests.append({'kind':'tts' if tts else 'llm','text':q,'auth_absent':not bool(self.headers.get('Authorization'))})
            if tts:
                self.send_response(500 if mode['tts_fail'] else 200);self.send_header('Content-Type','application/json' if mode['tts_fail'] else 'audio/wav');self.end_headers()
                try:self.wfile.write(b'{"error":"fixed TTS error"}' if mode['tts_fail'] else audio)
                except ConnectionError:pass
                return
            if q.startswith('interrupt_'):time.sleep(12)
            if q.startswith('error_'):self.send_response(500);self.end_headers();self.wfile.write(b'{"error":"fixed chat error"}');return
            self.send_response(200);self.send_header('Content-Type','text/event-stream');self.end_headers();answer='VOICE_REPLY_'+q;reason='length' if q.startswith('partial_') else 'stop';self.wfile.write(('data: '+json.dumps({'choices':[{'delta':{'content':answer},'finish_reason':reason}]})+'\n\ndata: [DONE]\n\n').encode())
    server=ThreadingHTTPServer(('127.0.0.1',0),Server);port=server.server_port;threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        raw=adb('shell','pm','list','packages','-U',PKG).decode();uid=re.search(r'uid:(\d+)',raw).group(1);adb('reverse','tcp:'+str(port),'tcp:'+str(port))
        if not args.resume_permission:
            settings();tap(seek('text','聊天模型 API'));enter('http://127.0.0.1:'+str(port)+'/v1','llm-base');enter('voice-blackbox','llm-model');enter('','llm-key');tap(textnode(tree(),'保存'));nav(tree());speech(True,True);check(True,'actual_chat_and_TTS_settings_configured')
        if args.interrupt_only:
            before=tts_count();enter('speak_interrupt_source');send();check(wait(lambda:tts_count()==before+1),'old_reply_TTS_received');check(wait(playing),'old_reply_audio_started')
            enter('interrupt_next_question');send();check(wait(lambda:any(x['text']=='interrupt_next_question' for x in requests),4),'new_question_received_before_reply');check(wait(lambda:not playing(),4),'new_question_stops_old_voice_before_next_reply')
            check(wait(lambda:visible(tree(),'VOICE_REPLY_interrupt_next_question')),'new_reply_completes_after_interrupt');speech(False);result['passed']=True;return
        for i in range(1,1 if args.resume_permission else args.rounds+1):
            tag='r'+str(i)
            if i>1:speech(True)
            before=tts_count();q='speak_'+tag;enter(q);send();check(wait(lambda:tts_count()==before+1),tag+'_complete_reply_requests_TTS_once');check(wait(playing),tag+'_UI_auto_reply_reaches_real_AudioTrack');check(requests[-1]['text']=='VOICE_REPLY_'+q,tag+'_TTS_receives_exact_complete_reply')
            settings();check(wait(lambda:not playing(),8),tag+'_leaving_conversation_stops_AudioTrack');nav(tree())
            q='error_'+tag;enter(q);send();check(wait(lambda:visible(tree(),'500')),tag+'_chat_error_is_visible');check(tts_count()==before+1,tag+'_chat_error_does_not_speak')
            q='partial_'+tag;enter(q);send();check(wait(lambda:visible(tree(),'回复未完成')),tag+'_truncated_reply_is_visible');check(tts_count()==before+1,tag+'_truncated_reply_does_not_speak');send();check(wait(lambda:visible(tree(),'上一条回复尚未完成')),tag+'_partial_dialog_available');tap(textnode(tree(),'保存为未完成'));check(wait(lambda:visible(tree(),'已保存为未完成')),tag+'_partial_saved_explicitly')
            speech(False);q='silent_'+tag;enter(q);send();check(wait(lambda:visible(tree(),'VOICE_REPLY_'+q)),tag+'_text_works_with_auto_speech_off');check(tts_count()==before+1,tag+'_auto_off_makes_no_TTS_call')
            speech(True);mode['tts_fail']=True;q='tts_failure_'+tag;enter(q);send();check(wait(lambda:tts_count()==before+2),tag+'_TTS_failure_request_observed');check(wait(lambda:visible(tree(),'VOICE_REPLY_'+q)),tag+'_TTS_failure_preserves_text_reply');time.sleep(1);check(not playing(),tag+'_TTS_failure_does_not_start_audio');mode['tts_fail']=False;speech(False)
            print(json.dumps({'round':i,'passed':True}),flush=True)
        if not args.resume_permission:
            # Only the disposable QA app: make repeat runs ask again, never grant microphone.
            adb('shell','pm','clear-permission-flags',PKG,'android.permission.RECORD_AUDIO','user-set','user-fixed');result['permission_prompt_flags_reset_QA_only']=True
        permissions=adb('shell','dumpsys','package',PKG).decode(errors='replace');grant=re.search(r'android.permission.RECORD_AUDIO: granted=(true|false)',permissions)
        check(not grant or grant.group(1)=='false','microphone_is_not_pregranted_for_deny_test');before=len(requests);t=tree();w,h=dimensions(t);x=max(0,(w-900)//2)+753;y=h-45
        deny=lambda n:n.get('resource-id','').endswith(('permission_deny_button','permission_deny_and_dont_ask_again_button'))
        if not any(deny(n) for n in t.iter('node')):
            tap(next(n for n in t.iter('node') if n.get('clickable')=='true' and box(n)==[x-36,y-36,x+36,y+36]))
        check(wait(lambda:any(deny(n) for n in tree().iter('node'))),'real_microphone_permission_dialog_shown');tap(next(n for n in tree().iter('node') if deny(n)))
        check(wait(lambda:any(n.get('class')=='android.widget.EditText' for n in tree().iter('node'))),'denying_permission_returns_usable_chat');check(len(requests)==before,'denied_microphone_makes_no_STT_or_chat_request')
        check(all(x['auth_absent'] for x in requests),'no_real_credentials');result['passed']=True
    except Exception as e:result['error']=type(e).__name__+': '+str(e)[:300]
    finally:server.shutdown();server.server_close();adb('reverse','--remove','tcp:'+str(port),ok=False);result['requests']=requests;result['audio_observations']=audio_observations;save()
    print(json.dumps({'passed':result['passed'],'evidence':str(out),'error':result.get('error')}),flush=True);assert result['passed']
if __name__=='__main__':main()
