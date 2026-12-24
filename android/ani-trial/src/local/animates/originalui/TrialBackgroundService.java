package local.animates.originalui;

import android.app.*;
import android.content.*;
import android.content.pm.ServiceInfo;
import android.os.*;
public final class TrialBackgroundService extends Service {
    @Override public IBinder onBind(Intent intent){return null;}
    @Override public void onCreate(){
        super.onCreate();
        getSystemService(NotificationManager.class).createNotificationChannel(new NotificationChannel("ani_background","阿妮后台对话",NotificationManager.IMPORTANCE_LOW));
    }
    @Override public int onStartCommand(Intent i,int flags,int id){
        if(i==null || "stop".equals(i.getAction()) || !getSharedPreferences("ani_conversation_modes",0).getBoolean("background",false)){
            getSharedPreferences("ani_conversation_modes",0).edit().putBoolean("background",false).apply();
            OriginalConversation.stopBackgroundSession();stopSelf();return START_NOT_STICKY;
        }
        boolean mic=i.getBooleanExtra("mic",false)&&checkSelfPermission(android.Manifest.permission.RECORD_AUDIO)==android.content.pm.PackageManager.PERMISSION_GRANTED;
        Intent open=new Intent(this,OriginalUiActivity.class).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP);
        PendingIntent back=PendingIntent.getActivity(this,92,open,PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT);
        PendingIntent stop=PendingIntent.getService(this,93,new Intent(this,TrialBackgroundService.class).setAction("stop"),PendingIntent.FLAG_IMMUTABLE);
        Notification n=new Notification.Builder(this,"ani_background").setSmallIcon(android.R.drawable.ic_btn_speak_now).setContentTitle("阿妮 · 后台对话")
            .setContentText(mic?"连续语音已开启，点此返回":"回复可在后台朗读，点此返回").setContentIntent(back).setOngoing(true)
            .addAction(new Notification.Action.Builder(null,"结束后台对话",stop).build()).build();
        int types=ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK;
        if(mic)types|=ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE;
        try{startForeground(16942,n,types);}catch(RuntimeException e){
            getSharedPreferences("ani_conversation_modes",0).edit().putBoolean("background",false).apply();
            OriginalConversation.backgroundUnavailable();stopSelf();
        }
        return START_NOT_STICKY;
    }
}
