package local.animates.trialqa;

import android.app.Activity;
import android.app.Instrumentation;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.media.AudioTrack;
import android.os.Bundle;
import android.os.SystemClock;
import android.util.Log;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.lang.ref.WeakReference;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.lang.reflect.Proxy;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.util.Arrays;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicReference;
import local.animates.selfuse.*;
import org.json.JSONArray;
import org.json.JSONObject;

/** Drives only a disposable Ani validation UID. Audio comes from synthetic PCM, not the user's mic. */
public final class VoiceLatencyAndroid extends Instrumentation {
    private static final String PACKAGE = "inc.animation.animate.selfuse.anitrial.validation";
    private static final String OLD_PENDING_PAIR = "qa-legacy-pending";
    private Bundle options;

    @Override public void onCreate(Bundle bundle) { super.onCreate(bundle);options=bundle;start(); }

    @Override public void onStart() {
        JSONObject receipt=new JSONObject();
        Bundle result=new Bundle();
        Context context=getTargetContext();
        String window=options.getString("window","1");
        try {
            if (!PACKAGE.equals(context.getPackageName())) throw new IllegalStateException("wrong_test_uid");
            receipt.put("traceWindow",window);
            ConfigStore.importPrivateProvision(context);
            SpeechSecrets.importIfPresent(context);
            try(ChatStore store=new ChatStore(context)){
                store.clear("Ani");
                receipt.put("initialChatRows",store.count("Ani"));
                if("1".equals(options.getString("legacy_pending_probe","0"))){
                    store.pending("Ani",OLD_PENDING_PAIR,"固定旧问题","固定遗留未完回复","输出达到上限（length）","保留编辑草稿");
                }
            }
            measure(context,receipt);
        } catch (Throwable error) {
            try {
                receipt.put("failure",error.getClass().getSimpleName());
                if(error.getMessage()!=null&&error.getMessage().matches("[a-z_]{1,50}"))receipt.put("stage",error.getMessage());
            } catch(Exception ignored) {}
        }
        try {
            saveReceipt(context,receipt);
            result.putString("bench_window",window);
            finish(Activity.RESULT_OK,result);
        } catch(Exception error) {
            result.putString("bench_failure",error.getClass().getSimpleName());
            finish(Activity.RESULT_CANCELED,result);
        }
    }

