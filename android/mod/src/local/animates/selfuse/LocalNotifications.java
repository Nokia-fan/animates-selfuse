package local.animates.selfuse;

import android.Manifest;
import android.app.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;

/** Staged local reply notifications; no push SDK or vendor account. */
public final class LocalNotifications {
    public static final String OPEN_ROLE="local.animates.selfuse.OPEN_ROLE",ROLE="notification_character";
    private static final String CHANNEL="selfuse_replies";
    public static boolean enabled(Context c){return c.getSharedPreferences("selfuse_mobile",0).getBoolean("reply_notifications",false);}
    public static boolean allowed(Context c){NotificationManager n=c.getSystemService(NotificationManager.class);NotificationChannel channel=n==null?null:n.getNotificationChannel(CHANNEL);return n!=null&&n.areNotificationsEnabled()&&(channel==null||channel.getImportance()!=NotificationManager.IMPORTANCE_NONE)&&(Build.VERSION.SDK_INT<33||c.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)==PackageManager.PERMISSION_GRANTED);}
    public static void enable(Activity a,boolean value){
        if(!a.getSharedPreferences("selfuse_mobile",0).edit().putBoolean("reply_notifications",value).commit())throw new IllegalStateException("通知设置保存失败");
        if(value&&Build.VERSION.SDK_INT>=33&&a.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)!=PackageManager.PERMISSION_GRANTED)a.requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS},42);
    }
    private static int id(String role){return 3100+java.util.Arrays.asList(CharacterCatalog.IDS).indexOf(role);}
    public static void clear(Context c,String role){NotificationManager n=c.getSystemService(NotificationManager.class);if(n!=null)n.cancel(id(role));}
    public static boolean reply(Context c,String role){
        if(!enabled(c)||!allowed(c)||!CharacterCatalog.available(c,role))return false;
        try{
            NotificationManager manager=c.getSystemService(NotificationManager.class);manager.createNotificationChannel(new NotificationChannel(CHANNEL,"角色回复",NotificationManager.IMPORTANCE_DEFAULT));
            Intent open=new Intent(c,SelfUseActivity.class).setAction(OPEN_ROLE).putExtra(ROLE,role).setData(Uri.parse("animates-selfuse://reply/"+Uri.encode(role))).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TOP);
            PendingIntent click=PendingIntent.getActivity(c,id(role),open,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
            Notification hidden=new Notification.Builder(c,CHANNEL).setSmallIcon(android.R.drawable.ic_dialog_info).setContentTitle("Animates 有新回复").setContentText("打开应用查看").build();
            Notification notice=new Notification.Builder(c,CHANNEL).setSmallIcon(android.R.drawable.ic_dialog_info).setContentTitle(role+" 有新回复").setContentText("点击返回对应角色会话").setContentIntent(click).setAutoCancel(true).setOnlyAlertOnce(true).setVisibility(Notification.VISIBILITY_PRIVATE).setPublicVersion(hidden).build();manager.notify(id(role),notice);return true;
        }catch(SecurityException e){return false;}
    }
}
