package local.animates.originalui;

import android.app.*;
import android.content.*;
import android.widget.Toast;

public final class TrialBackground {
    private static SharedPreferences settings(Activity a){return a.getSharedPreferences("ani_conversation_modes",0);}
    public static boolean enabled(Activity a){return settings(a).getBoolean("background",false);}
    public static boolean pip(Activity a){return settings(a).getBoolean("pip",false);}
    public static void setPip(Activity a,boolean on){settings(a).edit().putBoolean("pip",on).apply();}
    public static void setPreference(Activity a,boolean on){
        settings(a).edit().putBoolean("background",on).apply();
        if(on){start(a,OriginalConversation.continuousEnabled(a));Toast.makeText(a,"后台可继续回复和朗读。开启连续语音后，离开界面也能接着说。",Toast.LENGTH_LONG).show();}
        else {OriginalConversation.stopBackgroundSession();a.stopService(new Intent(a,TrialBackgroundService.class));}
    }
    static void start(Activity a,boolean mic){
        if(!enabled(a))return;
        try{a.startForegroundService(new Intent(a,TrialBackgroundService.class).putExtra("mic",mic));}
        catch(RuntimeException e){settings(a).edit().putBoolean("background",false).apply();Toast.makeText(a,"系统未允许后台对话，请在前台重新开启",Toast.LENGTH_LONG).show();}
    }
}
