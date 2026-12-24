package local.animates.originalui;

import android.app.Activity;
import android.widget.Toast;
import java.lang.reflect.*;
import java.util.*;
import local.animates.selfuse.*;
import org.json.*;

/** The actual gf.b.c ConversationScreen with local archive/API controllers. */
public final class OriginalConversation implements AutoCloseable {
    private static java.lang.ref.WeakReference<OriginalConversation> active=new java.lang.ref.WeakReference<>(null);
    private final Activity activity;private final OriginalAbi abi;private final Object state;
    private final Object[] values,args;private final Method screen;private final ChatStore store;
    private ClientConfig config;private ApiClient request;private volatile int epoch;private int reveal;private boolean closed;private String activeQuestion="";
    private boolean activeQuestionFromEditor;
    private NativeRuntime runtime;private VoiceController voice;private boolean visible=true,routeVisible=true;
    private OriginalAppearance appearance;
    private ApiClient welcome;
    private final Runnable settingsAction;
    private boolean welcomePlayed, welcomeSuppressed, welcomeAudioStopped;
    private String connectionState = "b";
    private boolean welcomeNeedsConfig, welcomeNeedsRetry, welcomeReady, sceneReady, entryReleased, permissionPending;
    private final String entryAvatar;
    private String queuedWelcome;
    private final android.os.Handler voiceLoop=new android.os.Handler(android.os.Looper.getMainLooper());
    private boolean entryDeadlineArmed;
    private final Runnable entryDeadline=this::offerEarlyEntry;
    private final Runnable welcomeDeadline=()->{
        ApiClient client=welcome;
        if(client!=null){finishWelcome(client,null);new Thread(client::cancel,"ani-welcome-timeout").start();}
    };

    private void connection(String next) {
        connectionState = next;
        try {
            values[1] = abi.field("aw.b", next);
            update();
        } catch(Exception e) {
            throw new IllegalStateException("Original connection state failed",e);
        }
    }

    private void startWelcome() {
        if(closed || !routeVisible || !visible || welcomePlayed || welcomeSuppressed || welcome!=null || welcomeNeedsRetry) return;
        final ClientConfig snapshot;
        try {
            config=ConfigStore.load(activity);
            snapshot=ClientConfig.fromJson(config.json(true));
            snapshot.systemPrompt=store.persona(snapshot.character);
            snapshot.maxTokens=Math.min(snapshot.maxTokens,96);
            snapshot.endpoint();
        }catch(Exception e){
            welcomeNeedsConfig=true;
            connection("d");
            updateEntry();
            return;
        }
        welcomeNeedsConfig=false;
        if(!entryReleased)connection("b");
        ApiClient client=new ApiClient();
        welcome=client;
        voiceLoop.postDelayed(welcomeDeadline,12000);
        android.util.Log.i("AniWelcome","start");
        new Thread(()->client.execute(snapshot,Collections.emptyList(),
                "这是刚建立的新会话。用阿妮的口吻主动打一句很短的中文招呼，等我开口。只输出台词。",
                new ApiClient.Listener(){
                    public void delta(String text){if(!text.trim().isEmpty())activity.runOnUiThread(()->welcomeConnected(client));}
                    public void complete(String text){activity.runOnUiThread(()->finishWelcome(client,text));}
                    public void error(String text){activity.runOnUiThread(()->finishWelcome(client,null));}
                }),"ani-welcome").start();
    }

    private void finishWelcome(ApiClient client,String text) {
        if(closed || welcome!=client)return;
        voiceLoop.removeCallbacks(welcomeDeadline);
        if(text!=null)welcomeConnected(client);
        welcome=null;
        if(text==null){
            welcomeNeedsRetry=true;
            android.util.Log.i("AniWelcome","failed");
            connection("d");
            updateEntry();
            return;
        }
        welcomePlayed=true;
        if(config.stream)voiceTransportAt=android.os.SystemClock.elapsedRealtime();
        android.util.Log.i("AniWelcome","ready");
        queuedWelcome=text;
        presentWelcome();
    }

    private void welcomeConnected(ApiClient client){
        if(closed||welcome!=client||welcomeReady)return;
        welcomeReady=true;
        android.util.Log.i("AniEntry","first_model_text");
        connection("c");
        updateEntry();
    }

    private void offerEarlyEntry(){
        if(closed||entryReleased||!routeVisible)return;
        ((OriginalUiActivity)activity).offerEarlyEntry(()->releaseEntry("user_choice"));
    }

