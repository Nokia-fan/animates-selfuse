package local.animates.originalui.tests;

import android.app.*;
import android.content.*;
import android.media.AudioTrack;
import android.os.*;
import java.io.*;
import java.lang.reflect.*;
import java.util.concurrent.atomic.AtomicReference;
import org.json.*;

/** One fixed real TTS call through the real app controller; cancel uses local fixture audio. */
public final class NativeSpeechInstrumentation extends Instrumentation {
    private static final String TEXT="这是角色语音联调测试。现在检查口型与播放。";
    private Context context;private Bundle options;private final JSONArray checks=new JSONArray();private final JSONObject observations=new JSONObject();
    private Object voice,runtime;private String secret="";
    private boolean realTtsCompleted;
    private Class<?> type(String n)throws Exception{return Class.forName("local.animates.selfuse."+n,true,context.getClassLoader());}
    private Object field(Object o,String n)throws Exception{Field f=o.getClass().getDeclaredField(n);f.setAccessible(true);return f.get(o);}
    private Object publicField(Object o,String n)throws Exception{return o.getClass().getField(n).get(o);}
    private void check(boolean v,String n)throws Exception{checks.put(new JSONObject().put("name",n).put("passed",v));if(!v)throw new Exception(n);}
    private void phase(String phase)throws Exception{try(FileOutputStream out=new FileOutputStream(new File(context.getFilesDir(),"native-speech-phase.json"))){out.write(new JSONObject().put("phase",phase).toString().getBytes("UTF-8"));}}
    private void mainCall(Object o,String method,Class<?>[] types,Object... args)throws Exception{
        AtomicReference<Throwable> failure=new AtomicReference<>();runOnMainSync(()->{try{o.getClass().getMethod(method,types).invoke(o,args);}catch(Throwable t){failure.set(t);}});if(failure.get()!=null)throw new Exception("Main controller call failed",failure.get());
    }
    private Object playing(long timeout)throws Exception{
        long end=SystemClock.elapsedRealtime()+timeout;
        while(SystemClock.elapsedRealtime()<end){Object p=field(voice,"playback");if(p!=null){AudioTrack t=(AudioTrack)field(p,"track");if(t!=null)try{long frames=Integer.toUnsignedLong(t.getPlaybackHeadPosition());if(t.getPlayState()==AudioTrack.PLAYSTATE_PLAYING&&frames>0){observations.put("observed_positive_playback_frames",frames);return p;}}catch(IllegalStateException ignored){}}Thread.sleep(20);}
        throw new Exception("No actual native AudioTrack playback observed");
    }
    @Override public void onCreate(Bundle args){super.onCreate(args);options=args;start();}
    @Override public void onStart(){
        context=getTargetContext();JSONObject result=new JSONObject();long started=SystemClock.elapsedRealtime();
        try{
            check(context.getPackageName().equals("inc.animation.animate.selfuse.validation"),"fixed_disposable_target_only");
            Activity activity=startActivitySync(new Intent().setComponent(new ComponentName(context.getPackageName(),"local.animates.originalui.OriginalUiActivity")).putExtra("screen","conversation").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
            Class<?> conversation=Class.forName("local.animates.originalui.OriginalConversation",true,context.getClassLoader());Field active=conversation.getDeclaredField("active");active.setAccessible(true);Object controller=((java.lang.ref.WeakReference<?>)active.get(null)).get();check(controller!=null,"real_original_UI_controller_active");runtime=field(controller,"runtime");voice=field(controller,"voice");check(runtime!=null&&voice!=null,"original_native_runtime_and_voice_controller_connected");
            long end=SystemClock.elapsedRealtime()+90000;while(!(Boolean)runtime.getClass().getMethod("canSpeak").invoke(runtime)&&SystemClock.elapsedRealtime()<end)Thread.sleep(100);check((Boolean)runtime.getClass().getMethod("canSpeak").invoke(runtime),"actual_original_character_ready_after_native_callback");
            boolean retry=new File(context.getFilesDir(),"speech-private.json").exists();observations.put("private_import_retry_after_activity",retry);if(retry)type("SpeechSecrets").getMethod("importIfPresent",Context.class).invoke(null,context);
            Object config=type("VoiceConfig").getMethod("load",Context.class).invoke(null,context),tts=publicField(config,"tts");secret=(String)publicField(tts,"key");check(!secret.isEmpty()&&publicField(tts,"protocol").equals("bailian-realtime"),"explicit_real_Bailian_profile_loaded");check(!context.getSharedPreferences("selfuse_voice",0).getAll().toString().contains(secret)&&!new File(context.getFilesDir(),"speech-private.json").exists(),"speech_key_encrypted_and_plaintext_stage_removed");check(!(Boolean)publicField(config,"autoSpeak"),"probe_does_not_enable_automatic_speech");
            phase("real_tts_wait");long submitted=SystemClock.elapsedRealtime();mainCall(voice,"speak",new Class<?>[]{type("VoiceConfig$Endpoint"),String.class},tts,TEXT);Object playback=playing(60000);realTtsCompleted=true;phase("real_playing");observations.put("real_TTS_to_actual_native_play_ms",SystemClock.elapsedRealtime()-submitted);check(!((String)field(voice,"speechId")).isEmpty(),"real_TTS_result_reached_native_inference");
            ((Thread)playback).join(20000);check(Boolean.TRUE.equals(field(playback,"done")),"original_native_speech_completed_callback_received");check(!Boolean.TRUE.equals(field(playback,"cancelled"))&&!((Thread)playback).isAlive(),"actual_native_AudioTrack_playback_completed_without_cancel");
            phase("real_done");String base=options.getString("fixture_base","");check(base.matches("http://127\\.0\\.0\\.1:[0-9]+/v1"),"cancel_fixture_is_loopback_only");Object fixture=type("VoiceConfig$Endpoint").getConstructor().newInstance();fixture.getClass().getField("enabled").setBoolean(fixture,true);fixture.getClass().getField("base").set(fixture,base);fixture.getClass().getField("model").set(fixture,"fixed-native-cancel");fixture.getClass().getField("format").set(fixture,"wav");
            mainCall(voice,"speak",new Class<?>[]{type("VoiceConfig$Endpoint"),String.class},fixture,"固定取消测试");Object cancelled=playing(30000);mainCall(voice,"stop",new Class<?>[0]);((Thread)cancelled).join(3000);Thread.sleep(400);check(Boolean.TRUE.equals(field(cancelled,"cancelled"))&&!((Thread)cancelled).isAlive(),"stop_releases_actual_playback_thread");check(field(voice,"playback")==null&&((String)field(voice,"speechId")).isEmpty()&&((String)field(runtime,"nativeSpeechId")).isEmpty(),"stop_clears_generation_and_no_late_playback_restart");
            result.put("passed",true);
        }catch(Throwable e){try{Throwable t=e instanceof InvocationTargetException?e.getCause():e;JSONArray causes=new JSONArray();for(Throwable c=t;c!=null;c=c.getCause()){JSONArray stack=new JSONArray();for(int i=0;i<Math.min(7,c.getStackTrace().length);i++){StackTraceElement at=c.getStackTrace()[i];stack.put(at.getClassName()+"."+at.getMethodName()+":"+at.getLineNumber());}causes.put(new JSONObject().put("class",c.getClass().getName()).put("stack",stack));}String msg=String.valueOf(t.getMessage());if(!secret.isEmpty())msg=msg.replace(secret,"[redacted]");result.put("passed",false).put("failure_class",t.getClass().getSimpleName()).put("error",secret.isEmpty()?"details omitted until credential loaded":msg).put("cause_locations",causes);}catch(Exception ignored){}}
        finally{if(voice!=null)try{mainCall(voice,"stop",new Class<?>[0]);}catch(Exception ignored){}}
        try{phase("done");result.put("checks",checks).put("observations",observations).put("real_provider_TTS_completed",realTtsCompleted).put("STT_calls",0).put("human_microphone",false).put("human_hearing",false).put("mouth_visual_review",false).put("uid",android.os.Process.myUid()).put("elapsed_s",(SystemClock.elapsedRealtime()-started)/1000.0);try(FileOutputStream out=new FileOutputStream(new File(context.getFilesDir(),"native-speech-instrumentation.json"))){out.write(result.toString(2).getBytes("UTF-8"));}}catch(Exception ignored){}
        Bundle receipt=new Bundle();receipt.putString("receipt",result.toString());finish(Activity.RESULT_OK,receipt);
    }
}
