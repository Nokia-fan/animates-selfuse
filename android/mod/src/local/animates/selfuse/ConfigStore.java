package local.animates.selfuse;

import android.content.Context;
import android.content.SharedPreferences;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.util.Base64;
import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.security.KeyStore;
import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;
import org.json.JSONObject;

public final class ConfigStore {
    private static final String ALIAS="animates_selfuse_api_key";
    private static SharedPreferences prefs(Context c){return c.getSharedPreferences("selfuse_config",Context.MODE_PRIVATE);}
    private static SecretKey secret() throws Exception {
        KeyStore k=KeyStore.getInstance("AndroidKeyStore");k.load(null);
        if(k.containsAlias(ALIAS))return (SecretKey)k.getKey(ALIAS,null);
        KeyGenerator g=KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES,"AndroidKeyStore");
        g.init(new KeyGenParameterSpec.Builder(ALIAS,KeyProperties.PURPOSE_ENCRYPT|KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).build());
        return g.generateKey();
    }
    private static String encrypt(String s) throws Exception {
        if(s.isEmpty())return "";
        Cipher c=Cipher.getInstance("AES/GCM/NoPadding");c.init(Cipher.ENCRYPT_MODE,secret());
        return Base64.encodeToString(c.getIV(),Base64.NO_WRAP)+":"+Base64.encodeToString(c.doFinal(s.getBytes(StandardCharsets.UTF_8)),Base64.NO_WRAP);
    }
    private static String decrypt(String s) throws Exception {
        if(s.isEmpty())return "";
        String[] a=s.split(":",2);Cipher c=Cipher.getInstance("AES/GCM/NoPadding");
        c.init(Cipher.DECRYPT_MODE,secret(),new GCMParameterSpec(128,Base64.decode(a[0],Base64.NO_WRAP)));
        return new String(c.doFinal(Base64.decode(a[1],Base64.NO_WRAP)),StandardCharsets.UTF_8);
    }
    public static synchronized ClientConfig load(Context context) throws Exception {
        SharedPreferences p=prefs(context);ClientConfig c=ClientConfig.fromJson(new JSONObject(p.getString("current","{}")));
        c.key=decrypt(p.getString("secret_"+c.profileId(),""));c.character=p.getString("character",c.character);return c;
    }
    public static synchronized void save(Context context,ClientConfig c) throws Exception {
        c.endpoint();SharedPreferences p=prefs(context);JSONObject o=c.json(false);
        if(!p.edit().putString("current",o.toString()).putString("profile_"+c.profileId(),o.toString())
            .putString("secret_"+c.profileId(),encrypt(c.key)).commit())throw new Exception("无法保存本机 API 配置");
    }
    public static void character(Context context,String id){prefs(context).edit().putString("character",id).apply();}
    public static synchronized ClientConfig profile(Context context,String base,String model) throws Exception {
        ClientConfig c=new ClientConfig();c.base=base.trim();c.model=model.trim();
        String raw=prefs(context).getString("profile_"+c.profileId(),null);
        if(raw!=null)c=ClientConfig.fromJson(new JSONObject(raw));
        c.key=decrypt(prefs(context).getString("secret_"+c.profileId(),""));return c;
    }
    public static void importPrivateProvision(Context c) {
        File f=new File(c.getFilesDir(),"selfuse-private.json");
        if(!f.isFile())return;
        try{ClientConfig cfg=ClientConfig.fromJson(new JSONObject(new String(Files.readAllBytes(f.toPath()),StandardCharsets.UTF_8)));
            save(c,cfg);if(!f.delete())throw new Exception("private staging cleanup failed");
        }catch(Exception e){android.util.Log.e("SelfUse","Private config import failed ("+e.getClass().getSimpleName()+")");}
    }
}
