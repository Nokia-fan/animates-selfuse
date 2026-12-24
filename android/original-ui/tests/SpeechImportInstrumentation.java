package local.animates.originalui.tests;

import android.app.*;import android.content.*;import android.os.*;
import java.io.*;import java.lang.reflect.*;import org.json.*;

/** Synthetic-only encrypted legacy chat + empty speech profile import regression. */
public final class SpeechImportInstrumentation extends Instrumentation {
    private Context context;private Bundle options;private JSONArray checks=new JSONArray();
    private Class<?> type(String n)throws Exception{return Class.forName("local.animates.selfuse."+n,true,context.getClassLoader());}
    private Object field(Object o,String n)throws Exception{return o.getClass().getField(n).get(o);}
    private void set(Object o,String n,Object v)throws Exception{o.getClass().getField(n).set(o,v);}
    private void check(boolean v,String n)throws Exception{checks.put(new JSONObject().put("name",n).put("passed",v));if(!v)throw new Exception(n);}
    @Override public void onCreate(Bundle args){super.onCreate(args);options=args;start();}
    @Override public void onStart(){context=getTargetContext();JSONObject result=new JSONObject();String phase=options.getString("phase","inspect");
        try{
            check(context.getPackageName().equals("inc.animation.animate.selfuse.validation"),"disposable_UID_only");
            if(phase.equals("seed")){
                Object chat=type("ClientConfig").getConstructor().newInstance();set(chat,"base","https://example.invalid/v1");set(chat,"model","synthetic-import-fixture");set(chat,"key","synthetic-chat-credential");type("ConfigStore").getMethod("save",Context.class,type("ClientConfig")).invoke(null,context,chat);
                Object voice=type("VoiceConfig").getConstructor().newInstance();for(String kind:new String[]{"tts","stt"}){Object e=field(voice,kind);set(e,"protocol","bailian-realtime");set(e,"base","wss://dashscope.aliyuncs.com/api-ws/v1/realtime");set(e,"model",kind.equals("tts")?"qwen3-tts-flash-realtime":"qwen3-asr-flash-realtime");set(e,"key","");set(e,"enabled",true);set(e,"voice","Cherry");set(e,"format","pcm");set(e,"sampleRate",kind.equals("tts")?24000:16000);}voice.getClass().getMethod("save",Context.class).invoke(voice,context);
                check(context.getSharedPreferences("selfuse_config",0).getString("secret_https://example.invalid/v1\nsynthetic-import-fixture","").length()>20,"prior_chat_key_actually_encrypted");check(!context.getSharedPreferences("selfuse_config",0).getAll().toString().contains("synthetic-chat-credential"),"prior_chat_key_not_plaintext");
            }else{
                check(options.getString("first_launch_import_succeeded","").equals("true"),"real_Application_import_finished_on_first_launch");
                Object voice=type("VoiceConfig").getMethod("load",Context.class).invoke(null,context);check(field(field(voice,"tts"),"key").equals("synthetic-speech-credential")&&field(field(voice,"stt"),"key").equals("synthetic-speech-credential"),"both_existing_speech_profiles_import_and_decrypt");check(!new File(context.getFilesDir(),"speech-private.json").exists(),"private_staging_removed");check(!context.getSharedPreferences("selfuse_voice",0).getAll().toString().contains("synthetic-speech-credential"),"speech_profile_keys_encrypted");Object chat=type("ConfigStore").getMethod("load",Context.class).invoke(null,context);check(field(chat,"key").equals("synthetic-chat-credential"),"prior_chat_key_preserved");check(!(Boolean)field(voice,"autoSpeak"),"private_import_keeps_auto_off");
            }
            result.put("passed",true);
        }catch(Throwable e){try{Throwable t=e instanceof InvocationTargetException?e.getCause():e;JSONArray stack=new JSONArray();for(StackTraceElement at:t.getStackTrace())if(stack.length()<8)stack.put(at.getClassName()+"."+at.getMethodName()+":"+at.getLineNumber());result.put("passed",false).put("failure_class",t.getClass().getName()).put("safe_stack",stack);}catch(Exception ignored){}}
        try{result.put("checks",checks).put("phase",phase).put("synthetic_only",true).put("provider_calls",0);try(FileOutputStream out=new FileOutputStream(new File(context.getFilesDir(),"speech-import-"+phase+".json"))){out.write(result.toString(2).getBytes("UTF-8"));}}catch(Exception ignored){}
        Bundle out=new Bundle();out.putString("receipt",result.toString());finish(Activity.RESULT_OK,out);
    }
}
