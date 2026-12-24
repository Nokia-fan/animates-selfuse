package local.animates.friends;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.content.Context;
import android.database.Cursor;
import android.net.Uri;
import android.util.Log;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import local.animates.selfuse.ClientConfig;
import local.animates.selfuse.ConfigStore;
import local.animates.selfuse.VoiceConfig;
import org.json.JSONObject;

/** Installs defaults only into stores that have never been saved on this device. */
public final class FriendDefaults extends ContentProvider {
    @Override public boolean onCreate() {
        Context ctx = getContext();
        boolean newChat = !ctx.getSharedPreferences("selfuse_config", 0).contains("current");
        boolean newVoice = !ctx.getSharedPreferences("selfuse_voice", 0).contains("current");
        if (!newChat && !newVoice) return true;
        try (InputStream in = ctx.getAssets().open("selfuse/friend-api.json")) {
            JSONObject defaults = new JSONObject(new String(in.readAllBytes(), StandardCharsets.UTF_8));
            if (newChat) ConfigStore.save(ctx, ClientConfig.fromJson(defaults.getJSONObject("chat")));
            if (newVoice) {
                VoiceConfig voice = VoiceConfig.load(ctx);
                voice.tts.key = defaults.getString("ttsKey");
                voice.stt.key = defaults.getString("sttKey");
                voice.stt.enabled = true;
                voice.stt.base = "wss://dashscope.aliyuncs.com/api-ws/v1/realtime";
                voice.stt.protocol = "bailian-realtime";
                voice.stt.model = "qwen3-asr-flash-realtime";
                voice.stt.sampleRate = 16000;
                voice.stt.format = "pcm";
                voice.save(ctx);
            }
            return true;
        } catch (Exception e) {
            Log.e("AniFriends", "Default API setup failed (" + e.getClass().getSimpleName() + ")");
            return false;
        }
    }
    @Override public String getType(Uri uri) { return null; }
    @Override public Cursor query(Uri uri,String[] columns,String where,String[] args,String order) { throw new UnsupportedOperationException(); }
    @Override public Uri insert(Uri uri,ContentValues values) { throw new UnsupportedOperationException(); }
    @Override public int delete(Uri uri,String where,String[] args) { throw new UnsupportedOperationException(); }
    @Override public int update(Uri uri,ContentValues values,String where,String[] args) { throw new UnsupportedOperationException(); }
}
