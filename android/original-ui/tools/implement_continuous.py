from pathlib import Path
R=Path(__file__).resolve().parents[1]
p=R/'engine/src/local/animates/selfuse/VoiceController.java';s=p.read_text()
s=s.replace('void transcript(String text);}', 'void transcript(String text);default void failed(){}}')
s=s.replace('public boolean isRecording(){return recording;}', 'public boolean isRecording(){return recording;}\n    public boolean isBusy(){return recording||api!=null||playback!=null||!speechId.isEmpty();}')
s=s.replace('listener.status("TTS失败："+e.getMessage());','listener.status("TTS失败："+e.getMessage());listener.failed();')
s=s.replace('catch(Exception e){status(token,"播放失败："+e.getMessage());}', 'catch(Exception e){status(token,"播放失败："+e.getMessage());ui.post(()->{if(token==generation&&!closed)listener.failed();});}')
s=s.replace('public void beginRecording(){', 'public void beginRecording(){beginRecording(false);}\n    public void beginContinuousRecording(){beginRecording(true);}\n    private void beginRecording(boolean segment){')
s=s.replace('catch(Exception e){listener.status(e.getMessage());return;}\n        stop();final int token', 'catch(Exception e){listener.status(e.getMessage());listener.failed();return;}\n        stop();final int token')
s=s.replace('listener.status("正在录音，松开后交给STT；识别结果先填入输入框（最长30秒）");', 'listener.status(segment?"连续语音：正在听，说完后自动发送":"正在录音，再点一次交给STT；识别结果先填入输入框（最长30秒）");')
s=s.replace('byte[] buffer=new byte[4096];', 'byte[] buffer=new byte[segment?640:4096];SpeechSegmenter vad=segment?new SpeechSegmenter():null;int used=0;long listenUntil=SystemClock.elapsedRealtime()+30000;boolean segmented=false;')
old='while(recording&&token==generation&&audio.size()<16000*2*30){int n=mic.read(buffer,0,buffer.length);if(n>0)audio.write(buffer,0,n);else if(recording)throw new Exception("麦克风读取失败");}'
new='''while(recording&&token==generation&&audio.size()<16000*2*30&&SystemClock.elapsedRealtime()<listenUntil){
                    int n=mic.read(buffer,used,buffer.length-used);
                    if(n>0){if(!segment)audio.write(buffer,0,n);else{used+=n;if(used==buffer.length){byte[] ready=vad.feed(buffer);used=0;if(ready!=null){audio.write(ready,0,ready.length);segmented=true;uploadRecording=true;recording=false;}}}}
                    else if(recording)throw new Exception("麦克风读取失败");
                }
                if(segment&&!segmented)uploadRecording=false;'''
assert old in s;s=s.replace(old,new)
s=s.replace('}catch(Exception e){status(token,"语音输入失败："+e.getMessage());}', '}catch(Exception e){status(token,"语音输入失败："+e.getMessage());ui.post(()->{if(token==generation&&!closed)listener.failed();});}')
p.write_text(s,encoding='utf-8')
p=R/'src/local/animates/originalui/OriginalConversation.java';s=p.read_text()
s=s.replace('private OriginalAppearance appearance;', '''private OriginalAppearance appearance;
    private boolean continuous;private final android.os.Handler voiceLoop=new android.os.Handler(android.os.Looper.getMainLooper());
    private final Runnable listenAgain=new Runnable(){public void run(){
        if(!continuous||closed)return;
        if(!visible||!routeVisible){endContinuous();return;}
        if(request==null&&voice!=null&&!voice.isBusy()&&runtime!=null&&runtime.canSpeak())voice.beginContinuousRecording();
        if(continuous)voiceLoop.postDelayed(this,300);
    }};
    private void endContinuous(){continuous=false;voiceLoop.removeCallbacks(listenAgain);}
    public static boolean continuousEnabled(Activity a){OriginalConversation c=active.get();return c!=null&&c.activity==a&&c.continuous;}
    public static void continuousToggle(Activity a){OriginalConversation c=active.get();if(c==null||c.activity!=a||c.voice==null)return;
        if(c.continuous){c.endContinuous();c.voice.stop();c.notice("连续语音已关闭");return;}
        try{VoiceConfig v=VoiceConfig.load(a);if(!v.autoSpeak||!v.tts.enabled||!v.stt.enabled)throw new Exception("请先在语音设置启用TTS、STT和自动朗读");v.stt.url("stt");v.tts.url("tts");
            if(a.checkSelfPermission(android.Manifest.permission.RECORD_AUDIO)!=android.content.pm.PackageManager.PERMISSION_GRANTED){a.requestPermissions(new String[]{android.Manifest.permission.RECORD_AUDIO},68);return;}
            new android.app.AlertDialog.Builder(a).setTitle("开启连续语音").setMessage("前台自动收音，说完后交给你的STT API，识别文字自动发送给聊天API。回复播放时暂停收音，播完再听；离开会话或切后台会关闭。麦克风准确率和听感仍需实际检查。")
                .setNegativeButton("取消",null).setPositiveButton("开启",(d,w)->{if(c.closed||!c.visible||!c.routeVisible)return;c.cancel();c.voice.stop();c.continuous=true;c.voiceLoop.post(c.listenAgain);}).show();
        }catch(Exception e){c.notice(e.getMessage());}
    }''')
