package local.animates.originalui.tests;
import android.app.*;import android.content.*;import android.os.*;import android.service.notification.StatusBarNotification;import org.json.*;
/** Posts a content-free fixture using the app's actual notification implementation. */
public final class NotificationInstrumentation extends Instrumentation {
    private Bundle args;public void onCreate(Bundle b){super.onCreate(b);args=b;start();}
    public void onStart(){Bundle out=new Bundle();try{
        Context c=getTargetContext();if(!c.getPackageName().equals("inc.animation.animate.selfuse.validation"))throw new SecurityException();
        Class<?> type=Class.forName("local.animates.selfuse.LocalNotifications",true,c.getClassLoader());boolean cleanup=args.getString("cleanup","false").equals("true");
        c.getSharedPreferences("selfuse_mobile",0).edit().putBoolean("reply_notifications",!cleanup).commit();
        if(cleanup)type.getMethod("clear",Context.class,String.class).invoke(null,c,"Ani");
        else if(!Boolean.TRUE.equals(type.getMethod("reply",Context.class,String.class).invoke(null,c,"Ani")))throw new Exception("Notification rejected");
        JSONArray notices=new JSONArray();for(StatusBarNotification n:c.getSystemService(NotificationManager.class).getActiveNotifications())if(n.getId()==3105){Notification value=n.getNotification();notices.put(new JSONObject().put("title",value.extras.getString(Notification.EXTRA_TITLE)).put("text",value.extras.getString(Notification.EXTRA_TEXT)).put("private",value.visibility==Notification.VISIBILITY_PRIVATE).put("pendingIntent",value.contentIntent!=null));}
        out.putString("receipt",new JSONObject().put("notices",notices).put("cleanup",cleanup).toString());finish(Activity.RESULT_OK,out);
    }catch(Exception e){out.putString("error",e.toString());finish(Activity.RESULT_CANCELED,out);}}
}