    private void updateEntry(){
        if(sceneReady){
            if("b".equals(connectionState)&&!welcomeReady)connection("a");
            releaseEntry("scene_ready");
        }
        else {
            boolean showing=!entryReleased&&routeVisible;
            ((OriginalUiActivity)activity).showConnectionCover(showing,entryAvatar);
            if(showing&&!entryDeadlineArmed){
                entryDeadlineArmed=true;
                // A slow renderer should leave the choice to the user until the scene is ready.
                voiceLoop.postDelayed(entryDeadline,15000);
            }else if(!showing&&entryDeadlineArmed){
                entryDeadlineArmed=false;voiceLoop.removeCallbacks(entryDeadline);
            }
        }
    }

    private void releaseEntry(String reason){
        if(entryReleased)return;
        entryReleased=true;
        entryDeadlineArmed=false;
        voiceLoop.removeCallbacks(entryDeadline);
        ((OriginalUiActivity)activity).showConnectionCover(false,entryAvatar);
        android.util.Log.i("AniEntry","cover_released="+reason);
        presentWelcome();
    }

    private void presentWelcome(){
        if(!entryReleased||!routeVisible||!visible||queuedWelcome==null||closed)return;
        String text=queuedWelcome;
        queuedWelcome=null;
        message(text);
        if(voice!=null)voice.auto(text);
    }