    private static void saveReceipt(Context context,JSONObject receipt)throws Exception {
        if(!PACKAGE.equals(context.getPackageName()))throw new IllegalStateException("wrong_test_uid");
        var directory=context.getFilesDir().toPath();
        var temporary=directory.resolve("latency-results.json.tmp");
        Files.write(temporary,receipt.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8));
        Files.move(temporary,directory.resolve("latency-results.json"),
            StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);
    }

    private void measure(Context context,JSONObject receipt)throws Exception {
        int count=Integer.parseInt(options.getString("turns","8"));
        int idleSeconds=Integer.parseInt(options.getString("idle","60"));
        String window=options.getString("window","1");
        boolean legacyPendingProbe="1".equals(options.getString("legacy_pending_probe","0"));
        boolean personaProbe="1".equals(options.getString("persona_probe","0"));
        boolean nativeWarmProbe="1".equals(options.getString("native_warm_probe","0"));
        boolean audioGapProbe="1".equals(options.getString("audio_gap_probe","0"));
        boolean pcmPrefixProbe="1".equals(options.getString("pcm_prefix_probe","0"));
        boolean pcmReserveProbe="1".equals(options.getString("pcm_reserve_probe","0"));
        boolean entryOnlyProbe="1".equals(options.getString("entry_only_probe","0"));
        VoiceConfig voiceConfig=VoiceConfig.load(context);
        if("1".equals(options.getString("onset_probe","0"))){
            receipt.put("configuredTemperature",ConfigStore.load(context).temperature);
            receipt.put("configuredMaxTokens",ConfigStore.load(context).maxTokens);
        }
        int reserveOverride=Integer.parseInt(options.getString("audio_reserve_ms","-1"));
        if(reserveOverride>=0){
            voiceConfig.audioReserveMs=reserveOverride;
            voiceConfig.save(context);
            if(VoiceConfig.load(context).audioReserveMs!=reserveOverride)throw new IllegalStateException("reserve_not_applied");
            receipt.put("audioReserveOverrideMs",reserveOverride);
        }
        if(!nativeWarmProbe&&!audioGapProbe&&!pcmPrefixProbe&&!pcmReserveProbe&&!entryOnlyProbe
            &&(!voiceConfig.stt.enabled||voiceConfig.stt.key.isEmpty()||voiceConfig.tts.key.isEmpty()||ConfigStore.load(context).key.isEmpty()))
            throw new IllegalStateException("test_routes_missing");
        int loopbackPort=Integer.parseInt(options.getString("asr_loopback_port","0"));
        VoiceConfig.Endpoint recognition=voiceConfig.stt;
        if(loopbackPort>0){
            recognition.base="ws://127.0.0.1:"+loopbackPort;
            recognition.key="latency-qa-fixture";
        }
        byte[] fixture=entryOnlyProbe?null:Files.readAllBytes(new File(context.getFilesDir(),"latency-input.pcm").toPath());
        byte[] alternate=entryOnlyProbe?null:Files.readAllBytes(new File(context.getFilesDir(),"latency-alternate.pcm").toPath());
        if(!entryOnlyProbe&&(fixture.length<6400||alternate.length<6400||fixture.length%640!=0||alternate.length%640!=0))
            throw new IllegalStateException("invalid_pcm_fixture_bytes");
        Log.i("AniLatencyQA","entry_start "+window);
        long launch=SystemClock.elapsedRealtime();
        Activity activity=startActivitySync(new Intent().setComponent(new ComponentName(PACKAGE,
            "local.animates.originalui.OriginalUiActivity")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        Class<?> type=Class.forName("local.animates.originalui.OriginalConversation",true,context.getClassLoader());
        Field active=field(type,"active");
        AtomicReference<Object> current=new AtomicReference<>();
        while(current.get()==null&&SystemClock.elapsedRealtime()-launch<90000){
            onUi(()->current.set(((WeakReference<?>)active.get(null)).get()));
            if(current.get()==null)Thread.sleep(50);
        }
        Object conversation=current.get();
        if(conversation==null)throw new IllegalStateException("conversation_not_ready");
        Method cancelWelcome=type.getDeclaredMethod("cancelWelcome",boolean.class); cancelWelcome.setAccessible(true);
        onUi(() -> cancelWelcome.invoke(conversation,true));
        Object voice=field(type,"voice").get(conversation);
        Object runtime=field(type,"runtime").get(conversation);
        Method nativeReady=runtime.getClass().getMethod("canSpeak");
        Field cover=field(activity.getClass(),"connectionCover"), visible=field(type,"routeVisible");
        AtomicBoolean ready=new AtomicBoolean();
        while(!ready.get()&&SystemClock.elapsedRealtime()-launch<90000){
            onUi(()->ready.set(Boolean.TRUE.equals(nativeReady.invoke(runtime))
                &&visible.getBoolean(conversation)&&cover.get(activity)==null));
            if(!ready.get())Thread.sleep(50);
        }
        if(!ready.get())throw new IllegalStateException("native_scene_not_ready");
        receipt.put("nativeSceneMs",SystemClock.elapsedRealtime()-launch);
        Log.i("AniLatencyQA","entry_ready "+window);
        if(entryOnlyProbe){onUi(activity::finish);return;}
        if(nativeWarmProbe){
            try{receipt.put("nativeWarmProbe",measureNativeWarm(runtime,fixture));}
            finally{onUi(activity::finish);}
            return;
        }
        if(audioGapProbe){
            try{receipt.put("initialPcmGapProbe",measureInitialPcmGap(voice));}
            finally{onUi(activity::finish);}
            return;
        }
        if(pcmPrefixProbe||pcmReserveProbe){
            try{receipt.put(pcmReserveProbe?"pcmReserveProbe":"pcmPrefixProbe",measurePcmPrefix(voice,voiceConfig,runtime,pcmReserveProbe));}
            finally{onUi(activity::finish);}
            return;
        }
        Object microphone=field(type,"liveMic").get(conversation);
        Field enabled=field(type,"continuous"), playback=field(voice.getClass(),"playback");
        Field busyRequest=field(type,"request");
        Method begin=microphone.getClass().getDeclaredMethod("startFixture",VoiceConfig.Endpoint.class,byte[].class);
        begin.setAccessible(true);
        if("1".equals(options.getString("duplex_probe","0"))){
            try{receipt.put("duplexCallbackProbe",measureDuplexCallbacks(context,conversation,voice,microphone,
                recognition,fixture,begin,enabled,playback,busyRequest));}
            finally{onUi(activity::finish);}
            return;
        }
        Method stop=voice.getClass().getMethod("stop");
        AtomicBoolean requesting=new AtomicBoolean();
        AtomicReference<PcmOnset> observing=new AtomicReference<>();
        boolean onsetProbe="1".equals(options.getString("onset_probe","0"));
        if(onsetProbe){
            observeNativeOnsets(runtime,observing);
            observeSceneInput(voice,observing);
        }
        int originalPosition=Integer.parseInt(options.getString("conversation_position","-1"));
        JSONArray corpus=originalPosition<0?null:new JSONArray(new String(
            Files.readAllBytes(new File(context.getFilesDir(),"conversation.json").toPath()),java.nio.charset.StandardCharsets.UTF_8));
        JSONArray rows=new JSONArray();receipt.put("rows",rows);
        for(int i=1;i<=count;i++){
            JSONObject row=new JSONObject().put("turn",i);
            if(i==count&&i>1&&idleSeconds>0){
                long beforeIdle=SystemClock.elapsedRealtime();
                Thread.sleep(idleSeconds*1000L);
                row.put("idleBeforeMs",SystemClock.elapsedRealtime()-beforeIdle);
            }
            rows.put(row);
            int expected;
            try(ChatStore store=new ChatStore(context)){
                if(personaProbe)store.persona("Ani",i==1?"":"仅用于隔离验收的自定义人物设定。");
                expected=store.count("Ani")+2;
                if(legacyPendingProbe&&i==1)expected+=2;
            }
            int sample=corpus==null||i==originalPosition+1||i==originalPosition+2?-1:
                i<=originalPosition?i-1:i-3;
            if(sample>=0)row.put("conversationSample",sample);
            byte[] pcm=sample>=0?Files.readAllBytes(new File(context.getFilesDir(),"spoken-"+sample+".pcm").toPath()):
                i%2==0?alternate:fixture;
            if(onsetProbe)observing.set(new PcmOnset());
            long beginMs=SystemClock.elapsedRealtime();
            String marker=window+":"+i;
            Log.i("AniLatencyQA","turn_start "+marker);
            onUi(() -> {
                if(!enabled.getBoolean(conversation)){
                    try{
                        Method open=type.getDeclaredMethod("beginContinuous");
                        open.setAccessible(true);
                        open.invoke(conversation);
                    }catch(NoSuchMethodException earlierBuild){enabled.setBoolean(conversation,true);}
                }
                begin.invoke(microphone,recognition,pcm);
            });
            AudioTrack track=null;
            Field audibleField=null,nativeDoneField=null;
            long first=-1,firstAudible=-1;
            int underruns=0;
            JSONArray underrunEvents=new JSONArray();
            int persisted=0;
            boolean archivedIncomplete=false;
            boolean outputFinished=false;
            long lastCursorAdvance=-1,maxHead=0;
            long nextArchiveCheck=2000;
            while(true){
                long elapsed=SystemClock.elapsedRealtime()-beginMs;
                // The reply may legitimately last longer than the first-sound deadline.
                if(first<0?elapsed>=35000:elapsed-first>=90000||elapsed-lastCursorAdvance>=12000)break;
                int nextSampleMs=first<0?15:8;
                Object output=playback.get(voice);
                if(output!=null){
                    Field trackField=field(output.getClass(),"track");
                    AudioTrack playing=(AudioTrack)trackField.get(output);
                    if(playing!=null){
                        try{
                            if(playing!=track){
                                track=playing;
                                try{audibleField=field(output.getClass(),"firstAudibleFrame");}
                                catch(NoSuchFieldException earlierCandidate){audibleField=null;}
                                nativeDoneField=field(output.getClass(),"done");
                                row.put("trackBufferFrames",playing.getBufferSizeInFrames());
                                if(android.os.Build.VERSION.SDK_INT>=31)row.put("trackStartThresholdFrames",playing.getStartThresholdInFrames());
                            }
                            // Pair a newly observed counter value with a fresh cursor, before
                            // reflection or logging can span the final hardware buffer update.
                            int countUnderrun=playing.getUnderrunCount();
                            long head=Integer.toUnsignedLong(playing.getPlaybackHeadPosition());
                            boolean running=playing.getPlayState()==AudioTrack.PLAYSTATE_PLAYING;
                            // Playback clears its volatile track BEFORE stop() resets the
                            // cursor. Do not pair a reset position with a pre-stop count.
                            // Keep the raw count so an unlocated event still fails unless
                            // the writer's two terminal samples locate it at the last frame.
                            if(head==0&&maxHead>0&&trackField.get(output)!=playing){
                                row.put("resetTrackCounter",countUnderrun);
                                underruns=Math.max(underruns,countUnderrun);
                                continue;
                            }
                            if(head>maxHead){maxHead=head;lastCursorAdvance=elapsed;}
                            if(first<0&&running&&head>0){first=elapsed;nextSampleMs=8;Log.i("AniLatencyQA","first_played_frame "+marker);}
                            if(firstAudible<0&&running&&audibleField!=null){
                                long frame=audibleField.getLong(output);
                                if(frame>=0&&head>frame){
                                    firstAudible=elapsed;
                                    row.put("firstSpeechFrameIndex",frame);
                                    Log.i("AniLatencyQA","first_audible_frame "+marker);
                                }
                            }
                            if(countUnderrun>underruns){
                                underrunEvents.put(new JSONObject().put("msFromFixtureStart",elapsed).put("headFrames",head)
                                    .put("delta",countUnderrun-underruns)
                                    .put("nativeDone",field(output.getClass(),"done").getBoolean(output))
                                    .put("pendingPcmChunks",((java.util.Queue<?>)field(output.getClass(),"queue").get(output)).size()));
                                underruns=countUnderrun;
                            }
                            PcmOnset captured=observing.get();
                            if(captured!=null&&first>=0&&nativeDoneField.getBoolean(output)){
                                long remaining=captured.deliveredFrames()-head;
                                // Sample more frequently only near a known end of the native PCM stream.
                                if(remaining>=0&&remaining<=1920)nextSampleMs=2;
                            }
                        }catch(IllegalStateException released){/* Playback can finish between reads. */}
                    }
                }else if(first>=0){
                    onUi(()->requesting.set(busyRequest.get(conversation)!=null));
                    if(requesting.get()){Thread.sleep(15);continue;}
                    try(ChatStore store=new ChatStore(context)){
                        persisted=store.count("Ani");
                        if(persisted==expected)archivedIncomplete=store.recent("Ani",1).get(0).optBoolean("incomplete");
                    }
                    if(persisted>=expected){outputFinished=true;break;}
                }else if(elapsed>=nextArchiveCheck){
                    nextArchiveCheck=elapsed+1000;
                    try(ChatStore store=new ChatStore(context)){
                        persisted=store.count("Ani");
                        if(persisted==expected)archivedIncomplete=store.recent("Ani",1).get(0).optBoolean("incomplete");
                    }
                    if(archivedIncomplete)break;
                }
                Thread.sleep(nextSampleMs);
            }
            row.put("msFromFixtureStartToFirstPlayedFrame",first<0?JSONObject.NULL:first);
            row.put("msFromFixtureStartToFirstAudibleFrame",firstAudible<0?JSONObject.NULL:firstAudible);
            row.put("playedCursorFrames",maxHead);
            row.put("audioTrackUnderruns",underruns).put("underrunEvents",underrunEvents).put("complete",outputFinished);
            row.put("exactlyOnePair",persisted==expected).put("archiveMarkedIncomplete",archivedIncomplete);
            if((sample>=0||onsetProbe)&&persisted==expected){
                try(ChatStore store=new ChatStore(context)){
                    String reference=(sample>=0?corpus.getJSONObject(sample).getString("text"):
                        i%2==0?"嗯我懂你的意思先慢一点把这小段顺下来再接着往后弹你想从哪一小节开始":
                        "是从什么时候开始决定练这首曲子的").replaceAll("[^\\p{L}\\p{N}]","");
                    String heard=store.recent("Ani",2).get(0).getString("content").replaceAll("[^\\p{L}\\p{N}]","");
                    row.put("transcriptMatches",reference.equals(heard));
                    row.put("referenceLength",reference.length()).put("heardLength",heard.length());
                    if(!reference.equals(heard)){
                        int pos=0;
                        while(pos<Math.min(reference.length(),heard.length())&&reference.charAt(pos)==heard.charAt(pos))pos++;
                        row.put("firstDifferingCharacter",pos);
                    }
                }
            }
            if(archivedIncomplete){
                try(ChatStore store=new ChatStore(context)){
                    String reason=store.recent("Ani",1).get(0).optString("finish_reason");
                    String category=reason.startsWith("输出达到上限")?"output_limit":
                        reason.contains("content_filter")?"filtered":reason.contains("超时")?"timeout":
                        reason.startsWith("模型连接")?"transport":"other";
                    row.put("incompleteCategory",category);
                }
            }
            if(legacyPendingProbe){
                try(ChatStore store=new ChatStore(context)){
                    var history=store.recent("Ani",4);
                    row.put("legacyPendingArchived",history.size()==4&&OLD_PENDING_PAIR.equals(history.get(1).optString("client_id"))
                        &&history.get(1).optBoolean("incomplete")&&store.pending("Ani").optString("answer").isEmpty()
                        &&store.draft("Ani").equals("保留编辑草稿"));
                }
            }
            long betweenTurns=SystemClock.elapsedRealtime();
            if(onsetProbe){
                PcmOnset capture=observing.get();
                int pending=capture.outstandingFrames();
                // Voice and animation drain independently. Keep observing during
                // the existing inter-turn pause and retain the original deficit.
                while(outputFinished&&capture.outstandingFrames()>0
                    &&SystemClock.elapsedRealtime()-betweenTurns<1000)Thread.sleep(5);
                row.put("nativeFramesPendingAtDrain",pending)
                    .put("nativeDrainWaitMs",SystemClock.elapsedRealtime()-betweenTurns);
                row.put("nativePcmOnset",observing.getAndSet(null).statistics());
            }
            if(!outputFinished){
                Method cancel=type.getDeclaredMethod("cancel");cancel.setAccessible(true);
                onUi(() -> { cancel.invoke(conversation);stop.invoke(voice); });
            }
            Log.i("AniLatencyQA","turn_end "+marker);
            saveReceipt(context,receipt);
            Thread.sleep(Math.max(0,1000-(SystemClock.elapsedRealtime()-betweenTurns)));
        }
        onUi(activity::finish);
    }

    private void observeNativeOnsets(Object runtime,AtomicReference<PcmOnset> observing)throws Exception {
        Class<?> listener=Class.forName("inc.animation.sdk.internal.unity.NativeBridge$Callback",true,runtime.getClass().getClassLoader());
        Object bridge=field(runtime.getClass(),"bridge").get(runtime);
        Object observer=Proxy.newProxyInstance(listener.getClassLoader(),new Class<?>[]{listener},(proxy,method,args)->{
            switch(method.getName()){
                case "hashCode":return System.identityHashCode(proxy);
                case "equals":return args[0]==proxy;
                case "toString":return "NativePcmOnsetProbe";
                case "onInferenceAudioReady":
                    PcmOnset onset=observing.get();
                    if(onset!=null)onset.capture((byte[])args[0]);
                    return null;
                default:return null;
            }
        });
        onUi(()->bridge.getClass().getMethod("registerCallback",listener).invoke(bridge,observer));
    }

    private void observeSceneInput(Object voice,AtomicReference<PcmOnset> observing)throws Exception {
        Field slot=field(voice.getClass(),"engine");
        Object engine=slot.get(voice);
        Class<?> type=slot.getType();
        Object wrapped=Proxy.newProxyInstance(type.getClassLoader(),new Class<?>[]{type},(proxy,method,args)->{
            PcmOnset current=observing.get();
            if(current!=null&&method.getName().equals("append"))current.supply((byte[])args[1]);
            return method.invoke(engine,args);
        });
        onUi(()->slot.set(voice,wrapped));
    }

    private static final class PcmOnset {
        private static final int WINDOW_FRAMES=240;
        private final byte[] prefix=new byte[48_000];
        private final int[] callbackFrames=new int[8];
        private final long[] callbackTimes=new long[8];
        private int length,callbacks,deliveredFrames;
        private long worstArrivalDeficitMs=Long.MIN_VALUE;
        private int deficitBeforeFrame;
        private int suppliedFrames, compared;
        synchronized int outstandingFrames(){return Math.max(0,suppliedFrames-deliveredFrames);}
        private short[] input;
        private long firstInputAt, inputDeficit;
        private double inputPower, outputPower, product;

        private static short sample(byte[] pcm,int frame){
            return (short)((pcm[2*frame]&255)|(pcm[2*frame+1]<<8));
        }

        synchronized void supply(byte[] pcm){
            long now=SystemClock.elapsedRealtime();
            if(input==null){
                input=new short[120000];
                firstInputAt=now;
            }
            inputDeficit=Math.max(inputDeficit,now-firstInputAt-suppliedFrames/24L);
            int end=suppliedFrames+pcm.length/2;
            // Compare one corresponding sample per millisecond over the full utterance.
            for(int i=(suppliedFrames+23)/24;i<input.length&&i*24<end;i++)
                input[i]=sample(pcm,i*24-suppliedFrames);
            suppliedFrames=end;
        }

        synchronized void capture(byte[] pcm){
            if(pcm.length<2)return;
            long now=SystemClock.elapsedRealtime();
            if(deliveredFrames>0){
                // Measure across the entire stream, including callbacks beyond the stored prefix.
                long deficit=now-callbackTimes[0]-deliveredFrames/24L;
                if(deficit>worstArrivalDeficitMs){
                    worstArrivalDeficitMs=deficit;
                    deficitBeforeFrame=deliveredFrames;
                }
            }
            if(input!=null){
                int end=Math.min(suppliedFrames,deliveredFrames+pcm.length/2);
                for(int i=(deliveredFrames+23)/24;i<input.length&&i*24<end;i++){
                    double x=input[i], y=sample(pcm,i*24-deliveredFrames);
                    inputPower+=x*x;
                    outputPower+=y*y;
                    product+=x*y;
                    compared++;
                }
            }
            deliveredFrames+=pcm.length/2;
            int bytes=Math.min(pcm.length,prefix.length-length)&~1;
            if(bytes==0)return;
            if(callbacks<callbackFrames.length){
                callbackFrames[callbacks]=pcm.length/2;
                callbackTimes[callbacks]=now;
                callbacks++;
            }
            System.arraycopy(pcm,0,prefix,length,bytes);
            length+=bytes;
        }

        synchronized int deliveredFrames(){return deliveredFrames;}

        synchronized JSONObject statistics()throws Exception {
            JSONArray chunks=new JSONArray();
            for(int i=0;i<callbacks;i++)chunks.put(new JSONObject().put("frames",callbackFrames[i])
                .put("arrivalMs",callbackTimes[i]-callbackTimes[0]));
            int[] thresholds={1,4,8,16,32,64,128,256,500};
            int[] crossings=new int[thresholds.length];
            Arrays.fill(crossings,-1);
            int firstNonzero=-1;
            for(int offset=0;offset+2*WINDOW_FRAMES<=length;offset+=2*WINDOW_FRAMES){
                long energy=0;
                for(int i=offset;i<offset+2*WINDOW_FRAMES;i+=2){
                    int sample=(short)((prefix[i]&255)|(prefix[i+1]<<8));
                    if(firstNonzero<0&&sample!=0)firstNonzero=i/2;
                    energy+=(long)sample*sample;
                }
                for(int i=0;i<thresholds.length;i++){
                    if(crossings[i]<0&&energy>=(long)WINDOW_FRAMES*thresholds[i]*thresholds[i])crossings[i]=offset/2;
                }
            }
            JSONObject onset=new JSONObject();
            for(int i=0;i<thresholds.length;i++)onset.put(Integer.toString(thresholds[i]),
                crossings[i]<0?JSONObject.NULL:crossings[i]);
            JSONObject stats=new JSONObject();
            if(input!=null){
                stats.put("sceneInputFrames",suppliedFrames).put("sceneInputDeficitMs",inputDeficit)
                    .put("sceneInputToCallbackMs",callbackTimes[0]-firstInputAt).put("comparedSamples",compared);
                if(inputPower>0&&outputPower>0)
                    stats.put("alignedCosine",product/Math.sqrt(inputPower*outputPower))
                        .put("outputRmsRatio",Math.sqrt(outputPower/inputPower));
            }
            if(deficitBeforeFrame>0)stats.put("worstArrivalDeficitMs",worstArrivalDeficitMs)
                .put("deficitBeforeFrame",deficitBeforeFrame);
            return stats.put("capturedFrames",length/2).put("deliveredFrames",deliveredFrames).put("firstNonzeroFrame",
                firstNonzero<0?JSONObject.NULL:firstNonzero).put("rmsThresholdCrossingFrames",onset).put("chunks",chunks);
        }
    }

    private JSONObject measureDuplexCallbacks(Context context,Object conversation,Object voice,Object microphone,
        VoiceConfig.Endpoint recognition,byte[] input,Method begin,Field enabled,Field playback,Field request)throws Exception {
        Class<?> type=conversation.getClass();
        Method onset=type.getDeclaredMethod("onLiveSpeechStart");onset.setAccessible(true);
        Method partial=type.getDeclaredMethod("onLiveSpeechPartial",String.class);partial.setAccessible(true);
        Method finalText=type.getDeclaredMethod("applyTranscript",String.class,boolean.class);finalText.setAccessible(true);
        Field finishing=field(type,"finishingVoice");
        Method spoken=voice.getClass().getMethod("audibleReplyText");
        int before=chatRows(context);
        onUi(()->{enabled.setBoolean(conversation,true);begin.invoke(microphone,recognition,input);});
        Object originalPlaying=awaitPlayback(playback,voice,null);
        AtomicReference<String> echo=new AtomicReference<>();
        onUi(()->echo.set((String)spoken.invoke(voice)));
        if(PlaybackSpeechText.normalized(echo.get()).length()<4)throw new IllegalStateException("duplex_echo_text_short");

        JSONObject result=new JSONObject();
        AtomicBoolean survivedEcho=new AtomicBoolean(),stillPlayingAtFirstPartial=new AtomicBoolean(),stoppedOnHuman=new AtomicBoolean();
        AtomicBoolean waitedForFinal=new AtomicBoolean();
        onUi(()->{
            onset.invoke(conversation);
            partial.invoke(conversation,echo.get());
            finalText.invoke(conversation,echo.get(),true);
            survivedEcho.set(playback.get(voice)==originalPlaying&&request.get(conversation)==null);

            onset.invoke(conversation);
            partial.invoke(conversation,"等一下，明天");
            stillPlayingAtFirstPartial.set(playback.get(voice)==originalPlaying);
            partial.invoke(conversation,"等一下，明天记得带伞");
            stoppedOnHuman.set(playback.get(voice)!=originalPlaying);
            waitedForFinal.set(request.get(conversation)==null);
            finalText.invoke(conversation,"等一下，明天记得带伞。",true);
        });
        awaitPlayback(playback,voice,originalPlaying);
        awaitPlaybackEnd(playback,voice);
        result.put("selfEchoFiltered",survivedEcho.get()).put("firstUserPartialLeavesOldAudio",stillPlayingAtFirstPartial.get())
            .put("confirmedUserSpeechStopsOldAudio",stoppedOnHuman.get()).put("waitsForFinalUserWords",waitedForFinal.get())
            .put("twoUserAssistantPairs",chatRows(context)==before+4);

        onUi(()->{
            enabled.setBoolean(conversation,false);finishing.setBoolean(conversation,true);
            finalText.invoke(conversation,"已经说完的这句也请发出。",true);
        });
        awaitPlayback(playback,voice,null);
        awaitPlaybackEnd(playback,voice);
        return result.put("finalCallbackAfterMicOffStillSent",chatRows(context)==before+6);
    }

    private static int chatRows(Context context)throws Exception {
        try(ChatStore store=new ChatStore(context)){return store.count("Ani");}
    }

    private static Object awaitPlayback(Field playback,Object voice,Object exclude)throws Exception {
        long deadline=SystemClock.elapsedRealtime()+30000;
        while(SystemClock.elapsedRealtime()<deadline){
            Object output=playback.get(voice);
            if(output!=null&&output!=exclude){
                AudioTrack track=(AudioTrack)field(output.getClass(),"track").get(output);
                try{
                    if(track!=null&&track.getPlayState()==AudioTrack.PLAYSTATE_PLAYING&&track.getPlaybackHeadPosition()!=0)return output;
                }catch(IllegalStateException released){/* Playback may end between the two observations. */}
            }
            Thread.sleep(20);
        }
        throw new IllegalStateException("duplex_playback_missing");
    }

    private static void awaitPlaybackEnd(Field playback,Object voice)throws Exception {
        long deadline=SystemClock.elapsedRealtime()+30000;
        while(playback.get(voice)!=null&&SystemClock.elapsedRealtime()<deadline)Thread.sleep(20);
        if(playback.get(voice)!=null)throw new IllegalStateException("duplex_playback_unfinished");
    }

    private JSONArray measureInitialPcmGap(Object voice)throws Exception {
        Class<?> type=voice.getClass();
        Field speech=field(type,"speechId"),responsive=field(type,"responsiveSpeechId"),output=field(type,"playback");
        Method submit=type.getMethod("nativeAudio",String.class,byte[].class,boolean.class);
        Method complete=type.getMethod("nativeDone",String.class);
        Method stop=type.getMethod("stop");
        JSONArray results=new JSONArray();
        for(int delay:new int[]{610,30,0,310}){
            boolean shortClip=delay==0;
            boolean supplied=delay==310;
            if(supplied){
                try{type.getDeclaredField("sceneInputFrames");}
                catch(NoSuchFieldException earlierBuild){continue;}
            }
            byte[] first=toneFrames(shortClip?7680:9600),rest=toneFrames(shortClip?0:supplied?19200:14400);
            int expected=(first.length+rest.length)/2;
            String id="qa_initial_pcm_"+UUID.randomUUID();
            long start=SystemClock.elapsedRealtime();
            onUi(()->{
                speech.set(voice,id);responsive.set(voice,id);
                if(supplied)field(type,"sceneInputFrames").setLong(voice,expected);
                submit.invoke(voice,id,first,true);
                if(shortClip)complete.invoke(voice,id);
            });
            boolean queuedRest=shortClip;
            int previousUnderruns=0,midUnderruns=0,threshold=-1;
            long firstPlayed=-1,lastHead=0;
            while(SystemClock.elapsedRealtime()-start<16000){
                long elapsed=SystemClock.elapsedRealtime()-start;
                if(!queuedRest&&elapsed>=delay){
                    onUi(()->{submit.invoke(voice,id,rest,false);complete.invoke(voice,id);});
                    queuedRest=true;
                }
                Object current=output.get(voice);
                if(current==null){if(firstPlayed>=0)break;}
                else{
                    AudioTrack track=(AudioTrack)field(current.getClass(),"track").get(current);
                    if(track!=null)try{
                        if(threshold<0&&android.os.Build.VERSION.SDK_INT>=31)threshold=track.getStartThresholdInFrames();
                        long head=Integer.toUnsignedLong(track.getPlaybackHeadPosition());
                        if(firstPlayed<0&&head>0&&track.getPlayState()==AudioTrack.PLAYSTATE_PLAYING)firstPlayed=elapsed;
                        lastHead=Math.max(lastHead,head);
                        int count=track.getUnderrunCount();
                        if(count>previousUnderruns&&head<expected)midUnderruns+=count-previousUnderruns;
                        previousUnderruns=count;
                    }catch(IllegalStateException released){/* The track may drain between observations. */}
                }
                Thread.sleep(8);
            }
            boolean drained=firstPlayed>=0&&output.get(voice)==null&&lastHead>=expected-480;
            results.put(new JSONObject().put("initialGapMs",delay).put("expectedFrames",expected).put("playedFramesObserved",lastHead)
                .put("simulatedSceneInputFrames",supplied?expected:0)
                .put("startThresholdFrames",threshold).put("firstPlayedMs",firstPlayed).put("speechUnderruns",midUnderruns).put("drained",drained));
            onUi(()->stop.invoke(voice));
            Thread.sleep(150);
        }
        return results;
    }

    private static byte[] toneFrames(int frames){
        byte[] pcm=new byte[frames*2];
        for(int i=0;i<frames;i++){
            short sample=(short)(2000*Math.sin(2*Math.PI*300*i/24000));
            pcm[i*2]=(byte)sample;pcm[i*2+1]=(byte)(sample>>8);
        }
        return pcm;
    }

    private JSONArray measurePcmPrefix(Object voice,VoiceConfig config,Object runtime,boolean compareReserve)throws Exception {
        Class<?> controller=voice.getClass();
        Class<?> replyClass=Class.forName(controller.getName()+"$ReplySpeech",true,controller.getClassLoader());
        var constructor=replyClass.getDeclaredConstructor(controller,VoiceConfig.class,boolean.class);
        constructor.setAccessible(true);
        Method offer=replyClass.getDeclaredMethod("audio",byte[].class);offer.setAccessible(true);
        Method finish=replyClass.getDeclaredMethod("done");finish.setAccessible(true);
        Field reply=field(controller,"replySpeech"),output=field(controller,"playback"),finished=field(replyClass,"finished");
        Method stop=controller.getMethod("stop");
        AtomicReference<PcmOnset> observing=new AtomicReference<>();
        observeNativeOnsets(runtime,observing);
        JSONArray results=new JSONArray();
        int[] openings=compareReserve?new int[]{160,160,440,440,12,12,440,440,160,160,12,12}:new int[]{440,160,12,160,12,440};
        int originalReserve=config.audioReserveMs;
        for(int index=0;index<openings.length;index++){
            int openingMs=openings[index];
            boolean lowReserve=compareReserve&&((index/2)%2!=index%2);
            int gapMs=compareReserve&&index>=6?310:0;
            config.audioReserveMs=lowReserve?240:originalReserve;
            byte[] samples=toneFrames(24_000);
            byte[] pcm=new byte[openingMs*48+samples.length];
            System.arraycopy(samples,0,pcm,openingMs*48,samples.length);
            Object speech=constructor.newInstance(voice,config,true);
            observing.set(new PcmOnset());
            onUi(()->{reply.set(voice,speech);finished.setBoolean(speech,true);});
            int offset=0,underruns=0;
            JSONArray underrunFrames=new JSONArray();
            long firstPlayed=-1,firstAudible=-1,lastHead=0,start=SystemClock.elapsedRealtime();
            long nextPacket=start;
            while(SystemClock.elapsedRealtime()-start<10_000){
                if(offset<pcm.length&&SystemClock.elapsedRealtime()>=nextPacket){
                    int end=Math.min(pcm.length,offset+3840);
                    byte[] block=Arrays.copyOfRange(pcm,offset,end);
                    onUi(()->{offer.invoke(speech,block);if(end==pcm.length)finish.invoke(speech);});
                    offset=end;
                    nextPacket+=25;
                    if(offset/48==openingMs/80*80+400)nextPacket+=gapMs;
                }
                Object active=output.get(voice);
                if(active==null){if(firstPlayed>=0)break;}
                else{
                    AudioTrack track=(AudioTrack)field(active.getClass(),"track").get(active);
                    if(track!=null)try{
                        long head=Integer.toUnsignedLong(track.getPlaybackHeadPosition());
                        long elapsed=SystemClock.elapsedRealtime()-start;
                        lastHead=Math.max(head,lastHead);
                        if(head>0&&firstPlayed<0)firstPlayed=elapsed;
                        long audible=field(active.getClass(),"firstAudibleFrame").getLong(active);
                        if(audible>=0&&head>audible&&firstAudible<0)firstAudible=elapsed;
                        int count=track.getUnderrunCount();
                        while(count>underruns){underrunFrames.put(head);underruns++;}
                    }catch(IllegalStateException released){/* The playback thread may release the track. */}
                }
                Thread.sleep(6);
            }
            results.put(new JSONObject().put("openingZeroMs",openingMs).put("inputFrames",pcm.length/2)
                .put("audioReserveMs",Math.min(config.audioReserveMs,700)).put("extraPacketGapMs",gapMs)
                .put("firstPlayedMs",firstPlayed).put("firstAudibleMs",firstAudible).put("lastHeadFrames",lastHead)
                .put("observedUnderruns",underruns).put("underrunFrames",underrunFrames)
                .put("ended",offset==pcm.length&&output.get(voice)==null&&firstAudible>=0)
                .put("onset",observing.getAndSet(null).statistics()));
            onUi(()->stop.invoke(voice));
            Thread.sleep(180);
        }
        return results;
    }

    private JSONArray measureNativeWarm(Object runtime,byte[] fixture)throws Exception {
        if(fixture.length<48_000)throw new IllegalArgumentException("native_fixture_short");
        byte[] speech=new byte[24_000*2*3/2];
        for(int i=0;i<speech.length/2;i++){
            int sample=i*2/3*2;
            speech[i*2]=fixture[sample];speech[i*2+1]=fixture[sample+1];
        }
        String[] durations=options.getString("native_warm_ms","360").split(",");
        Class<?> bridgeInterface=Class.forName("inc.animation.sdk.internal.unity.NativeBridge$Callback",true,runtime.getClass().getClassLoader());
        Object bridge=field(runtime.getClass(),"bridge").get(runtime);
        Method register=bridge.getClass().getMethod("registerCallback",bridgeInterface);
        Method unregister=bridge.getClass().getMethod("unregisterCallback",bridgeInterface);
        Method append=runtime.getClass().getMethod("appendSpeech",String.class,byte[].class,boolean.class);
        Method complete=runtime.getClass().getMethod("completeSpeech",String.class);
        Method interrupt=runtime.getClass().getMethod("interrupt");
        AtomicReference<NativePcmObservation> listening=new AtomicReference<>();
        Object callback=Proxy.newProxyInstance(bridgeInterface.getClassLoader(),new Class<?>[]{bridgeInterface},(proxy,method,args)->{
            String name=method.getName();
            if(name.equals("hashCode"))return System.identityHashCode(proxy);
            if(name.equals("equals"))return args[0]==proxy;
            if(name.equals("toString"))return "NativePcmWarmProbe";
            if(name.equals("onInferenceAudioReady")){
                NativePcmObservation observation=listening.get();
                if(observation!=null)observation.received((byte[])args[0]);
            }
            return null;
        });
        JSONArray rows=new JSONArray();
        onUi(()->register.invoke(bridge,callback));
        try {
            for(int i=0;i<8;i++){
                boolean warm=i%4==1||i%4==2;
                int warmMs=warm?Integer.parseInt(durations[i/2%durations.length]):0;
                byte[] warmPcm=new byte[24_000*2*warmMs/1000];
                String id="qa_native_pcm_"+UUID.randomUUID();
                NativePcmObservation observation=new NativePcmObservation();
                listening.set(observation);
                if(warm){
                    onUi(()->append.invoke(runtime,id,warmPcm,true));
                    Thread.sleep(800);
                }
                int beforeSpeech=observation.count();
                onUi(()->{
                    observation.speechAt=SystemClock.elapsedRealtime();
                    append.invoke(runtime,id,speech,!warm);
                });
                while(observation.audibleAt<0&&SystemClock.elapsedRealtime()-observation.speechAt<2400)
                    Thread.sleep(10);
                boolean beforeComplete=observation.audibleAt>=0;
                onUi(()->complete.invoke(runtime,id));
                int expected=speech.length+(warm?warmPcm.length:0);
                long deadline=SystemClock.elapsedRealtime()+3000;
                while(observation.count()<expected&&SystemClock.elapsedRealtime()<deadline)Thread.sleep(10);
                byte[] delivered=observation.copy();
                byte[] expectedPcm=new byte[expected];
                System.arraycopy(speech,0,expectedPcm,warm?warmPcm.length:0,speech.length);
                rows.put(new JSONObject().put("pair",i/2+1).put("warm",warm)
                    .put("warmPrefixMs",warmMs)
                    .put("bytesBeforeSpeech",beforeSpeech).put("expectedBytes",expected).put("receivedBytes",delivered.length)
                    .put("byteExact",Arrays.equals(expectedPcm,delivered)).put("callbackBeforeComplete",beforeComplete)
                    .put("pcmDifference",pcmDifference(expectedPcm,delivered))
                    .put("speechToNativeVoiceMs",observation.audibleAt<0?JSONObject.NULL:observation.audibleAt-observation.speechAt));
                listening.set(null);
                onUi(()->interrupt.invoke(runtime));
                Thread.sleep(200);
            }
        } finally {
            listening.set(null);
            onUi(()->{interrupt.invoke(runtime);unregister.invoke(bridge,callback);});
        }
        return rows;
    }

    private static JSONObject pcmDifference(byte[] input,byte[] output)throws Exception {
        JSONObject stats=new JSONObject();
        if(input.length!=output.length||input.length==0)return stats;
        long inputEnergy=0,outputEnergy=0,product=0,errorEnergy=0;
        int largestError=0;
        for(int i=0;i+1<input.length;i+=2){
            long x=(short)((input[i]&255)|(input[i+1]<<8));
            long y=(short)((output[i]&255)|(output[i+1]<<8));
            inputEnergy+=x*x;
            outputEnergy+=y*y;
            product+=x*y;
            errorEnergy+=(y-x)*(y-x);
            largestError=Math.max(largestError,(int)Math.abs(y-x));
        }
        if(inputEnergy>0&&outputEnergy>0){
            stats.put("gain",(double)product/inputEnergy);
            stats.put("similarity",product/Math.sqrt((double)inputEnergy*outputEnergy));
        }
        return stats.put("maxAbsoluteError",largestError).put("rmsError",Math.sqrt(2.0*errorEnergy/input.length));
    }

    private static final class NativePcmObservation {
        private final ByteArrayOutputStream bytes=new ByteArrayOutputStream();
        volatile long speechAt=-1,audibleAt=-1;
        synchronized int count(){return bytes.size();}
        synchronized byte[] copy(){return bytes.toByteArray();}
        synchronized void received(byte[] pcm){
            bytes.write(pcm,0,pcm.length);
            if(speechAt<0||audibleAt>=0)return;
            for(int i=0;i+1<pcm.length;i+=2){
                int value=(short)((pcm[i]&255)|(pcm[i+1]<<8));
                if(Math.abs(value)>=500){audibleAt=SystemClock.elapsedRealtime();break;}
            }
        }
    }

    private interface UiCall {void run()throws Exception;}
    private void onUi(UiCall action)throws Exception {
        AtomicReference<Exception> failure=new AtomicReference<>();
        runOnMainSync(() -> {try {action.run();} catch(Exception e){failure.set(e);}});
        if(failure.get()!=null)throw failure.get();
    }

    private static Field field(Class<?> type,String name)throws Exception {
        Field field=type.getDeclaredField(name);field.setAccessible(true);return field;
    }

}
