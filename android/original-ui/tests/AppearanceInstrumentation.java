package local.animates.originalui.tests;
import android.app.*;import android.content.*;import android.os.*;import android.graphics.Bitmap;import org.json.*;import java.lang.reflect.*;import java.io.*;import java.util.concurrent.atomic.AtomicReference;
/** Original UI owner + real JNI wardrobe, no network/model credentials. */
public final class AppearanceInstrumentation extends Instrumentation {
    private Context context;private Activity activity;private Object conversation,runtime;private final JSONArray checks=new JSONArray();private final JSONObject result=new JSONObject();
    private Object field(Object o,String n)throws Exception{Field f=o.getClass().getDeclaredField(n);f.setAccessible(true);return f.get(o);}
    private Class<?> type(String n)throws Exception{return Class.forName("local.animates.selfuse."+n,true,context.getClassLoader());}
    private void call(Object o,String method,Class<?>[] types,Object...args)throws Exception{AtomicReference<Throwable> error=new AtomicReference<>();runOnMainSync(()->{try{o.getClass().getMethod(method,types).invoke(o,args);}catch(Throwable e){error.set(e);}});if(error.get()!=null)throw new Exception(method,error.get());}
    private void receipt()throws Exception{try(FileOutputStream out=new FileOutputStream(new File(context.getFilesDir(),"appearance-instrumentation.json"))){result.put("checks",checks);out.write(result.toString(2).getBytes("UTF-8"));}}
    private void check(boolean v,String n)throws Exception{checks.put(new JSONObject().put("name",n).put("passed",v));receipt();if(!v)throw new Exception(n);}
    private void ready(String role,long timeout)throws Exception{long end=SystemClock.elapsedRealtime()+timeout;while(SystemClock.elapsedRealtime()<end){if(role.equals(field(runtime,"loaded"))&&Boolean.TRUE.equals(runtime.getClass().getMethod("canSpeak").invoke(runtime)))return;if(Boolean.TRUE.equals(field(runtime,"faulted")))throw new Exception("Native scene fault "+role);Thread.sleep(100);}throw new Exception("Native scene timeout "+role);}
    public void onCreate(Bundle args){super.onCreate(args);start();}
    public void onStart(){context=getTargetContext();try{
        if(!context.getPackageName().equals("inc.animation.animate.selfuse.validation"))throw new SecurityException();
        result.put("passed",false).put("real_provider_calls",0).put("synthetic_only",true);receipt();
        activity=startActivitySync(new Intent().setComponent(new ComponentName(context.getPackageName(),"local.animates.originalui.OriginalUiActivity")).putExtra("screen","conversation").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        conversation=field(field(field(activity,"originalView"),"renderer"),"conversation");runtime=field(conversation,"runtime");check(runtime!=null,"original_activity_owns_native_runtime");
        for(String role:new String[]{"Yuki","Ani","Valentine","Mika","Jareth","Nixie","Bot","Raccoon"}){
            call(conversation,"selectCharacter",new Class<?>[]{String.class},role);ready(role,100000);check(true,role+"_real_native_load_ready");
            Object[] clothes=(Object[])type("WardrobeCatalog").getMethod("items",Context.class,String.class,String.class).invoke(null,context,role,"cloth");Object[] hairs=(Object[])type("WardrobeCatalog").getMethod("items",Context.class,String.class,String.class).invoke(null,context,role,"hair");if(hairs.length==0)hairs=new Object[]{null};
            int count=0;for(Object cloth:clothes){if(!cloth.getClass().getField("available").getBoolean(cloth))continue;for(Object hair:hairs){if(hair!=null&&!hair.getClass().getField("available").getBoolean(hair))continue;String c=(String)cloth.getClass().getField("id").get(cloth),h=hair==null?"":(String)hair.getClass().getField("id").get(hair);
                call(runtime,"applyAppearance",new Class<?>[]{String.class,String.class,boolean.class},c,h,false);ready(role,45000);
                JSONObject saved=(JSONObject)type("WardrobeCatalog").getMethod("saved",Context.class,String.class).invoke(null,context,role);
                String nc=(String)type("WardrobeCatalog").getMethod("normalize",Context.class,String.class,String.class,String.class).invoke(null,context,role,"cloth",c),nh=(String)type("WardrobeCatalog").getMethod("normalize",Context.class,String.class,String.class,String.class).invoke(null,context,role,"hair",h);
                check(saved.getString("cloth").equals(nc)&&saved.getString("hair").equals(nh)&&nc.equals(field(runtime,"currentCloth"))&&nh.equals(field(runtime,"currentHair")),role+"_outfit_"+(++count)+"_native_ack_and_persistence");
            }}
            Bitmap frame=getUiAutomation().takeScreenshot();if(frame!=null){try(FileOutputStream out=new FileOutputStream(new File(context.getFilesDir(),"appearance-"+role+".png"))){frame.compress(Bitmap.CompressFormat.PNG,100,out);}frame.recycle();}
        }
        call(conversation,"selectCharacter",new Class<?>[]{String.class},"Yuki");ready("Yuki",100000);result.put("passed",true);
    }catch(Throwable e){try{result.put("passed",false).put("error",e.toString());}catch(Exception ignored){}}finally{try{receipt();}catch(Exception ignored){}}
    Bundle b=new Bundle();b.putString("receipt",result.toString());finish(Activity.RESULT_OK,b);}
}