    private void cancelWelcome(boolean userInput) {
        if(userInput){welcomeSuppressed=true;queuedWelcome=null;}
        if(welcomePlayed&&request==null&&voice!=null&&!welcomeAudioStopped){
            welcomeAudioStopped=true;
            voice.stop();
        }
        ApiClient client=welcome;
        welcome=null;
        voiceLoop.removeCallbacks(welcomeDeadline);
        if(client!=null){android.util.Log.i("AniWelcome","cancelled");new Thread(client::cancel,"ani-welcome-cancel").start();}
        if(userInput && !connectionState.equals("c"))connection("c");
    }
    private LiveMicrophone liveMic;
    private ApiClient voiceTransport;
    private long voiceTransportAt;
    private final Runnable retryVoiceTransport=()->prepareLiveVoiceTransport(false);
    private static final long VOICE_TRANSPORT_REFRESH_MS=30_000;
    private long lastOutputAt;
    private boolean continuous, finishingVoice;
    private boolean speechConfirmed, voiceCaptionVisible;
    private String possiblePlaybackEcho="", interruptionCandidate="";
    private Object assistantCaption;
    private int voiceCaptionReveal;
    private final Runnable clearVoiceCaption=this::restoreAssistantCaption;
    private void stopVoiceTransport(){
        voiceLoop.removeCallbacks(retryVoiceTransport);
        ApiClient client=voiceTransport;
        voiceTransport=null;
        voiceTransportAt=0;
        if(client!=null)new Thread(client::cancel,"ani-model-warm-cancel").start();
    }
    private void endContinuous(){boolean wasListening=continuous||finishingVoice;continuous=false;finishingVoice=false;possiblePlaybackEcho="";stopVoiceTransport();
        if(voice!=null)voice.restoreReplyVolume();
        if(liveMic!=null)liveMic.cancel();
        if(wasListening)refreshMicState();
        if(wasListening)restoreAssistantCaption();
        if(wasListening&&visible&&TrialBackground.enabled(activity))TrialBackground.start(activity,false);
    }
    public static boolean continuousEnabled(Activity a){OriginalConversation c=active.get();return c!=null&&c.activity==a&&c.continuous;}
    public static void continuousToggle(Activity a){toggleLive(a);}
    private static void toggleLive(Activity a){
        OriginalConversation c=active.get();if(c==null||c.activity!=a||c.voice==null)return;
        if(c.continuous){
            c.continuous=false;
            c.stopVoiceTransport();
            c.finishingVoice=c.liveMic.stopAndFinish();
            c.refreshMicState();
            if(c.finishingVoice)android.util.Log.i("AniLiveMic","manual_stop_flush");
            else{c.possiblePlaybackEcho="";c.showLiveCaption("",false);}
            if(TrialBackground.enabled(a))TrialBackground.start(a,false);
            return;
        }
        if(c.finishingVoice)return;
        try{VoiceConfig v=VoiceConfig.load(a);if(!v.stt.enabled||v.stt.key.isEmpty())throw new Exception("请先启用并配置实时语音识别 API");v.stt.url("stt");
            if(!"bailian-realtime".equals(v.stt.protocol))throw new Exception("连续语音需要百炼实时 STT");
            if(a.checkSelfPermission(android.Manifest.permission.RECORD_AUDIO)!=android.content.pm.PackageManager.PERMISSION_GRANTED){if(!c.permissionPending){c.permissionPending=true;a.requestPermissions(new String[]{android.Manifest.permission.RECORD_AUDIO},68);}return;}
            if(c.closed||!c.routeVisible)return;
            c.beginContinuous();c.refreshMicState();
            ((OriginalUiActivity)a).hideVoiceKeyboard();
            c.liveMic.start(v.stt,true,c::speechOutputActive,c.voice::cancelPlaybackEcho);
            TrialBackground.start(a,true);
        }catch(Exception e){c.notice(e.getMessage());}
    }
    private Toast statusToast;
    public OriginalConversation(Activity activity,Runnable settings,Runnable diary)throws Exception{
        this.activity=activity;settingsAction=settings;abi=new OriginalAbi(activity.getClassLoader());
        ConfigStore.importPrivateProvision(activity);config=ConfigStore.load(activity);store=new ChatStore(activity);
        entryAvatar=OriginalCharacterData.avatar(activity,config.character);
        boolean nativeAvailable=CharacterCatalog.available(activity,config.character);
        sceneReady=!nativeAvailable;
        values=new Object[]{store.draft(config.character),abi.field("aw.b","b"),false,true,false,abi.make("mr.q0",nativeAvailable?"开始和我聊聊吧。":"阿妮场景尚未载入，仍可使用本机 API 聊天",true,0),false,abi.field("mr.h0","a"),false,false,0L,0,true,false,null,entryAvatar};
        state=abi.mutable(abi.make("mr.r0",values));
        ArrayList<JSONObject> last=store.recent(config.character,1);
        if(!last.isEmpty()&&last.get(0).optString("role").equals("assistant"))values[5]=abi.make("mr.q0",last.get(0).optString("content"),true,++reveal);
        assistantCaption=values[5];
        update();
        Object noAction=abi.function("oy.a",(m,a)->{pending();return abi.unit;});
        OriginalAbi.Body capabilityAction=(m,a)->abi.unit;
        Object onboarding=abi.capability("du.a",abi.make("vr.n",(Object)null),capabilityAction);
        Object nudges=abi.capability("du.a",abi.make("ur.r",(Object)null),capabilityAction);
        Object camera=abi.capability("pr.f",abi.make("pr.o",false),capabilityAction);
        Object memory=abi.capability("du.a",abi.make("sr.v",null,abi.make("d5.r",7,0L,(String)null),false,config.character,null),(m,a)->{OriginalMobile.memories(activity);return abi.unit;});
        Object review=abi.capability("du.a",null,capabilityAction);
        Object scene=abi.capability("du.a",abi.make("rr.h",false,null,abi.field("rr.f","a")),capabilityAction);
        Object events=abi.eventFlow(),source=abi.function("fu.c",(m,a)->events);
        Object dispatch=abi.function("oy.c",(m,a)->{action(a[0]);return abi.unit;});
        Object onSettings=abi.function("oy.a",(m,a)->{settings.run();return abi.unit;});
        Object onDiary=abi.function("oy.a",(m,a)->{diary.run();return abi.unit;});
        Object onScreen=abi.function("oy.a",(m,a)->{((OriginalUiActivity)activity).showScreen();return abi.unit;});
        Object onPip=abi.function("oy.a",(m,a)->{((OriginalUiActivity)activity).enterPip();return abi.unit;});
        Object voiceLevel=abi.function("oy.a",(m,a)->0f);
        Object noArg=abi.function("oy.c",(m,a)->{pending();return abi.unit;});
        Object foreground=abi.composable(0x1a8a7133,"oy.g",(m,a)->abi.unit);
        Object background=abi.composable(0x1a8a7134,"oy.g",(m,a)->abi.unit);
        Object bounds=abi.make("yr.r",0f,0f);
        args=new Object[]{null,abi.make("qr.a"),voiceLevel,source,onboarding,nudges,camera,dispatch,memory,review,scene,onSettings,onDiary,noAction,noArg,onScreen,onPip,noAction,noAction,foreground,bounds,null,background,null,0,0};
        screen=abi.method("gf.b","c","mr.r0","qr.a","oy.a","fu.c","du.a","du.a","pr.f","oy.c","du.a","du.a","du.a","oy.a","oy.a","oy.a","oy.c","oy.a","oy.a","oy.a","oy.a","h3.e","yr.r","n3.q","h3.e","x2.g0","int","int");
        active=new java.lang.ref.WeakReference<>(this);
        updateEntry();
        if(nativeAvailable){
            runtime=new NativeRuntime(activity,new NativeRuntime.Listener(){
                public void status(String text){if(text.contains("失败")||text.contains("错误")||text.contains("超时")){notice(text);releaseEntry("scene_error");}}
                public void loaded(String id){sceneReady=id.equals(config.character);values[2]=sceneReady;if(sceneReady){refreshBackground();updateEntry();}update();}
                public void appearance(String text,boolean busy){if(appearance!=null)appearance.status(text,busy);}
                public void audio(String id,byte[] pcm,boolean first){if(voice!=null)voice.nativeAudio(id,pcm,first);}
                public void speechDone(String id){if(voice!=null)voice.nativeDone(id);}
                public void speechInterrupted(String id){if(voice!=null)voice.nativeInterrupted(id);}
            });
            voice=new VoiceController(activity,new VoiceController.Engine(){public boolean ready(){return runtime!=null&&runtime.canSpeak();}public boolean sceneVisible(){return visible||((OriginalUiActivity)activity).keepSceneActive();}public void pcm(String id,byte[] pcm){runtime.speakPcm(id,pcm);}public boolean streaming(){return true;}public void append(String id,byte[] pcm,boolean first){runtime.appendSpeech(id,pcm,first);}public void complete(String id){runtime.completeSpeech(id);}public void stop(){if(runtime!=null)runtime.interrupt();}},new VoiceController.Listener(){
                public void status(String text){if(closed)return;refreshMicState();if(text.contains("失败")||text.contains("无法")||text.contains("未能")||text.contains("超时"))notice(text);}
                public void transcript(String text){applyTranscript(text,false);}
            });
            liveMic=new LiveMicrophone(new LiveMicrophone.Listener(){
                public void onset(){onLiveSpeechStart();}
                public void partial(String text){onLiveSpeechPartial(text);}
                public void result(String text,boolean automatic){applyTranscript(text,automatic);}
                public void failed(String reason){endContinuous();showLiveCaption(reason,true);}
                public void recognitionFailed(String reason){
                    voice.restoreReplyVolume();
                    finishingVoice=false;
                    voice.discardPreparedReply();
                    boolean possibleEcho=!possiblePlaybackEcho.isEmpty();possiblePlaybackEcho="";
                    showLiveCaption(possibleEcho?"":"这句没听清",true);
                }
                public void stateChanged(){refreshMicState();}
            });
            runtime.select(config.character);voiceLoop.postDelayed(()->{if(!closed)runtime.initialize(((OriginalUiActivity)activity).nativeHost());},32);
        }
    }
    public static void refreshBackground(){
        OriginalConversation current=active.get();
        if(current!=null&&current.runtime!=null)current.runtime.showBackground(TrialMedia.background(current.activity));
    }
    public static void unavailableCamera(){
        OriginalConversation current=active.get();
        if(current==null||current.closed)return;
        new SettingsPage.Builder(current.activity).setSheet().setTitle("摄像头暂不可用")
            .setMessage("阿妮体验版尚未接入视觉 API。").setPositiveButton("确定",null).show();
    }
    private void pending(){Toast.makeText(activity,"此项尚未接入本机引擎",Toast.LENGTH_SHORT).show();}
    private void notice(String text){activity.runOnUiThread(()->{if(closed)return;if(statusToast!=null)statusToast.cancel();statusToast=Toast.makeText(activity,text,Toast.LENGTH_SHORT);statusToast.show();});}
    private void update(){try{if(!closed)abi.set(state,abi.make("mr.r0",values));}catch(Exception e){throw new IllegalStateException("Original conversation state failed",e);}}
    private void message(String text){activity.runOnUiThread(()->{try{if(closed)return;assistantCaption=abi.make("mr.q0",text,true,++reveal);if(!voiceCaptionVisible){values[5]=assistantCaption;update();}}catch(Exception e){throw new IllegalStateException("Original transcript state failed",e);}});}
    private void action(Object event)throws Exception{
        switch(event.getClass().getName()){
            case "mr.v":values[0]=event.getClass().getField("a").get(event);if(!((String)values[0]).trim().isEmpty())cancelWelcome(true);store.draft(config.character,(String)values[0]);update();break;
            case "mr.d0":submit();break;
            case "mr.f0":toggleRecording();break;
            case "mr.x":if(connectionState.equals("d")){if(welcomeNeedsConfig)settingsAction.run();else{welcomeNeedsRetry=false;welcomeReady=false;startWelcome();}break;}cancelWelcome(true);endContinuous();cancel();if(voice!=null)voice.stop();break;
            case "mr.b0":case "mr.c0":break;
            default:pending();
        }
    }
    public static boolean hasKeyboard(Activity a) {
        OriginalConversation c=active.get();
        return c!=null && c.activity==a && !c.closed && c.routeVisible && c.visible;
    }
    public static void keyboardSend(Activity a) {
        OriginalConversation c=active.get();
        if(c!=null && hasKeyboard(a))c.submit();
    }

