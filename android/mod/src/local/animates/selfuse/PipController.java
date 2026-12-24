package local.animates.selfuse;

import android.app.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.graphics.Rect;
import android.graphics.drawable.Icon;
import android.os.Build;
import android.util.Rational;
import android.view.View;
import android.widget.LinearLayout;
import java.util.*;

/** Staged for the next milestone; original qu.a uses the same 2:3 system PiP. */
public final class PipController {
    public interface Listener {void stop();void status(String message);void capture();}
    private final Activity activity;private final LinearLayout root;private final View scene;private final Listener listener;
    private final Map<View,Integer> visibility=new IdentityHashMap<>();private final String action;
    private boolean registered,entered;
    private final BroadcastReceiver controls=new BroadcastReceiver(){@Override public void onReceive(Context c,Intent intent){if(action.equals(intent.getAction()))listener.stop();else if((action+"_CAPTURE").equals(intent.getAction()))listener.capture();}};
    public PipController(Activity a,LinearLayout r,View s,Listener l){activity=a;root=r;scene=s;listener=l;action=a.getPackageName()+".PIP_STOP";}
    public boolean supported(){return activity.getPackageManager().hasSystemFeature(PackageManager.FEATURE_PICTURE_IN_PICTURE);}
    private PictureInPictureParams parameters(){
        Intent intent=new Intent(action).setPackage(activity.getPackageName());PendingIntent click=PendingIntent.getBroadcast(activity,7301,intent,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
        RemoteAction stop=new RemoteAction(Icon.createWithResource(activity,android.R.drawable.ic_media_pause),"停止","停止当前回复和语音",click);
        PendingIntent capture=PendingIntent.getBroadcast(activity,7302,new Intent(action+"_CAPTURE").setPackage(activity.getPackageName()),PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);RemoteAction camera=new RemoteAction(Icon.createWithResource(activity,android.R.drawable.ic_menu_camera),"取新帧","取新屏幕帧并在应用预览",capture);
        PictureInPictureParams.Builder p=new PictureInPictureParams.Builder().setAspectRatio(new Rational(2,3)).setActions(Arrays.asList(camera,stop));Rect rect=new Rect();if(scene.getGlobalVisibleRect(rect))p.setSourceRectHint(rect);
        if(Build.VERSION.SDK_INT>=31)p.setAutoEnterEnabled(false).setSeamlessResizeEnabled(false);return p.build();
    }
    public boolean enter(){
        if(!supported()){listener.status("此设备不支持系统人物小窗");return false;}
        try{
            if(!registered){IntentFilter filter=new IntentFilter(action);filter.addAction(action+"_CAPTURE");if(Build.VERSION.SDK_INT>=33)activity.registerReceiver(controls,filter,Context.RECEIVER_NOT_EXPORTED);else activity.registerReceiver(controls,filter);registered=true;}
            boolean result=activity.enterPictureInPictureMode(parameters());if(!result)listener.status("系统未允许人物小窗，请检查画中画许可");return result;
        }catch(Exception e){listener.status("人物小窗无法打开，请检查系统画中画许可");return false;}
    }
    public void changed(boolean pip){
        if(pip==entered)return;entered=pip;
        if(pip){visibility.clear();for(int i=0;i<root.getChildCount();i++){View child=root.getChildAt(i);if(child!=scene){visibility.put(child,child.getVisibility());child.setVisibility(View.GONE);}}}
        else{for(Map.Entry<View,Integer> entry:visibility.entrySet())entry.getKey().setVisibility(entry.getValue());visibility.clear();}
    }
    public void close(){if(registered){activity.unregisterReceiver(controls);registered=false;}visibility.clear();}
}
