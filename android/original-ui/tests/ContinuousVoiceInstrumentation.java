package local.animates.originalui.tests;
import android.app.*;import android.content.*;import android.os.*;import java.lang.reflect.*;import java.util.*;import java.util.concurrent.atomic.AtomicReference;import org.json.*;
/** Controller checks use synthetic transcripts only, never start the microphone. */
public final class ContinuousVoiceInstrumentation extends Instrumentation {
    Context context;Object controller,voice;JSONArray checks=new JSONArray();
    interface Work{void run()throws Exception;}
    void main(Work task)throws Exception{AtomicReference<Throwable> e=new AtomicReference<>();runOnMainSync(()->{try{task.run();}catch(Throwable x){e.set(x);}});if(e.get()!=null)throw new Exception(e.get());}
    Object get(Object o,String n)throws Exception{Field f=o.getClass().getDeclaredField(n);f.setAccessible(true);return f.get(o);}
    void set(Object o,String n,Object v)throws Exception{Field f=o.getClass().getDeclaredField(n);f.setAccessible(true);f.set(o,v);}
    void call(Object o,String n,Class<?>[] types,Object...v)throws Exception{Method m=o.getClass().getDeclaredMethod(n,types);m.setAccessible(true);m.invoke(o,v);}
    void check(boolean v,String n)throws Exception{checks.put(new JSONObject().put("name",n).put("passed",v));if(!v)throw new Exception(n);}
    public void onCreate(Bundle b){super.onCreate(b);start();}
    public void onStart(){JSONObject result=new JSONObject();Bundle out=new Bundle();try{
        context=getTargetContext();check(context.getPackageName().equals("inc.animation.animate.selfuse.validation"),"QA_only");
        Activity a=startActivitySync(new Intent().setClassName(context.getPackageName(),"local.animates.originalui.OriginalUiActivity").putExtra("screen","conversation").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        Class<?> c=Class.forName("local.animates.originalui.OriginalConversation",true,context.getClassLoader());Field f=c.getDeclaredField("active");f.setAccessible(true);controller=((java.lang.ref.WeakReference<?>)f.get(null)).get();voice=get(controller,"voice");check(voice!=null&&!((Boolean)get(controller,"continuous")),"continuous_defaults_off");
        Object cfg=get(controller,"config");check(((String)cfg.getClass().getField("base").get(cfg)).startsWith("http://127.0.0.1:"),"loopback_chat_only");
        Object listener=get(voice,"listener"),store=get(controller,"store");Method count=store.getClass().getMethod("count",String.class);int before=(Integer)count.invoke(store,"Yuki");
        main(()->{((Object[])get(controller,"values"))[0]="";store.getClass().getMethod("draft",String.class,String.class).invoke(store,"Yuki","");});
        main(()->{set(controller,"continuous",true);call(listener,"transcript",new Class<?>[]{String.class},"CONTINUOUS_FIXED_SUCCESS");});
        long until=SystemClock.elapsedRealtime()+15000;while(get(controller,"request")!=null&&SystemClock.elapsedRealtime()<until)Thread.sleep(50);
        check((Integer)count.invoke(store,"Yuki")==before+2,"synthetic_transcript_auto_submits_and_archives_complete_pair");check((Boolean)get(controller,"continuous"),"successful_reply_keeps_explicit_mode_enabled");
        main(()->{set(voice,"recording",true);((Runnable)get(controller,"listenAgain")).run();((Handler)get(controller,"voiceLoop")).removeCallbacksAndMessages(null);});check((Boolean)get(voice,"recording")&&get(voice,"recorder")==null,"busy_controller_does_not_start_second_microphone");main(()->set(voice,"recording",false));
        main(()->call(listener,"transcript",new Class<?>[]{String.class},"CONTINUOUS_FIXED_ERROR"));until=SystemClock.elapsedRealtime()+15000;while(get(controller,"request")!=null&&SystemClock.elapsedRealtime()<until)Thread.sleep(50);check(!((Boolean)get(controller,"continuous")),"API_failure_disables_loop_instead_of_resubmitting");
        main(()->{set(controller,"continuous",true);call(listener,"failed",new Class<?>[0]);});check(!((Boolean)get(controller,"continuous")),"STT_TTS_failure_disables_loop");
        main(()->{set(controller,"continuous",true);call(listener,"transcript",new Class<?>[]{String.class},"  ");});check(!((Boolean)get(controller,"continuous"))&&get(controller,"request")==null,"empty_transcript_stops_without_API_request");
        Object[] values=(Object[])get(controller,"values");
        main(()->{values[0]="TYPED_DRAFT";set(controller,"continuous",true);call(listener,"transcript",new Class<?>[]{String.class},"RECOGNIZED_FIXED");});
        check("TYPED_DRAFT\nRECOGNIZED_FIXED".equals(values[0])&&get(controller,"request")==null&&!((Boolean)get(controller,"continuous")),"recognition_preserves_typed_draft_and_requires_confirmation");
        check(values[0].equals(store.getClass().getMethod("draft",String.class).invoke(store,"Yuki")),"merged_voice_draft_persisted");
        main(()->call(listener,"transcript",new Class<?>[]{String.class},"  "));
        check("TYPED_DRAFT\nRECOGNIZED_FIXED".equals(values[0]),"empty_recognition_preserves_existing_draft");
        main(()->{set(controller,"continuous",true);call(controller,"lifecycle",new Class<?>[]{String.class},"onPause");});check(!((Boolean)get(controller,"continuous")),"background_disables_continuous_mode");
        main(()->{set(controller,"continuous",true);call(controller,"shown",new Class<?>[]{boolean.class},false);});check(!((Boolean)get(controller,"continuous")),"leaving_conversation_disables_continuous_mode");
        main(()->{set(controller,"continuous",true);c.getMethod("stopCurrent",Activity.class).invoke(null,a);});check(!((Boolean)get(controller,"continuous")),"stop_action_disables_continuous_mode");result.put("passed",true);
    }catch(Throwable e){try{result.put("passed",false).put("error",String.valueOf(e.getMessage()));}catch(Exception ignored){}}
    finally{if(controller!=null)try{main(()->call(controller,"endContinuous",new Class<?>[0]));}catch(Exception ignored){}}
    try{result.put("checks",checks).put("real_microphone",false).put("real_provider",false);out.putString("receipt",result.toString());}catch(Exception ignored){}finish(Activity.RESULT_OK,out);}
}
