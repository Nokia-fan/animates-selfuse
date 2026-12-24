package local.animates.selfuse;

import android.content.Context;
import android.content.SharedPreferences;
import android.security.keystore.*;
import android.util.Base64;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.security.KeyStore;
import javax.crypto.*;
import javax.crypto.spec.GCMParameterSpec;
import org.json.*;

/** Separate user-owned compatible speech API profiles; never copies Windows/LLM keys. */
public final class VoiceConfig {
    private static final String ALIAS="animates_selfuse_voice_keys";
    public Endpoint tts=new Endpoint(),stt=new Endpoint();
    public boolean autoSpeak=false;
    public VoiceConfig(){tts.model="tts-1";stt.model="whisper-1";}
    public static final class Endpoint {
        public String base="",model="",key="",voice="alloy",format="wav",language="zh";
        public boolean enabled=false;public int sampleRate=24000;public double speed=1.0;
        String id(){return base.replaceAll("/+$","")+"\n"+model;}
        public String url(String kind)throws Exception {
            URI u=new URI(base.trim());boolean local="localhost".equals(u.getHost())||"127.0.0.1".equals(u.getHost());
            if(u.getHost()==null||u.getUserInfo()!=null||u.getRawQuery()!=null||u.getFragment()!=null||(!"https".equalsIgnoreCase(u.getScheme())&&!(local&&"http".equalsIgnoreCase(u.getScheme()))))throw new Exception("语音服务地址须为HTTPS，且不含凭据或查询参数");
            if(model.trim().isEmpty())throw new Exception("请填写语音模型");
            if(!format.equals("wav")&&!format.equals("pcm"))throw new Exception("TTS响应格式仅支持WAV或PCM16");
            if(sampleRate<8000||sampleRate>48000||!Double.isFinite(speed)||speed<0.25||speed>4)throw new Exception("采样率或语速超出范围");
            String suffix=kind.equals("tts")?"/audio/speech":"/audio/transcriptions";String b=base.trim().replaceAll("/+$","");return b.endsWith(suffix)?b:b+suffix;
        }
        JSONObject json()throws Exception{return new JSONObject().put("base",base).put("model",model).put("voice",voice).put("format",format).put("language",language).put("enabled",enabled).put("sampleRate",sampleRate).put("speed",speed);}
        static Endpoint from(JSONObject o){Endpoint e=new Endpoint();e.base=o.optString("base").trim();e.model=o.optString("model").trim();e.voice=o.optString("voice","alloy");e.format=o.optString("format","wav");e.language=o.optString("language","zh");e.enabled=o.optBoolean("enabled");e.sampleRate=o.optInt("sampleRate",24000);e.speed=o.optDouble("speed",1);return e;}
    }
    private static SecretKey secret()throws Exception {KeyStore store=KeyStore.getInstance("AndroidKeyStore");store.load(null);if(store.containsAlias(ALIAS))return (SecretKey)store.getKey(ALIAS,null);KeyGenerator g=KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES,"AndroidKeyStore");g.init(new KeyGenParameterSpec.Builder(ALIAS,KeyProperties.PURPOSE_ENCRYPT|KeyProperties.PURPOSE_DECRYPT).setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).build());return g.generateKey();}
    private static String protect(String text)throws Exception {if(text.isEmpty())return "";Cipher c=Cipher.getInstance("AES/GCM/NoPadding");c.init(Cipher.ENCRYPT_MODE,secret());return Base64.encodeToString(c.getIV(),Base64.NO_WRAP)+":"+Base64.encodeToString(c.doFinal(text.getBytes(StandardCharsets.UTF_8)),Base64.NO_WRAP);}
    private static String reveal(String text)throws Exception {if(text.isEmpty())return "";String[] parts=text.split(":",2);Cipher c=Cipher.getInstance("AES/GCM/NoPadding");c.init(Cipher.DECRYPT_MODE,secret(),new GCMParameterSpec(128,Base64.decode(parts[0],Base64.NO_WRAP)));return new String(c.doFinal(Base64.decode(parts[1],Base64.NO_WRAP)),StandardCharsets.UTF_8);}
    public static VoiceConfig load(Context context)throws Exception {
        SharedPreferences p=context.getSharedPreferences("selfuse_voice",0);JSONObject raw=new JSONObject(p.getString("current","{}"));VoiceConfig v=new VoiceConfig();
        if(raw.has("tts"))v.tts=Endpoint.from(raw.getJSONObject("tts"));if(raw.has("stt"))v.stt=Endpoint.from(raw.getJSONObject("stt"));v.autoSpeak=raw.optBoolean("autoSpeak");
        v.tts.key=reveal(p.getString("secret_tts_"+v.tts.id(),""));v.stt.key=reveal(p.getString("secret_stt_"+v.stt.id(),""));return v;
    }
    public void save(Context context)throws Exception {
        if(tts.enabled)tts.url("tts");if(stt.enabled)stt.url("stt");if(autoSpeak&&!tts.enabled)throw new Exception("自动朗读需要先启用TTS服务");
        JSONObject raw=new JSONObject().put("tts",tts.json()).put("stt",stt.json()).put("autoSpeak",autoSpeak);
        if(!context.getSharedPreferences("selfuse_voice",0).edit().putString("current",raw.toString()).putString("secret_tts_"+tts.id(),protect(tts.key)).putString("secret_stt_"+stt.id(),protect(stt.key)).commit())throw new Exception("本机语音配置保存失败");
    }
}
