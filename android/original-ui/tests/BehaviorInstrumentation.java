package local.animates.originalui.tests;
import android.app.*;import android.content.*;import android.os.*;import java.lang.reflect.*;import java.util.concurrent.*;import java.util.concurrent.atomic.*;import org.json.*;
/** Synthetic controller failure/stop checks; no recording permission or service calls. */
public final class BehaviorInstrumentation extends Instrumentation {
    private Context context;private JSONArray checks=new JSONArray();
    private Class<?> type(String n)throws Exception{return Class.forName(n,true,context.getClassLoader());}
    private void set(Object o,String n,Object v)throws Exception{o.getClass().getField(n).set(o,v);}
    private void check(boolean v,String n)throws Exception{checks.put(new JSONObject().put("name",n).put("passed",v));if(!v)throw new Exception(n);}
    public void onCreate(Bundle b){super.onCreate(b);start();}
    public void onStart(){Bundle out=new Bundle();try{
        context=getTargetContext();check(context.getPackageName().equals("inc.animation.animate.selfuse.validation"),"QA_UID_only");check(context.checkSelfPermission("android.permission.RECORD_AUDIO")!=0,"no_microphone_permission_or_real_recording");
        Activity a=startActivitySync(new Intent().setClassName(context.getPackageName(),"local.animates.originalui.OriginalUiActivity").putExtra("screen","conversation").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        Class<?> voiceType=type("local.animates.selfuse.VoiceController"),engineType=type("local.animates.selfuse.VoiceController$Engine"),listenerType=type("local.animates.selfuse.VoiceController$Listener");AtomicInteger stops=new AtomicInteger();CountDownLatch failure=new CountDownLatch(1);
        Object engine=Proxy.newProxyInstance(context.getClassLoader(),new Class<?>[]{engineType},(p,m,args)->{if(m.getName().equals("ready"))return true;if(m.getName().equals("stop"))stops.incrementAndGet();return null;});
        Object listener=Proxy.newProxyInstance(context.getClassLoader(),new Class<?>[]{listenerType},(p,m,args)->{if(m.getName().equals("status")&&String.valueOf(args[0]).contains("语音输入失败"))failure.countDown();return null;});
        Object voice=voiceType.getConstructor(Activity.class,engineType,listenerType).newInstance(a,engine,listener);Class<?> cfgType=type("local.animates.selfuse.VoiceConfig");Object cfg=cfgType.getConstructor().newInstance(),stt=cfgType.getField("stt").get(cfg);set(stt,"enabled",true);set(stt,"base","https://example.invalid/v1");set(stt,"model","synthetic-no-permission");cfgType.getMethod("save",Context.class).invoke(cfg,context);
        runOnMainSync(()->{try{voiceType.getMethod("beginRecording").invoke(voice);}catch(Exception e){throw new RuntimeException(e);}});check(failure.await(15,TimeUnit.SECONDS),"missing_permission_reports_recording_failure");Thread.sleep(150);check(!(Boolean)voiceType.getMethod("isRecording").invoke(voice),"recording_flag_cleared_after_failure");
        Class<?> conversation=type("local.animates.originalui.OriginalConversation");Field active=conversation.getDeclaredField("active");active.setAccessible(true);Object current=((java.lang.ref.WeakReference<?>)active.get(null)).get();Field voiceField=conversation.getDeclaredField("voice");voiceField.setAccessible(true);voiceField.set(current,voice);Method action=conversation.getDeclaredMethod("action",Object.class);action.setAccessible(true);Object stop=type("mr.x").getField("a").get(null);int previous=stops.get();
        runOnMainSync(()->{try{action.invoke(current,stop);}catch(Exception e){throw new RuntimeException(e);}});check(stops.get()==previous+1,"original_stop_event_reaches_voice_engine_stop");
        runOnMainSync(()->{try{voiceType.getMethod("close").invoke(voice);voiceField.set(current,null);}catch(Exception e){throw new RuntimeException(e);}});out.putString("receipt",new JSONObject().put("passed",true).put("checks",checks).put("provider_calls",0).toString());finish(Activity.RESULT_OK,out);
    }catch(Throwable e){try{out.putString("receipt",new JSONObject().put("passed",false).put("checks",checks).put("failure_class",e.getClass().getName()).toString());}catch(Exception ignored){}finish(Activity.RESULT_CANCELED,out);}}
}
