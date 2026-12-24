package local.animates.selfuse;

import android.app.Activity;
import android.media.*;
import android.os.*;
import java.io.*;
import java.util.*;
import java.util.concurrent.*;

/** User-owned speech APIs plus original character inference/audio callbacks. */
public final class VoiceController {
    public interface Engine {boolean ready();void pcm(String id,byte[] pcm);void stop();}
    public interface Listener {void status(String text);void transcript(String text);}
    private final Activity activity;private final Engine engine;private final Listener listener;private final Handler ui=new Handler(Looper.getMainLooper());
    private volatile int generation;private volatile SpeechApi api;private volatile Playback playback;private volatile AudioRecord recorder;private volatile boolean recording,uploadRecording;
    private volatile String speechId="";private boolean closed;
    public VoiceController(Activity a,Engine e,Listener l){activity=a;engine=e;listener=l;}
    private void status(int token,String text){ui.post(()->{if(!closed&&token==generation)listener.status(text);});}
    public void stop(){boolean active=api!=null||recording||playback!=null||!speechId.isEmpty();generation++;SpeechApi old=api;api=null;if(old!=null)old.cancel();recording=false;uploadRecording=false;AudioRecord mic=recorder;if(mic!=null)try{mic.stop();}catch(Exception ignored){}Playback p=playback;playback=null;if(p!=null)p.cancel();speechId="";engine.stop();if(active&&!closed)listener.status("语音已停止");}
    public void close(){stop();closed=true;}
    public void auto(String text){try{VoiceConfig c=VoiceConfig.load(activity);if(c.autoSpeak&&c.tts.enabled)speak(c.tts,text);}catch(Exception e){listener.status("语音配置读取失败，请检查设置");}}
    public void speak(String text){try{speak(VoiceConfig.load(activity).tts,text);}catch(Exception e){listener.status(e.getMessage());}}
    public void speak(VoiceConfig.Endpoint endpoint,String text){
        if(!engine.ready()){listener.status("角色尚未就绪，请稍后朗读");return;}stop();final int token=generation;final String id=UUID.randomUUID().toString();SpeechApi client=new SpeechApi();api=client;status(token,"正在请求TTS API…");
        new Thread(()->{try{SpeechApi.Audio result=client.synthesize(endpoint,text);byte[] pcm=result.mono24kPcm16();if(pcm.length>24000*2*120)throw new Exception("单次语音超过两分钟，请分段朗读");ui.post(()->{if(closed||token!=generation)return;if(!engine.ready()){listener.status("角色已改变或尚未就绪，朗读取消");return;}speechId=id;api=null;listener.status("语音已合成，正在驱动角色");engine.pcm(id,pcm);});}catch(Exception e){status(token,"TTS失败："+e.getMessage());}},"selfuse-tts").start();
    }
    public void nativeAudio(String id,byte[] pcm,boolean first){
        if(closed||speechId.isEmpty()||!speechId.equals(id))return;Playback p=playback;
        if(first){if(p!=null)p.cancel();p=new Playback(generation,id);playback=p;p.start();}
        if(p==null||!p.id.equals(id)||!p.queue.offer(pcm.clone())){stop();listener.status("播放队列异常，朗读已停止");}
    }
    public void nativeDone(String id){Playback p=playback;if(p!=null&&p.id.equals(id))p.done=true;}
    public void nativeInterrupted(String id){if(id.equals(speechId)){Playback p=playback;playback=null;if(p!=null)p.cancel();speechId="";}}
    private final class Playback extends Thread {
        final int token;final String id;final BlockingQueue<byte[]> queue=new LinkedBlockingQueue<>(128);volatile boolean cancelled,done;volatile AudioTrack track;
        Playback(int token,String id){super("selfuse-audio");this.token=token;this.id=id;}
        void cancel(){cancelled=true;queue.clear();AudioTrack t=track;if(t!=null)try{t.pause();t.flush();t.stop();}catch(Exception ignored){}interrupt();}
        @Override public void run(){
            AudioManager manager=(AudioManager)activity.getSystemService(Activity.AUDIO_SERVICE);AudioFocusRequest focus=null;long frames=0;boolean started=false;long deadline=SystemClock.elapsedRealtime()+150000;
            try{
                AudioAttributes attributes=new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build();
                focus=new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT).setAudioAttributes(attributes).setOnAudioFocusChangeListener(change->{if(change==AudioManager.AUDIOFOCUS_LOSS||change==AudioManager.AUDIOFOCUS_LOSS_TRANSIENT)ui.post(()->{if(token==generation)stop();});},ui).build();
                if(manager==null||manager.requestAudioFocus(focus)!=AudioManager.AUDIOFOCUS_REQUEST_GRANTED)throw new Exception("未获得音频焦点");
                int minimum=AudioTrack.getMinBufferSize(24000,AudioFormat.CHANNEL_OUT_MONO,AudioFormat.ENCODING_PCM_16BIT);if(minimum<=0)throw new Exception("设备不支持当前播放格式");
                track=new AudioTrack.Builder().setAudioAttributes(attributes).setAudioFormat(new AudioFormat.Builder().setSampleRate(24000).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).setEncoding(AudioFormat.ENCODING_PCM_16BIT).build()).setBufferSizeInBytes(Math.max(minimum,24000)).setTransferMode(AudioTrack.MODE_STREAM).build();
                while(!cancelled&&token==generation&&SystemClock.elapsedRealtime()<deadline){
                    byte[] pcm=queue.poll(100,TimeUnit.MILLISECONDS);
                    if(pcm!=null){for(int offset=0;offset<pcm.length&&!cancelled&&token==generation;){int n=track.write(pcm,offset,Math.min(8192,pcm.length-offset),AudioTrack.WRITE_BLOCKING);if(n<=0)throw new Exception("音频写入失败");offset+=n;frames+=n/2;if(!started){track.play();started=true;status(token,"正在朗读");}}}
                    else if(done&&Integer.toUnsignedLong(track.getPlaybackHeadPosition())>=frames){status(token,"朗读完成");break;}
                }
                if(!cancelled&&token==generation&&SystemClock.elapsedRealtime()>=deadline)status(token,"朗读等待超时，已停止");
            }catch(InterruptedException ignored){}catch(Exception e){status(token,"播放失败："+e.getMessage());}
            finally{AudioTrack t=track;track=null;if(t!=null){try{t.stop();}catch(Exception ignored){}t.release();}if(focus!=null&&manager!=null)manager.abandonAudioFocusRequest(focus);ui.post(()->{if(playback==this){playback=null;if(id.equals(speechId))speechId="";}});}
        }
    }
    public void beginRecording(){
        final VoiceConfig.Endpoint cfg;try{cfg=VoiceConfig.load(activity).stt;cfg.url("stt");if(!cfg.enabled)throw new Exception("请先启用STT API");}catch(Exception e){listener.status(e.getMessage());return;}
        stop();final int token=generation;recording=true;uploadRecording=false;listener.status("正在录音，松开后交给STT；识别结果先填入输入框（最长30秒）");
        new Thread(()->{
            File wav=null;AudioRecord mic=null;
            try{
                int min=AudioRecord.getMinBufferSize(16000,AudioFormat.CHANNEL_IN_MONO,AudioFormat.ENCODING_PCM_16BIT);if(min<=0)throw new Exception("设备不支持录音格式");
                mic=new AudioRecord(MediaRecorder.AudioSource.VOICE_RECOGNITION,16000,AudioFormat.CHANNEL_IN_MONO,AudioFormat.ENCODING_PCM_16BIT,Math.max(min*2,8192));recorder=mic;
                if(mic.getState()!=AudioRecord.STATE_INITIALIZED)throw new Exception("麦克风初始化失败");
                if(!recording||token!=generation)return;mic.startRecording();ByteArrayOutputStream audio=new ByteArrayOutputStream();byte[] buffer=new byte[4096];
                while(recording&&token==generation&&audio.size()<16000*2*30){int n=mic.read(buffer,0,buffer.length);if(n>0)audio.write(buffer,0,n);else if(recording)throw new Exception("麦克风读取失败");}
                if(token==generation&&audio.size()>=16000*2*30){recording=false;uploadRecording=true;}try{mic.stop();}catch(Exception ignored){}mic.release();if(recorder==mic)recorder=null;mic=null;
                if(token!=generation||!uploadRecording)return;if(audio.size()<3200)throw new Exception("录音太短，请重新按住说话");
                wav=new File(activity.getCacheDir(),"stt-"+UUID.randomUUID()+".wav");try(OutputStream out=new FileOutputStream(wav)){out.write(SpeechApi.wav16(audio.toByteArray(),16000));}SpeechApi client=new SpeechApi();api=client;status(token,"正在请求STT API…");String result=client.transcribe(cfg,wav);ui.post(()->{if(!closed&&token==generation){api=null;listener.transcript(result);listener.status("识别完成，请确认文字后发送");}});
            }catch(Exception e){status(token,"语音输入失败："+e.getMessage());}
            finally{if(mic!=null){try{mic.stop();}catch(Exception ignored){}mic.release();}if(wav!=null&&!wav.delete())android.util.Log.w("SelfUseVoice","Temporary recording cleanup failed");}
        },"selfuse-stt").start();
    }
    public void finishRecording(boolean transcribe){if(!recording)return;uploadRecording=transcribe;recording=false;AudioRecord mic=recorder;if(mic!=null)try{mic.stop();}catch(Exception ignored){}}
}
