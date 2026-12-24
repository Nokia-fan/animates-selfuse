package local.animates.originalui;

import android.app.*;
import android.net.*;
import android.widget.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
import local.animates.selfuse.*;

/** One-shot USB provisioning, opened only from the visible settings dialog. No exported component. */
final class ConnectedSetup {
    private ConnectedSetup() {}
    static void show(Activity activity,Runnable saved){
        final LocalServerSocket server;
        try{server=new LocalServerSocket(activity.getPackageName()+".setup");}
        catch(IOException e){Toast.makeText(activity,"导入通道未打开，请重试",Toast.LENGTH_LONG).show();return;}
        SettingsPage dialog=new SettingsPage.Builder(activity).setTitle("从已连接电脑导入 API")
            .setMessage("等待电脑通过已授权的 ADB 连接发送聊天与语音配置。密钥加密保存在本设备。")
            .setNegativeButton("取消",null).create();
        java.util.concurrent.atomic.AtomicBoolean open=new java.util.concurrent.atomic.AtomicBoolean(true);
        Runnable close=()->{open.set(false);try{server.close();}catch(IOException ignored){}};
        dialog.setOnDismissListener(d->close.run());dialog.show();
        new android.os.Handler(activity.getMainLooper()).postDelayed(()->{if(open.get()&&dialog.isShowing())dialog.dismiss();},60000);
        new Thread(()->{
            try(LocalSocket socket=server.accept()){
                int uid=socket.getPeerCredentials().getUid();
                if(uid!=0 && uid!=2000)throw new IOException("电脑连接未经授权");
                socket.setSoTimeout(15000);
                DataInputStream input=new DataInputStream(socket.getInputStream());
                int len=input.readInt();if(len<=0||len>32768)throw new IOException("配置长度无效");
                byte[] bytes=new byte[len];input.readFully(bytes);
                JSONObject data=new JSONObject(new String(bytes,StandardCharsets.UTF_8));
                ClientConfig chat=ClientConfig.fromJson(data.getJSONObject("chat"));
                VoiceConfig voice=VoiceConfig.load(activity);
                voice.tts.protocol="cosyvoice";voice.tts.base=AniDefaults.URL;voice.tts.model=AniDefaults.MODEL;
                voice.tts.voice=AniDefaults.VOICE;voice.tts.format="pcm";voice.tts.sampleRate=24000;voice.tts.speed=1.0;
                AniDefaults.applyDesktopVoice(activity,voice.tts);
                voice.tts.enabled=true;voice.autoSpeak=true;voice.tts.key=data.getString("ttsKey");
                voice.stt.protocol="bailian-realtime";voice.stt.base="wss://dashscope.aliyuncs.com/api-ws/v1/realtime";
                voice.stt.model="qwen3-asr-flash-realtime";voice.stt.sampleRate=16000;voice.stt.format="pcm";voice.stt.language="zh";
                voice.stt.key=data.getString("sttKey");voice.stt.enabled=!voice.stt.key.isEmpty();
                if(chat.key.isEmpty()||voice.tts.key.isEmpty())throw new IOException("缺少密钥");
                chat.endpoint();voice.tts.url("tts");if(voice.stt.enabled)voice.stt.url("stt");
                if(!open.compareAndSet(true,false))throw new IOException("导入已取消");
                ConfigStore.save(activity,chat);voice.save(activity);
                ClientConfig check=ConfigStore.load(activity);VoiceConfig audio=VoiceConfig.load(activity);
                if(!check.key.equals(chat.key)||!audio.tts.key.equals(voice.tts.key)||!audio.stt.key.equals(voice.stt.key))throw new IOException("配置读回失败");
                socket.getOutputStream().write(1);socket.getOutputStream().flush();
                activity.runOnUiThread(()->{dialog.dismiss();saved.run();Toast.makeText(activity,"聊天和阿妮语音已就绪",Toast.LENGTH_LONG).show();});
            }catch(Exception e){if(!activity.isDestroyed())activity.runOnUiThread(()->{if(dialog.isShowing()){dialog.dismiss();Toast.makeText(activity,"导入未完成，请重新连接",Toast.LENGTH_LONG).show();}});}
            finally{close.run();}
        },"ani-api-setup").start();
    }
}
