package local.animates.originalui.tests;

import android.app.*;
import android.content.*;
import android.media.*;
import android.os.*;
import java.io.*;
import java.lang.reflect.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import org.json.*;

/** The only input is a fixed synthesized sentence; no microphone access or user history. */
public final class SpeechInstrumentation extends Instrumentation {
    static final String TEXT="这是手机语音连接测试。现在开始检查语音识别。";
    Context context;JSONArray checks=new JSONArray();String secret="";JSONObject observation=new JSONObject();
    Class<?> type(String name)throws Exception{return Class.forName("local.animates.selfuse."+name,true,context.getClassLoader());}
    Object field(Object value,String name)throws Exception{return value.getClass().getField(name).get(value);}
    void check(boolean value,String name)throws Exception{checks.put(new JSONObject().put("name",name).put("passed",value));if(!value)throw new Exception(name);}
    @Override public void onCreate(Bundle args){super.onCreate(args);start();}
    @Override public void onStart(){
        context=getTargetContext();JSONObject result=new JSONObject();long start=SystemClock.elapsedRealtime();
        try{
            check(context.getPackageName().equals("inc.animation.animate.selfuse.validation"),"disposable_app_UID_only");
            Activity activity=startActivitySync(new Intent().setComponent(new ComponentName(context.getPackageName(),"local.animates.originalui.OriginalUiActivity")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));waitForIdleSync();
            Class<?> configType=type("VoiceConfig"),endpointType=type("VoiceConfig$Endpoint");Object config=configType.getMethod("load",Context.class).invoke(null,context);Object tts=field(config,"tts"),stt=field(config,"stt");secret=(String)field(tts,"key");check(!secret.isEmpty()&&secret.equals(field(stt,"key")),"explicit_speech_key_imported_for_both_services");check(!context.getSharedPreferences("selfuse_voice",0).getAll().toString().contains(secret),"speech_key_encrypted_in_app_preferences");check(!new File(context.getFilesDir(),"speech-private.json").exists(),"private_plaintext_staging_removed");check(!(Boolean)field(config,"autoSpeak"),"import_does_not_enable_automatic_speech");
            Object client=type("BailianRealtime").getConstructor().newInstance();Class<?> sink=type("BailianRealtime$AudioSink");AtomicInteger chunks=new AtomicInteger();long[] first={0};ByteArrayOutputStream streamed=new ByteArrayOutputStream();long submitted=SystemClock.elapsedRealtime();
            Object callback=Proxy.newProxyInstance(sink.getClassLoader(),new Class<?>[]{sink},(proxy,method,args)->{if(method.getName().equals("audio")){byte[] pcm=(byte[])args[0];if(chunks.getAndIncrement()==0)first[0]=SystemClock.elapsedRealtime()-submitted;streamed.write(pcm);return null;}if(method.getName().equals("hashCode"))return System.identityHashCode(proxy);if(method.getName().equals("equals"))return proxy==args[0];return "FixedSpeechSink";});
            byte[] pcm=(byte[])client.getClass().getMethod("synthesize",endpointType,String.class,sink).invoke(client,tts,TEXT,callback);check(pcm.length>0&&pcm.length%2==0&&chunks.get()>1&&Arrays.equals(pcm,streamed.toByteArray()),"actual_Android_TTS_receives_complete_streamed_PCM");
            observation.put("tts_chunks",chunks.get()).put("tts_pcm_bytes",pcm.length).put("tts_first_chunk_including_connect_ms",first[0]);
            AudioManager manager=context.getSystemService(AudioManager.class);AudioAttributes attributes=new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build();AudioFocusRequest focus=new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT).setAudioAttributes(attributes).build();check(manager.requestAudioFocus(focus)==AudioManager.AUDIOFOCUS_REQUEST_GRANTED,"foreground_app_audio_focus_granted");
            AudioTrack track=new AudioTrack.Builder().setAudioAttributes(attributes).setAudioFormat(new AudioFormat.Builder().setSampleRate(24000).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).setEncoding(AudioFormat.ENCODING_PCM_16BIT).build()).setBufferSizeInBytes(Math.max(24000,AudioTrack.getMinBufferSize(24000,AudioFormat.CHANNEL_OUT_MONO,AudioFormat.ENCODING_PCM_16BIT))).setTransferMode(AudioTrack.MODE_STREAM).build();long frames=0;
            try{boolean playing=false;for(int offset=0;offset<pcm.length;){int written=track.write(pcm,offset,Math.min(8192,pcm.length-offset),AudioTrack.WRITE_BLOCKING);if(written<=0)throw new Exception("AudioTrack write failed");offset+=written;if(!playing){track.play();playing=true;}}long end=SystemClock.elapsedRealtime()+15000;while(Integer.toUnsignedLong(track.getPlaybackHeadPosition())<pcm.length/2&&SystemClock.elapsedRealtime()<end)Thread.sleep(50);frames=Integer.toUnsignedLong(track.getPlaybackHeadPosition());check(frames>=pcm.length/2,"actual_device_AudioTrack_completed_real_provider_audio");}
            finally{try{track.stop();}catch(Exception ignored){}track.release();manager.abandonAudioFocusRequest(focus);}observation.put("actual_playback_frames",frames);
            byte[] wav=(byte[])type("SpeechApi").getMethod("wav16",byte[].class,int.class).invoke(null,pcm,24000);File file=new File(context.getFilesDir(),"bailian-fixed-speech.wav");try(FileOutputStream out=new FileOutputStream(file)){out.write(wav);}Object api=type("SpeechApi").getConstructor().newInstance();String text=(String)api.getClass().getMethod("transcribe",endpointType,File.class).invoke(api,stt,file);check(text.contains("手机语音连接测试")&&text.contains("语音识别"),"actual_Android_STT_matches_only_fixed_synthetic_phrase");observation.put("fixed_fixture_transcript",text);
            JSONArray cancelRounds=new JSONArray();
            for(int cancelRound=1;cancelRound<=3;cancelRound++){
            Object cancelClient=type("BailianRealtime").getConstructor().newInstance();AtomicInteger afterCancel=new AtomicInteger();AtomicBoolean cancelled=new AtomicBoolean();AtomicReference<Throwable> ended=new AtomicReference<>();Object cancelSink=Proxy.newProxyInstance(sink.getClassLoader(),new Class<?>[]{sink},(proxy,method,args)->{if(method.getName().equals("audio")){if(cancelled.get())afterCancel.incrementAndGet();else{cancelled.set(true);cancelClient.getClass().getMethod("cancel").invoke(cancelClient);}return null;}if(method.getName().equals("hashCode"))return System.identityHashCode(proxy);if(method.getName().equals("equals"))return proxy==args[0];return "CancelSpeechSink";});Thread worker=new Thread(()->{try{cancelClient.getClass().getMethod("synthesize",endpointType,String.class,sink).invoke(cancelClient,tts,"这是取消请求测试，不需要继续朗读。",cancelSink);}catch(Throwable e){ended.set(e);}});worker.start();worker.join(30000);
            Throwable cancelError=ended.get();while(cancelError instanceof InvocationTargetException)cancelError=cancelError.getCause();
            String cancelMessage=cancelError==null?"":String.valueOf(cancelError.getMessage());if(!secret.isEmpty())cancelMessage=cancelMessage.replace(secret,"[redacted]");
            JSONArray stack=new JSONArray();for(StackTraceElement frame:worker.getStackTrace())stack.put(frame.toString());
            JSONObject cancelDetail=new JSONObject();cancelDetail.put("round",cancelRound).put("cancel_requested",cancelled.get()).put("cancel_worker_alive",worker.isAlive()).put("cancel_worker_state",worker.getState().name()).put("cancel_late_audio_callbacks",afterCancel.get()).put("cancel_error_class",cancelError==null?"":cancelError.getClass().getSimpleName()).put("cancel_error",cancelMessage).put("cancel_worker_stack",stack);
            cancelRounds.put(cancelDetail);observation.put("cancel_rounds",cancelRounds);
            check(cancelled.get()&&!worker.isAlive()&&ended.get()!=null&&afterCancel.get()==0,"real_TTS_transport_cancel_stops_late_audio_callbacks_round_"+cancelRound);Thread.sleep(2000);
            }
            result.put("passed",true);
        }catch(Throwable e){try{Throwable cause=e instanceof InvocationTargetException?e.getCause():e;String message=String.valueOf(cause.getMessage());if(!secret.isEmpty())message=message.replace(secret,"[redacted]");result.put("passed",false).put("failure_class",cause.getClass().getSimpleName()).put("error",message);}catch(Exception ignored){}}
        try{result.put("checks",checks).put("observations",observation).put("real_provider",true).put("human_microphone",false).put("human_hearing",false).put("original_native_inference",false).put("uid",android.os.Process.myUid()).put("elapsed_s",(SystemClock.elapsedRealtime()-start)/1000.0);try(FileOutputStream out=new FileOutputStream(new File(context.getFilesDir(),"speech-instrumentation.json"))){out.write(result.toString(2).getBytes("UTF-8"));}}catch(Exception ignored){}
        Bundle output=new Bundle();output.putString("receipt",result.toString());finish(Activity.RESULT_OK,output);
    }
}
