package local.animates.friends;

import android.app.Activity;
import android.app.Instrumentation;
import android.content.Context;
import android.os.Bundle;
import java.io.File;
import java.nio.file.Files;
import java.util.Collections;
import local.animates.selfuse.*;

public final class FriendChecks extends Instrumentation {
    private String action;
    @Override public void onCreate(Bundle args) { super.onCreate(args); action=args.getString("action","defaults"); start(); }
    @Override public void onStart() {
        Bundle receipt=new Bundle();
        try {
            Context ctx=getTargetContext();
            String packageName = ctx.getPackageName();
            if (!packageName.equals("inc.animation.animate.selfuse.anifriends.validation")
                && !packageName.equals("inc.animation.animate.selfuse.anitrial.embedded.validation")) throw new IllegalStateException();
            if (ctx.getResources().getIdentifier("ic_launcher","mipmap",ctx.getPackageName())!=0x7f0e0000) throw new IllegalStateException("resource package");
            ClientConfig chat=ConfigStore.load(ctx);
            VoiceConfig voice=VoiceConfig.load(ctx);
            if (action.equals("edited")) {
                if (!chat.model.equals("friends-edit-test") || !chat.key.isEmpty() || voice.autoSpeak || !voice.stt.key.equals("friends-override")) throw new IllegalStateException();
            } else if (action.equals("edit")) {
                chat.model="friends-edit-test";chat.key="";
                ConfigStore.save(ctx,chat);
                voice.autoSpeak=false;voice.stt.key="friends-override";voice.save(ctx);
            } else {
                VoiceConfig expected = new VoiceConfig();
                AniDefaults.applyDesktopVoice(ctx,expected.tts);
                if (chat.key.isEmpty() || voice.tts.key.isEmpty() || voice.stt.key.isEmpty() || !voice.autoSpeak || !voice.tts.enabled || !voice.stt.enabled || !voice.tts.voice.equals(expected.tts.voice)) throw new IllegalStateException();
                receipt.putBoolean("defaults",true);
                if (action.equals("chat")) {
                    new ApiClient().execute(chat,Collections.emptyList(),"请简单打个招呼。",new ApiClient.Listener(){
                        public void delta(String s) {}
                        public void complete(String s){receipt.putBoolean("chat",!s.trim().isEmpty());}
                        public void error(String ignored){receipt.putBoolean("chat",false);}
                    });
                    if(!receipt.getBoolean("chat")) throw new IllegalStateException();
                }
                if (action.equals("voice")) {
                    SpeechApi.Audio audio=new SpeechApi().synthesize(voice.tts,"你好，很高兴见到你。");
                    int peak=0; for(int i=0;i+1<audio.pcm16.length;i+=2)
                        peak=Math.max(peak,Math.abs((short)((audio.pcm16[i]&255)|(audio.pcm16[i+1]<<8))));
                    receipt.putInt("ttsPeak",peak); if(peak==0) throw new IllegalStateException();
                    File fixture=new File(ctx.getCacheDir(),"friend-qa.wav");
                    try {
                        Files.write(fixture.toPath(),SpeechApi.wav16(audio.pcm16,24000));
                        String heard=new SpeechApi().transcribe(voice.stt,fixture);
                        receipt.putBoolean("asr",heard.contains("你好")||heard.contains("见到")||heard.contains("高兴"));
                        if (!receipt.getBoolean("asr")) throw new IllegalStateException();
                    } finally { fixture.delete(); }
                }
            }
            receipt.putBoolean("passed",true);
        } catch(Exception e) {receipt.putBoolean("passed",false);receipt.putString("errorType",e.getClass().getSimpleName());}
        finish(Activity.RESULT_OK,receipt);
    }
}
