package local.animates.trialqa;

import android.app.*;
import android.content.*;
import android.media.AudioTrack;
import android.os.*;
import java.lang.reflect.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicReference;
import local.animates.selfuse.*;
import org.json.*;

public class TrialChecks extends Instrumentation {
    static final String PKG="inc.animation.animate.selfuse.anitrial.validation";
    static final String TEXT="是从什么时候开始决定练这首曲子的？";
    final JSONObject result=new JSONObject();
    Bundle args; Context ctx;
    void ok(String name,boolean yes)throws Exception{result.put(name,yes);if(!yes)throw new Exception(name);}
    @Override public void onCreate(Bundle b){super.onCreate(b);args=b;start();}
    @Override public void onStart(){
        ctx=getTargetContext();String action=args.getString("check","");
        try{
            ok("disposable_uid",PKG.equals(ctx.getPackageName()));
            ConfigStore.importPrivateProvision(ctx); if(new File(ctx.getFilesDir(),"speech-private.json").isFile()) SpeechSecrets.importIfPresent(ctx);
            if(action.equals("db"))database();
            else if(action.equals("persist"))persist();
            else if(action.equals("voice"))voice();
            else if(action.equals("live")||action.equals("barge"))live(action.equals("barge"));
            else if(action.equals("entry"))new EntryChecks(this).run();
            else if(action.equals("retry")||action.equals("duplex")||action.equals("ime")||action.equals("chat")||action.equals("background")||action.equals("pip")||action.equals("effect")||action.equals("visual"))chat(action);
            else throw new IllegalArgumentException();
            result.put("passed",true);
        }catch(Throwable ex){try{result.put("passed",false);result.put("failure",ex.getClass().getSimpleName());
            if(ex.getMessage()!=null && ex.getMessage().matches("[A-Za-z_0-9]{1,80}"))result.put("check",ex.getMessage());
            JSONArray trace=new JSONArray();for(StackTraceElement at:ex.getStackTrace())if(trace.length()<4)trace.put(at.getClassName()+"."+at.getMethodName()+":"+at.getLineNumber());result.put("trace",trace);
        }catch(Exception ignored){}}
        Bundle out=new Bundle();out.putString("checks",result.toString());finish(Activity.RESULT_OK,out);
    }
    void voice()throws Exception{
        VoiceConfig v=VoiceConfig.load(ctx);ok("ani_voice_profile",v.autoSpeak&&v.tts.enabled&&AniDefaults.VOICE.equals(v.tts.voice)&&v.tts.key.length()>8);
        ok("encrypted_voice_key",!ctx.getSharedPreferences("selfuse_voice",0).getAll().toString().contains(v.tts.key));
        ByteArrayOutputStream chunks=new ByteArrayOutputStream();
        SpeechApi.Audio a=new SpeechApi().synthesize(v.tts,TEXT,(b,first)->chunks.write(b));ok("incremental_pcm_exact",Arrays.equals(a.pcm16,chunks.toByteArray()));
        StringBuilder digest=new StringBuilder();for(byte b:MessageDigest.getInstance("SHA-256").digest(a.pcm16))digest.append(String.format(Locale.ROOT,"%02x",b&255));
        result.put("pcm_sha256",digest.toString());result.put("samples",a.pcm16.length/2);
        ok("matches_windows_A",args.getString("expected","").equals(digest.toString()));
        File fixture=new File(ctx.getFilesDir(),"trial-asr.wav");
        try(FileOutputStream f=new FileOutputStream(fixture)){f.write(SpeechApi.wav16(a.pcm16,24000));}
        String transcript;
        try{transcript=new SpeechApi().transcribe(v.stt,fixture);}
        catch(Exception e){result.put("asr_error",String.valueOf(e.getMessage()).replace(v.stt.key,"[redacted]").replaceAll("https?://[^ ]+","[url]"));throw e;}
        result.put("fixture_asr_text",transcript);ok("real_asr_recognized_fixture",transcript.contains("曲子")&&transcript.contains("开始"));
    }
    static Object field(Object x,String n)throws Exception{Field f=x.getClass().getDeclaredField(n);f.setAccessible(true);return f.get(x);}
    void live(boolean barge)throws Exception{
        Activity activity=startActivitySync(new Intent().setComponent(new ComponentName(PKG,
            "local.animates.originalui.OriginalUiActivity")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        Class<?> cc=Class.forName("local.animates.originalui.OriginalConversation",true,ctx.getClassLoader());
        Field active=cc.getDeclaredField("active");active.setAccessible(true);
        Object controller=((java.lang.ref.WeakReference<?>)active.get(null)).get();
        Object mic=field(controller,"liveMic");
        VoiceConfig config=VoiceConfig.load(ctx);
        int before;
        try(ChatStore store=new ChatStore(ctx)){before=store.count("Ani");}
        SpeechApi.Audio wav;
        try(InputStream file=ctx.getAssets().open("selfuse/ani-base.wav")){wav=SpeechApi.parseWav(file.readAllBytes());}
        byte[] twentyFour=wav.mono24kPcm16();
        java.nio.ByteBuffer pcm24=java.nio.ByteBuffer.wrap(twentyFour).order(java.nio.ByteOrder.LITTLE_ENDIAN);
        int count=(twentyFour.length/2)*2/3;
        java.nio.ByteBuffer fixture=java.nio.ByteBuffer.allocate(((count+319)/320*320+320*45)*2).order(java.nio.ByteOrder.LITTLE_ENDIAN);
        for(int i=0;i<count;i++)fixture.putShort(pcm24.getShort((i*3/2)*2));
        Field request=cc.getDeclaredField("request");request.setAccessible(true);
        Field continuous=cc.getDeclaredField("continuous");continuous.setAccessible(true);
        Method fixtureStart=mic.getClass().getDeclaredMethod("startFixture",VoiceConfig.Endpoint.class,byte[].class);
        fixtureStart.setAccessible(true);
        Object voice=field(controller,"voice");
        Object oldAudio=null;
        if(barge){
            Object runtime=field(controller,"runtime");
            Method ready=runtime.getClass().getMethod("canSpeak");long readyEnd=SystemClock.elapsedRealtime()+180000;
            while(!Boolean.TRUE.equals(ready.invoke(runtime))&&SystemClock.elapsedRealtime()<readyEnd)Thread.sleep(100);
            keyboardSend(activity,controller,"阿妮，请用两句话和我聊聊练习一首新曲子时最有意思的地方。",false);
            long until=SystemClock.elapsedRealtime()+90000;
            do{
                Object candidate=field(voice,"playback");
                if(candidate!=null){
                    AudioTrack track=(AudioTrack)field(candidate,"track");
                    if(track!=null&&track.getPlayState()==AudioTrack.PLAYSTATE_PLAYING&&track.getPlaybackHeadPosition()>0){oldAudio=candidate;break;}
                }
                Thread.sleep(20);
            }while(SystemClock.elapsedRealtime()<until);
            ok("real_previous_reply_was_audible",oldAudio!=null);
            try(ChatStore st=new ChatStore(ctx)){before=st.count("Ani");}
        }
        ApiClient previous=barge?(ApiClient)request.get(controller):new ApiClient();
        Object[] values=(Object[])field(controller,"values");
        AtomicReference<Throwable> failure=new AtomicReference<>();
        runOnMainSync(()->{try{
            values[0]="";if(!barge)request.set(controller,previous);continuous.setBoolean(controller,true);
            fixtureStart.invoke(mic,config.stt,fixture.array());
        }catch(Throwable error){failure.set(error);}});
        ok("live_fixture_attached",failure.get()==null);
        long begin=SystemClock.elapsedRealtime(),deadline=begin+12000;
        while((barge?field(voice,"playback")==oldAudio:request.get(controller)==previous)&&SystemClock.elapsedRealtime()<deadline)Thread.sleep(25);
        long interruptedAt=SystemClock.elapsedRealtime()-begin;
        result.put("interrupted_at_ms",interruptedAt);
        ok("speech_onset_interrupts_before_end",(barge?field(voice,"playback")!=oldAudio:request.get(controller)!=previous) && interruptedAt < count*1000L/16000);
        if(barge){
            ok("old_audio_cancelled_on_onset",Boolean.TRUE.equals(field(oldAudio,"cancelled")));
            ok("waiting_for_users_sentence",request.get(controller)==null);
        }
        deadline=SystemClock.elapsedRealtime()+150000;
        while(SystemClock.elapsedRealtime()<deadline){
            try(ChatStore store=new ChatStore(ctx)){
                if(store.count("Ani")>=before+2){
                    List<JSONObject> turn=store.recent("Ani",2);
                    String question=turn.get(0).optString("content");
                    ok("real_live_asr_auto_submits",question.contains("曲子")&&question.contains("开始"));
                    return;
                }
            }
            Thread.sleep(200);
        }
        ok("real_live_asr_auto_submits",false);
    }
    android.view.accessibility.AccessibilityNodeInfo editable(android.view.accessibility.AccessibilityNodeInfo node){
        if(node==null)return null;
        if(node.isEditable()&&node.isVisibleToUser())return node;
        for(int i=0;i<node.getChildCount();i++){
            android.view.accessibility.AccessibilityNodeInfo found=editable(node.getChild(i));
            if(found!=null)return found;
        }
        return null;
    }
    void keyboardSend(Activity activity,Object controller,String question,boolean ime)throws Exception{
        android.view.accessibility.AccessibilityNodeInfo node=null;
        for(int i=0;i<80&&node==null;i++){node=editable(getUiAutomation().getRootInActiveWindow());if(node==null)Thread.sleep(100);}
        ok("original_compose_editor_found",node!=null);
        node.performAction(android.view.accessibility.AccessibilityNodeInfo.ACTION_CLICK);
        node.performAction(android.view.accessibility.AccessibilityNodeInfo.ACTION_FOCUS);
        Bundle text=new Bundle();text.putCharSequence(android.view.accessibility.AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE,question);
        ok("actual_editor_set_text",node.performAction(android.view.accessibility.AccessibilityNodeInfo.ACTION_SET_TEXT,text));
        Class<?> keyboard=Class.forName("local.animates.originalui.TrialKeyboard",true,ctx.getClassLoader());
        Method connected=keyboard.getDeclaredMethod("connected",activity.getClass());
        connected.setAccessible(true);
        AtomicReference<Boolean> attached=new AtomicReference<>(false), synchronizedDraft=new AtomicReference<>(false);
        long timeout=SystemClock.elapsedRealtime()+10000;
        do{
            runOnMainSync(()->{
                try{
                    attached.set((Boolean)connected.invoke(null,activity));
                    synchronizedDraft.set(question.equals(((Object[])field(controller,"values"))[0]));
                }catch(ReflectiveOperationException ignored){}catch(Exception error){throw new IllegalStateException(error);}
            });
            if(attached.get()&&synchronizedDraft.get())break;
            Thread.sleep(50);
        }while(SystemClock.elapsedRealtime()<timeout);
        ok("current_ime_connection_attached",attached.get());
        ok("visible_draft_synced_before_enter",synchronizedDraft.get());
        if(ime){
            new EntryChecks(this).sendByIme(controller,keyboard,countArchive());
            return;
        }
        sendKeyDownUpSync(android.view.KeyEvent.KEYCODE_ENTER);
        timeout=SystemClock.elapsedRealtime()+4000;
        while(question.equals(((Object[])field(controller,"values"))[0])&&SystemClock.elapsedRealtime()<timeout)Thread.sleep(40);
        ok("hardware_enter_consumed_draft",!question.equals(((Object[])field(controller,"values"))[0]));
    }
    int countArchive(){
        try(ChatStore store=new ChatStore(ctx)){return store.count("Ani");}
    }
    void frame(String name)throws Exception{
        android.graphics.Bitmap image=getUiAutomation().takeScreenshot();
        if(image!=null){try(FileOutputStream stream=new FileOutputStream(new File(ctx.getFilesDir(),name+".png"))){
            image.compress(android.graphics.Bitmap.CompressFormat.PNG,100,stream);
        }finally{image.recycle();}}
    }
    void chat(String mode)throws Exception{
        Activity activity=startActivitySync(new Intent().setComponent(new ComponentName(PKG,"local.animates.originalui.OriginalUiActivity")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        Class<?> cc=Class.forName("local.animates.originalui.OriginalConversation",true,ctx.getClassLoader());
        Field active=cc.getDeclaredField("active");active.setAccessible(true);
        Object controller=((java.lang.ref.WeakReference<?>)active.get(null)).get();
        Object runtime=field(controller,"runtime");Object voice=field(controller,"voice");
        Method ready=runtime.getClass().getMethod("canSpeak");
        long deadline=SystemClock.elapsedRealtime()+210000;
        while(!Boolean.TRUE.equals(ready.invoke(runtime))&&SystemClock.elapsedRealtime()<deadline)Thread.sleep(100);
        ok("native_Ani_ready",Boolean.TRUE.equals(ready.invoke(runtime)));
        if(mode.equals("pip")){
            runOnMainSync(()->local.animates.originalui.TrialBackground.setPip(activity,true));
            try(android.os.ParcelFileDescriptor command=getUiAutomation().executeShellCommand("input keyevent KEYCODE_HOME");
                InputStream finish=new android.os.ParcelFileDescriptor.AutoCloseInputStream(command)){
                while(finish.read()!=-1){}
            }
            for(int i=0;i<60&&!activity.isInPictureInPictureMode();i++)Thread.sleep(100);
            ok("android_pinned_activity",activity.isInPictureInPictureMode());return;
        }
        if(mode.equals("visual")){frame("visual-idle-1");Thread.sleep(450);frame("visual-idle-2");}
        boolean background=mode.equals("background");
        if(background)runOnMainSync(()->local.animates.originalui.TrialBackground.setPreference(activity,true));
        boolean duplex=mode.equals("duplex");
        ClientConfig originalConfig=ConfigStore.load(ctx);
        String question=mode.equals("effect")?"阿妮，给我转个圈吧！先做这个动作，然后用一句话回应。":"我练了很久的那首曲子，今天终于一口气弹完了。用一句话和我聊聊。";
        if(mode.equals("retry")){
            VoiceConfig local=VoiceConfig.load(ctx);local.tts.key="";local.tts.base="ws://127.0.0.1:"+args.getString("retryPort");
            local.save(ctx);
        }
        if(duplex){
            ClientConfig fixture=ConfigStore.load(ctx);fixture.key="";fixture.base="http://127.0.0.1:"+args.getString("fixturePort")+"/v1";fixture.model="synthetic-turn";fixture.protocol="default";ConfigStore.save(ctx,fixture);
        }
        int before;try(ChatStore st=new ChatStore(ctx)){before=st.count("Ani");}
        Class<?> bridgeType=Class.forName("inc.animation.sdk.internal.unity.NativeBridge");
        Object bridge=bridgeType.getField("INSTANCE").get(null);
        Class<?> callbackType=Class.forName(bridgeType.getName()+"$Callback");
        java.util.concurrent.ConcurrentMap<String,ByteArrayOutputStream> heard=new java.util.concurrent.ConcurrentHashMap<>();
        java.util.Set<String> inferred=java.util.concurrent.ConcurrentHashMap.newKeySet();
        Object observer=Proxy.newProxyInstance(ctx.getClassLoader(),new Class<?>[]{callbackType},(proxy,method,items)->{
            if(method.getName().equals("hashCode"))return System.identityHashCode(proxy);
            if(method.getName().equals("equals"))return proxy==items[0];
            if(method.getName().equals("onInferenceAudioReady")&&((byte[])items[0]).length>0){
                String id=(String)field(runtime,"nativeSpeechId");if(id!=null&&!id.isEmpty()){
                    inferred.add(id);
                    byte[] chunk=(byte[])items[0];ByteArrayOutputStream copy=heard.computeIfAbsent(id,unused->new ByteArrayOutputStream());
                    synchronized(copy){if(copy.size()+chunk.length<24000*2*90)copy.write(chunk);}
                }
            }
            return null;
        });
        bridgeType.getMethod("registerCallback",callbackType).invoke(bridge,observer);
        keyboardSend(activity,controller,question,mode.equals("ime"));
        if(background)runOnMainSync(()->activity.moveTaskToBack(true));
        long played=0;deadline=SystemClock.elapsedRealtime()+150000;
        while(played<=0&&SystemClock.elapsedRealtime()<deadline){
            Object playback=field(voice,"playback");
            if(playback!=null){AudioTrack track=(AudioTrack)field(playback,"track");if(track!=null)try{if(track.getPlayState()==AudioTrack.PLAYSTATE_PLAYING)played=Integer.toUnsignedLong(track.getPlaybackHeadPosition());}catch(IllegalStateException ignored){}}
            Thread.sleep(30);
        }
        result.put("first_played_frames",played);
        result.put("inference_speech_ids_seen",inferred.size());
        result.put("chat_provider_still_running",field(controller,"request")!=null);
        try(ChatStore log=new ChatStore(ctx)){result.put("completed_turns_added",(log.count("Ani")-before)/2);}
        if(played==0){
            Object subtitle=((Object[])field(controller,"values"))[5];
            for(Field f:subtitle.getClass().getDeclaredFields()){
                if(f.getType()==String.class&&!java.lang.reflect.Modifier.isStatic(f.getModifiers())){
                    f.setAccessible(true);result.put("synthetic_test_subtitle",String.valueOf(f.get(subtitle)));break;
                }
            }
        }
        if(duplex){
            ok("played_before_model_final",played>0&&field(controller,"request")!=null);
            try(java.io.InputStream done=new java.net.URL("http://127.0.0.1:"+args.getString("fixturePort")+"/release").openStream()){done.read();}
        }
        if(!background){
            ok("through_unity_inference",!inferred.isEmpty());
            for(int i=0;i<3;i++){frame(mode+"-speaking-"+i);Thread.sleep(180);}
        }
        deadline=SystemClock.elapsedRealtime()+20000;
        try(ChatStore st=new ChatStore(ctx)){while(st.count("Ani")<before+2&&SystemClock.elapsedRealtime()<deadline)Thread.sleep(100);}
        try(ChatStore st=new ChatStore(ctx)){ok("user_and_model_reply_archived",st.count("Ani")==before+2);List<JSONObject> rows=st.recent("Ani",2);if(mode.equals("ime")){String input=rows.get(0).optString("content");ok("ime_archived_committed_candidate_and_paste",input.contains("你好")&&input.contains("固定第二行")&&input.contains("固定第三行"));}result.put("synthetic_turn_reply",rows.get(1).optString("content"));}
        if(!background&&!duplex&&!mode.equals("effect")){
            long drain=SystemClock.elapsedRealtime()+30000;
            while(field(voice,"playback")!=null&&SystemClock.elapsedRealtime()<drain)Thread.sleep(60);
            ByteArrayOutputStream copy=heard.values().stream().max(java.util.Comparator.comparingInt(ByteArrayOutputStream::size)).orElse(null);
            ok("native_pcm_for_typed_reply",copy!=null&&copy.size()>4800);
            synchronized(copy){try(FileOutputStream f=new FileOutputStream(new File(ctx.getFilesDir(),"typed-reply.wav"))){
                f.write(SpeechApi.wav16(copy.toByteArray(),24000));
            }}
        }
        if(duplex)ConfigStore.save(ctx,originalConfig);
        if(mode.equals("effect")){
            int pid=android.os.Process.myPid();
            try(android.os.ParcelFileDescriptor output=getUiAutomation().executeShellCommand(
                    "logcat -d --pid="+pid+" -s SelfUseAniEffect:I");
                InputStream stream=new android.os.ParcelFileDescriptor.AutoCloseInputStream(output)){
                String log=new String(stream.readAllBytes(),StandardCharsets.UTF_8);
                ok("real_model_spin_dispatched_to_native",log.contains("Effect dispatched: spin"));
            }
            try(ChatStore st=new ChatStore(ctx)){
                String reply=st.recent("Ani",2).get(1).optString("content");
                ok("effect_tag_excluded_from_archive",!reply.contains("<effect")&&!reply.trim().isEmpty());
            }
        }
        if(background)ok("background_without_focus",!activity.hasWindowFocus()&&local.animates.originalui.TrialBackground.enabled(activity));result.put("frames_played",played);ok("reply_AudioTrack_played",played>0);
    }
    void database()throws Exception{
        ClientConfig cfg=ConfigStore.load(ctx);ok("real_chat_profile",cfg.key.length()>8&&cfg.character.equals("Ani"));
        JSONObject payload=ApiClient.payload(cfg,Collections.emptyList(),"固定验证");
        ok("Ani_prompt_in_actual_payload",payload.getJSONArray("messages").getJSONObject(0).getString("content").equals(AniDefaults.PERSONA));
        PersonalPolicy policy=PersonalPolicy.load(ctx);ok("generation_and_sharing_off_by_default",!policy.memory&&!policy.diary&&!policy.share);
        String question="请帮我长期记住，我的节拍器叫石榴钟，我最喜欢练三拍子。";
        policy.memory=true;policy.diary=true;policy.save(ctx,cfg);
        cfg.memoryToolsEnabled=true;
        StringBuilder reply=new StringBuilder();StringBuilder problem=new StringBuilder();
        new ApiClient().execute(cfg,Collections.emptyList(),question,new ApiClient.Listener(){
            public void delta(String t){}
            public void complete(String t){reply.append(t);}
            public void error(String message){problem.append(message);}
        });
        result.put("tool_error",problem.toString());result.put("complete_without_queue",reply.length()>0&&!cfg.memoryRequested);ok("explicit_request_queued_on_complete",cfg.memoryRequested&&reply.length()>0);
        String id=UUID.randomUUID().toString();
        try(ChatStore st=new ChatStore(ctx)){
            int archiveBefore=st.count("Ani");
            st.append("Ani",id,question,reply.toString(),false,"",cfg.memoryRequested);
            // Simulate an elapsed day while preserving the isolated archive's chronological order.
            st.getWritableDatabase().execSQL("UPDATE messages SET created_ms=created_ms-? WHERE character=?",new Object[]{3L*86400000,"Ani"});
            st.append("Ani",id,"同一轮重试","重试",false,"",true);
            ok("archived_once",st.count("Ani")==archiveBefore+2 && st.recent("Ani",2).get(0).optString("content").contains("石榴钟"));
        }
        policy.memory=true;policy.diary=true;policy.save(ctx,cfg);
        CountDownLatch done=new CountDownLatch(1);ok("worker_ran",PersonalTasks.run(ctx,done::countDown)&&done.await(240,TimeUnit.SECONDS));
        try(PersonalStore ps=new PersonalStore(ctx)){
            JSONArray ms=ps.entries("Ani","memory"),ds=ps.entries("Ani","diary");
            result.put("job_states",ps.jobs("Ani"));ok("model_memory_and_diary_saved",ms.length()>0&&ds.length()>0);
            ok("grounded_records",ms.toString().contains("三拍")||ms.toString().contains("石榴"));ok("dated_diary",ds.getJSONObject(0).optString("day").matches("[0-9]{4}-[0-9]{2}-[0-9]{2}"));
            ok("private_by_default",ps.shared("Ani").isEmpty());policy.share=true;policy.save(ctx,cfg);ok("per_item_permission_needed",ps.shared("Ani").isEmpty());
            JSONObject m=ms.getJSONObject(0);String mid=m.getString("id");
            ps.save("Ani","memory",mid,m.getString("title"),m.getString("body"),m.getString("mood"),true,m.getLong("revision"));
            ok("approved_memory_available",ps.shared("Ani").contains(m.getString("body")));
            ps.save("Ani","memory",mid,"修订测试","虚构的修订记忆","love",true);
            ok("editing_revokes_sharing",ps.shared("Ani").isEmpty());
            ps.markRead("Ani",ds.getJSONObject(0).getString("id"));
            String temp=ps.save("Ani","memory",null,"删除测试","临时虚构条目","love",false);
            ps.delete("Ani",temp);ok("deleted_entry_hidden",!ps.entries("Ani","memory").toString().contains(temp));
        }
        policy.memory=false;policy.diary=false;policy.share=false;policy.save(ctx,cfg);
    }
    void persist()throws Exception{
        try(ChatStore st=new ChatStore(ctx);PersonalStore ps=new PersonalStore(ctx)){
            ok("archive_survives_restart",st.count("Ani")>=2);
            ok("memory_edit_survives_restart",ps.entries("Ani","memory").toString().contains("虚构的修订记忆"));
            ok("diary_read_survives_restart",ps.entries("Ani","diary").getJSONObject(0).getLong("read_ms")>0);
        }
    }
}