    private void submit(){
        submit(null);
    }
    private void submit(byte[] image){
        submitQuestion(((String)values[0]).trim(),image,true);
    }
    private void submitQuestion(String question,byte[] image,boolean fromEditor){
        if(question.isEmpty())return;
        voiceLoop.removeCallbacks(retryVoiceTransport);
        cancelWelcome(true);
        final ClientConfig snapshot;final ArrayList<JSONObject> history;final String pair=UUID.randomUUID().toString();
        try{
            config=ConfigStore.load(activity);snapshot=ClientConfig.fromJson(config.json(true));
            String persona=store.persona(snapshot.character);
            if("Ani".equals(snapshot.character)&&persona.trim().isEmpty())persona=AniDefaults.PERSONA;
            if(!fromEditor)persona+="\n现在正在语音通话。闲聊时通常说一两句，用二三十个字接住刚才那句话，给对方留接话的空当。需要解释、讲故事或完成具体请求时按内容充分展开。";
            snapshot.systemPrompt=AniEffectStream.decorate(SpokenPhrases.prompt(persona));
            try(PersonalStore personal=new PersonalStore(activity)){snapshot.sharedContext=personal.shared(snapshot.character);}
            PersonalPolicy p=PersonalPolicy.load(activity);snapshot.memoryToolsEnabled=p.memory&&p.allowed(snapshot);
            JSONObject pending=store.pending(snapshot.character);
            if(!pending.optString("answer").isEmpty()){
                if(fromEditor){if(voice!=null)voice.discardPreparedReply();resolvePending();return;}
                store.append(snapshot.character,pending.getString("id"),pending.getString("question"),
                    pending.getString("answer"),true,pending.getString("reason"),false,(String)values[0]);
                android.util.Log.i("AniVoiceTiming","legacy_pending_voice_archived");
            }
            snapshot.imageJpeg=image;history=store.recent(snapshot.character,Math.max(2,snapshot.contextTurns*2));
            if(!fromEditor)for(int i=history.size()-1;i>0;i-=2){
                if(history.get(i).optBoolean("incomplete")){history.remove(i);history.remove(i-1);}
            }
            snapshot.endpoint();ApiClient.payload(snapshot,history,question);
        }catch(Exception e){if(voice!=null)voice.discardPreparedReply();message(e.getMessage()==null?"本机配置无法读取":e.getMessage());return;}
        if(request!=null)cancel();
        if(voice!=null&&(fromEditor||!voice.hasPreparedReply()))voice.stop();
        final boolean streamingVoice=voice!=null&&routeVisible&&voice.beginReply(!fromEditor);
        ApiClient client=new ApiClient();request=client;activeQuestion=question;activeQuestionFromEditor=fromEditor;final int token=++epoch;
        if(fromEditor)values[0]="";
        else android.util.Log.i("AniLiveMic","voice_turn_submitted draft_present="+!((String)values[0]).isEmpty());
        android.util.Log.i("AniVoiceTiming","model_turn_started");
        update();
        final StringBuilder partial=new StringBuilder();
        ApiClient.Listener listener=new ApiClient.Listener(){
            private final AniEffectStream effects=new AniEffectStream(id->{
                if(runtime!=null && routeVisible && visible)
                    runtime.playAniEffect(id,()->token==epoch);
            });
            private void visibleDelta(String text){
                if(text.isEmpty())return;
                if(partial.length()==0){android.util.Log.i("AniVoiceTiming","model_first_visible_text");if(voiceCaptionVisible)restoreAssistantCaption();}
                partial.append(text);message(partial.toString());
                if(streamingVoice)voice.replyDelta(text);
            }
            public void delta(String text){
                activity.runOnUiThread(()->{if(closed||token!=epoch)return;visibleDelta(effects.accept(text));});
            }
            public void complete(String text){activity.runOnUiThread(()->{if(closed||token!=epoch)return;request=null;
                if(continuous&&!fromEditor&&image==null&&snapshot.stream)voiceTransportAt=android.os.SystemClock.elapsedRealtime();
                android.util.Log.i("AniVoiceTiming","model_turn_completed");
                String clean=AniEffectStream.visibleText(text).trim();
                visibleDelta(effects.tail());
                if(clean.isEmpty()){if(streamingVoice)voice.stop();message("未收到可显示的回复");return;}
                try{PersonalPolicy p=PersonalPolicy.load(activity);boolean memory=snapshot.memoryRequested&&p.memory&&p.allowed(snapshot);store.append(snapshot.character,pair,question,clean,false,"",memory,(String)values[0]);message(clean);if(streamingVoice){if(partial.length()==0)voice.replyDelta(clean);voice.finishReply();}else if(routeVisible && voice!=null){if(visible||((OriginalUiActivity)activity).keepSceneActive())voice.auto(clean);else if(TrialBackground.enabled(activity))voice.autoBackground(clean);}if(!visible)LocalNotifications.reply(activity,snapshot.character);if(memory)PersonalTasks.kick(activity);}
                catch(Exception e){message("保存失败，请保留本页："+clean);}
            });}
            public void incomplete(String text,String reason){activity.runOnUiThread(()->{
                if(closed||token!=epoch)return;
                request=null;
                if(streamingVoice)voice.stop();
                String clean=AniEffectStream.visibleText(text);
                String draft=(String)values[0];
                if(!fromEditor){
                    try{
                        store.append(snapshot.character,pair,question,clean,true,reason,false,draft);
                        android.util.Log.i("AniVoiceTiming","model_incomplete_voice_archived");
                        message("回复未完成，已保留（"+reason+"）\n"+clean);
                        return;
                    }catch(Exception archiveError){
                        message("回复未完成，保存失败，请保留本页\n"+clean);
                        return;
                    }
                }
                String nextDraft=draft.isEmpty()?question:draft;
                store.pending(snapshot.character,pair,question,clean,reason,nextDraft);
                values[0]=nextDraft;
                update();
                message("回复未完成，已暂存（"+reason+"）\n"+clean);
            });}
            public void error(String text){activity.runOnUiThread(()->{if(closed||token!=epoch)return;request=null;if(streamingVoice)voice.stop();if(fromEditor&&((String)values[0]).isEmpty())values[0]=question;store.draft(snapshot.character,(String)values[0]);update();message(text);});}
        };
        new Thread(()->{
            if(!fromEditor&&image==null)client.executeVoice(snapshot,history,question,listener);
            else client.execute(snapshot,history,question,listener);
        },"original-ui-own-api").start();
    }
    private void resolvePending()throws Exception{
        final String character=config.character;final JSONObject pending=store.pending(character);
        new SettingsPage.Builder(activity).setSheet().setTitle("上一条回复尚未完成")
            .setMessage(pending.optString("answer")+"\n\n可保存为未完成，或保存后继续生成。")
            .setNegativeButton("返回",null)
            .setNeutralButton("保存为未完成",(d,w)->savePending(character,pending,false))
            .setPositiveButton("继续生成",(d,w)->savePending(character,pending,true)).show();
    }
    private void savePending(String character,JSONObject pending,boolean resume){
        if(closed||!character.equals(config.character))return;
        try{
            String remainingDraft=(String)values[0];boolean hasNextDraft=!remainingDraft.isEmpty()&&!remainingDraft.equals(pending.getString("question"));
            store.append(character,pending.getString("id"),pending.getString("question"),pending.getString("answer"),true,pending.optString("reason"),false,remainingDraft);
            store.discardPending(character);
            if(resume){values[0]="请继续完成下面尚未写完的回复，不要重复已写的内容。\n\n原问题：\n"+pending.getString("question")+"\n\n已写的回复：\n"+pending.getString("answer");store.draft(character,(String)values[0]);update();submit();if(hasNextDraft){values[0]=remainingDraft;store.draft(character,remainingDraft);update();}}
            else message("已保存为未完成；可以继续发送新问题");
        }catch(Exception e){message("未完成回复处理失败，请保留本机数据");}
    }
    private void cancel(){epoch++;ApiClient c=request;request=null;if(c!=null){new Thread(c::cancel,"original-ui-cancel").start();if(activeQuestionFromEditor&&((String)values[0]).isEmpty())values[0]=activeQuestion;store.draft(config.character,(String)values[0]);update();}}
    public void selectCharacter(String id)throws Exception{
        endContinuous();
        if(appearance!=null){appearance.close();appearance=null;}
        if(!Arrays.asList(CharacterCatalog.IDS).contains(id))throw new IllegalArgumentException("Unknown local role");
        if(runtime!=null&&!CharacterCatalog.available(activity,id))throw new Exception("此角色资源尚未安装");
        if(request==null)store.draft(config.character,(String)values[0]);cancel();if(voice!=null)voice.stop();config.character=id;ConfigStore.character(activity,id);values[0]=store.draft(id);values[2]=false;
        ArrayList<JSONObject> last=store.recent(id,1);message(last.isEmpty()?"开始和我聊聊吧。":last.get(0).optString("content"));if(runtime!=null)runtime.select(id);else Toast.makeText(activity,"阿妮场景尚未载入",Toast.LENGTH_SHORT).show();update();
    }
    private boolean speechOutputActive(){
        long now=android.os.SystemClock.elapsedRealtime();
        if(voice!=null&&voice.isPlaying()){lastOutputAt=now;return true;}
        return lastOutputAt!=0&&now-lastOutputAt<250;
    }
    private void beginContinuous(){
        continuous=true;
        prepareLiveVoiceTransport(true);
    }
    private void onLiveSpeechStart(){
        if(closed||(!continuous&&!finishingVoice))return;
        voiceLoop.removeCallbacks(retryVoiceTransport);
        prepareLiveVoiceTransport(true);
        speechConfirmed=false;
        interruptionCandidate="";
        possiblePlaybackEcho=speechOutputActive()?PlaybackSpeechText.normalized(voice.audibleReplyText()):"";
        if(!possiblePlaybackEcho.isEmpty())voice.listenOverReply();
        if(request==null&&possiblePlaybackEcho.isEmpty())voice.prepareSpokenReply();
    }
    private void prepareLiveVoiceTransport(boolean retryOnFailure){
        long now=android.os.SystemClock.elapsedRealtime();
        if(!continuous||voiceTransport!=null||request!=null||!config.stream||config.key.isEmpty()
            ||(voiceTransportAt!=0&&now-voiceTransportAt<VOICE_TRANSPORT_REFRESH_MS))return;
        if(!retryOnFailure)android.util.Log.i("AniVoiceTiming","model_transport_probe_retry");
        ApiClient client=new ApiClient();voiceTransport=client;
        ClientConfig selected=config;
        new Thread(()->{
            boolean warmed=client.prepareVoiceTransport(selected,!retryOnFailure);
            voiceLoop.post(()->{
                if(voiceTransport!=client)return;
                voiceTransport=null;
                if(warmed)voiceTransportAt=android.os.SystemClock.elapsedRealtime();
                else if(retryOnFailure&&continuous&&request==null)voiceLoop.postDelayed(retryVoiceTransport,160);
            });
        },"ani-model-transport-warm").start();
    }
    private void acceptLiveSpeech(){
        if(speechConfirmed)return;
        speechConfirmed=true;
        cancelWelcome(true);
        if(request!=null){
            epoch++;
            ApiClient interrupted=request;
            request=null;
            store.draft(config.character,(String)values[0]);
            new Thread(interrupted::cancel,"ani-interrupt-request").start();
        }
        if(voice!=null){if(!voice.hasPreparedReply())voice.stop();voice.prepareSpokenReply();}
    }
    private void onLiveSpeechPartial(String text){
        if(!continuous&&!finishingVoice)return;
        if(!speechConfirmed){
            String words=PlaybackSpeechText.normalized(text);
            if(possiblePlaybackEcho.isEmpty()&&speechOutputActive())possiblePlaybackEcho=PlaybackSpeechText.normalized(voice.audibleReplyText());
            if(!possiblePlaybackEcho.isEmpty()){
                if(words.length()<3){interruptionCandidate="";return;}
                if(PlaybackSpeechText.matches(words,possiblePlaybackEcho)){
                    interruptionCandidate="";voice.restoreReplyVolume();return;
                }
                voice.listenOverReply();
                if(interruptionCandidate.isEmpty()||!words.startsWith(interruptionCandidate)) {interruptionCandidate=words;return;}
                if(words.length()==interruptionCandidate.length())return;
                if(!speechConfirmed)android.util.Log.i("AniLiveMic","barge_in_confirmed");
            }else if(words.length()<3)return;
            acceptLiveSpeech();
        }
        showLiveCaption(text,false);
    }
    private void showLiveCaption(String text,boolean finalText){
        if(closed||!visible||!routeVisible)return;
        voiceLoop.removeCallbacks(clearVoiceCaption);
        if(text.isEmpty()){restoreAssistantCaption();return;}
        try{
            if(!voiceCaptionVisible)voiceCaptionReveal=++reveal;
            voiceCaptionVisible=true;
            values[5]=abi.make("mr.q0",text,true,voiceCaptionReveal);
            update();
        }catch(Exception e){throw new IllegalStateException("Original voice transcript failed",e);}
        if(finalText)voiceLoop.postDelayed(clearVoiceCaption,2200);
    }
    private void restoreAssistantCaption(){
        voiceLoop.removeCallbacks(clearVoiceCaption);
        if(!voiceCaptionVisible)return;
        voiceCaptionVisible=false;
        values[5]=assistantCaption;
        update();
    }
    private void refreshMicState(){
        if(closed)return;
        values[3]=!continuous&&(voice==null||!voice.isRecording());
        update();
    }
    private void applyTranscript(String text,boolean automatic){
        if(closed)return;
        String transcript=text.trim();
        if(transcript.isEmpty()){notice("未识别到文字");return;}
        if(automatic){
            boolean accept=continuous||finishingVoice;
            finishingVoice=false;
            if(!accept||!routeVisible)return;
            if(!possiblePlaybackEcho.isEmpty()){
                boolean echo=PlaybackSpeechText.matches(PlaybackSpeechText.normalized(transcript),possiblePlaybackEcho);
                possiblePlaybackEcho="";
                if(echo){voice.restoreReplyVolume();android.util.Log.i("AniLiveMic","playback_echo_filtered");showLiveCaption("",false);return;}
                android.util.Log.i("AniLiveMic","barge_in_confirmed");
            }
            acceptLiveSpeech();
            showLiveCaption(transcript,true);
            submitQuestion(transcript,null,false);
            return;
        }
        String draft=(String)values[0];
        boolean hasDraft=!draft.trim().isEmpty();
        values[0]=hasDraft?draft+"\n"+transcript:transcript;
        store.draft(config.character,(String)values[0]);
        refreshMicState();
        if(hasDraft){notice("识别文字已追加到草稿，请确认后发送");}
        else notice("识别完成，请确认文字后发送");
    }
    private void toggleRecording(){toggleLive(activity);}
    public void permissions(int requestCode,int[] results){
        if(requestCode==68){
            permissionPending=false;
            if(results.length>0&&results[0]==android.content.pm.PackageManager.PERMISSION_GRANTED)toggleLive(activity);
            else notice("未获麦克风许可，实时语音未开启");
        }
    }
    public static void preview(Activity activity,VoiceConfig.Endpoint endpoint,String text){OriginalConversation current=active.get();if(current==null||current.activity!=activity||current.voice==null){Toast.makeText(activity,"角色语音尚未就绪",Toast.LENGTH_SHORT).show();return;}current.voice.speak(endpoint,text);}
    public static void stopCurrent(Activity activity){OriginalConversation c=active.get();if(c!=null&&c.activity==activity){c.endContinuous();c.cancel();if(c.voice!=null)c.voice.stop();}}
    public static void showAppearance(Activity activity){OriginalConversation c=active.get();if(c==null||c.activity!=activity||c.runtime==null){Toast.makeText(activity,"阿妮场景尚未载入",Toast.LENGTH_SHORT).show();return;}try{if(c.appearance!=null)c.appearance.close();c.appearance=new OriginalAppearance(activity,c.runtime,c.config.character);c.appearance.show();}catch(Exception e){Toast.makeText(activity,"外观目录无法读取",Toast.LENGTH_SHORT).show();}}
    public static void sendFrame(Activity activity,byte[] jpeg,String question){OriginalConversation c=active.get();if(c==null||c.activity!=activity)return;try{if(c.request!=null||!c.store.pending(c.config.character).optString("answer").isEmpty()){Toast.makeText(activity,"请先完成或处理当前回复，截图未发送",Toast.LENGTH_SHORT).show();return;}c.values[0]=question;c.store.draft(c.config.character,question);c.update();c.submit(jpeg);}catch(Exception e){Toast.makeText(activity,"本机会话无法读取，截图未发送",Toast.LENGTH_SHORT).show();}}
    public static void openRole(Activity activity,String role)throws Exception{OriginalConversation c=active.get();if(c!=null&&c.activity==activity&&!c.config.character.equals(role))c.selectCharacter(role);LocalNotifications.clear(activity,role);}
    public void shown(boolean shown){routeVisible=shown;updateEntry();if(shown){startWelcome();presentWelcome();}else cancelWelcome(false);if(runtime==null)return;if(!shown){endContinuous();if(voice!=null)voice.stop();refreshMicState();}runtime.lifecycle("onResume");runtime.windowFocus(true);}
    public static void stopBackgroundSession(){
        OriginalConversation c=active.get();
        if(c!=null){c.endContinuous();c.cancel();if(c.voice!=null)c.voice.stop();}
    }
    static void backgroundUnavailable(){
        OriginalConversation c=active.get();
        if(c!=null&&!c.visible&&!((OriginalUiActivity)c.activity).keepSceneActive())c.endContinuous();
    }
    public void lifecycle(String method){
        boolean floating=((OriginalUiActivity)activity).keepSceneActive();
        boolean background=TrialBackground.enabled(activity);
        if(method.equals("onResume")){
            visible=true;
            startWelcome();presentWelcome();
            if(background)TrialBackground.start(activity,continuous);
            PersonalTasks.initialize(activity);PersonalTasks.kick(activity);
            LocalNotifications.clear(activity,config.character);
        }
        boolean leaving=method.equals("onPause")||method.equals("onStop");
        if(leaving){visible=false;cancelWelcome(false);restoreAssistantCaption();}
        if(runtime!=null && !(leaving&&(floating||background)))runtime.lifecycle(method);
        if(leaving && !floating && !background && voice!=null){
            endContinuous();voice.finishRecording(false);refreshMicState();
            if(method.equals("onStop"))voice.stop();
            update();
        }
    }
    public void focus(boolean focus){if(runtime!=null)runtime.windowFocus(focus||((OriginalUiActivity)activity).keepSceneActive());}
    public void touch(android.view.MotionEvent event){if(runtime!=null)runtime.touch(event);}
    public void compose(Object composer)throws Exception{args[0]=abi.value(state);args[23]=composer;screen.invoke(null,args);}
    public void close(){if(closed)return;endContinuous();cancelWelcome(false);closed=true;voiceLoop.removeCallbacks(entryDeadline);activity.stopService(new android.content.Intent(activity,TrialBackgroundService.class));cancel();if(statusToast!=null)statusToast.cancel();if(appearance!=null)appearance.close();if(voice!=null)voice.close();if(runtime!=null)runtime.detach();store.close();}
}