s=s.replace('public void transcript(String text){recording=false;values[3]=true;values[0]=text;store.draft(config.character,text);update();}', 'public void failed(){endContinuous();}\n                public void transcript(String text){recording=false;values[3]=true;values[0]=text;store.draft(config.character,text);update();if(continuous){if(text.trim().isEmpty()){endContinuous();notice("识别为空，连续语音已停止");}else submit();}}')
s=s.replace('case "mr.x":cancel();', 'case "mr.x":endContinuous();cancel();')
s=s.replace('if(!store.pending(snapshot.character).optString("answer").isEmpty()){resolvePending();return;}', 'if(!store.pending(snapshot.character).optString("answer").isEmpty()){endContinuous();resolvePending();return;}')
s=s.replace('}catch(Exception e){message(e.getMessage()==null?', '}catch(Exception e){endContinuous();message(e.getMessage()==null?')
s=s.replace('catch(Exception e){message("保存失败', 'catch(Exception e){endContinuous();message("保存失败')
s=s.replace('request=null;store.pending(', 'request=null;endContinuous();store.pending(')
s=s.replace('request=null;values[0]=question;', 'request=null;endContinuous();values[0]=question;')
s=s.replace('public void selectCharacter(String id)throws Exception{', 'public void selectCharacter(String id)throws Exception{\n        endContinuous();')
s=s.replace('private void toggleRecording(){', 'private void toggleRecording(){\n        if(continuous){endContinuous();if(voice!=null)voice.stop();return;}')
s=s.replace('public void permissions(int requestCode,int[] results){', 'public void permissions(int requestCode,int[] results){if(requestCode==68){if(results.length>0&&results[0]==android.content.pm.PackageManager.PERMISSION_GRANTED)continuousToggle(activity);else notice("未获麦克风许可，连续语音未开启");return;}')
s=s.replace('if(c!=null&&c.activity==activity){c.cancel();', 'if(c!=null&&c.activity==activity){c.endContinuous();c.cancel();')
s=s.replace('if(!shown){if(voice!=null)', 'if(!shown){endContinuous();if(voice!=null)')
s=s.replace('if(method.equals("onPause")&&voice!=null){', 'if(method.equals("onPause")&&voice!=null){endContinuous();')
s=s.replace('if(closed)return;closed=true;cancel();', 'if(closed)return;endContinuous();closed=true;cancel();')
p.write_text(s,encoding='utf-8')
p=R/'src/local/animates/originalui/OriginalMobile.java';s=p.read_text();s=s.replace('"本机聊天记录"}', '"本机聊天记录",OriginalConversation.continuousEnabled(a)?"关闭连续语音":"开启连续语音"}');s=s.replace('else if(w==6){OriginalLocalData.history(a);}', 'else if(w==6){OriginalLocalData.history(a);}else if(w==7){owner.openConversation();OriginalConversation.continuousToggle(a);}')
p.write_text(s,encoding='utf-8')
p=R/'tools/build_offline_probe.py';s=p.read_text().replace('697446','697448').replace('697447','697449');p.write_text(s,encoding='utf-8')
