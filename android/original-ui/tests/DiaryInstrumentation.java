package local.animates.originalui.tests;
import android.app.*;import android.content.*;import android.os.*;import org.json.*;import java.lang.reflect.*;
/** Creates fictional diary records through the application's actual storage API. */
public final class DiaryInstrumentation extends Instrumentation {
    private Bundle args;
    public void onCreate(Bundle b){super.onCreate(b);args=b;start();}
    public void onStart(){Bundle out=new Bundle();Object store=null;
        try{
            Context c=getTargetContext();if(!c.getPackageName().equals("inc.animation.animate.selfuse.validation"))throw new SecurityException();
            Class<?> t=Class.forName("local.animates.selfuse.PersonalStore",true,c.getClassLoader());store=t.getConstructor(Context.class).newInstance(c);
            if(args.getString("phase","seed").equals("seed")){
                Method save=t.getMethod("save",String.class,String.class,String.class,String.class,String.class,String.class,boolean.class);
                for(String role:new String[]{"Yuki","Ani"}){
                    JSONArray existing=(JSONArray)t.getMethod("entries",String.class,String.class).invoke(store,role,"diary");
                    if(existing.length()!=0)throw new IllegalStateException("Fixture requires empty diary");
                    save.invoke(store,role,"diary",null,role+" diary fixture","Synthetic diary body for "+role+" UI verification.","love",false);
                }
                c.getSharedPreferences("selfuse_config",0).edit().putString("character","Yuki").commit();
            }
            if(args.containsKey("character")){String role=args.getString("character");if(!role.equals("Yuki")&&!role.equals("Ani"))throw new IllegalArgumentException();c.getSharedPreferences("selfuse_config",0).edit().putString("character",role).commit();}
            JSONObject receipt=new JSONObject();for(String role:new String[]{"Yuki","Ani"})receipt.put(role,t.getMethod("entries",String.class,String.class).invoke(store,role,"diary"));
            receipt.put("shared",t.getMethod("shared",String.class).invoke(store,"Yuki"));out.putString("receipt",receipt.toString());finish(Activity.RESULT_OK,out);
        }catch(Throwable e){out.putString("failure",e.toString());finish(Activity.RESULT_CANCELED,out);}
        finally{if(store!=null)try{store.getClass().getMethod("close").invoke(store);}catch(Exception ignored){}}
    }
}
