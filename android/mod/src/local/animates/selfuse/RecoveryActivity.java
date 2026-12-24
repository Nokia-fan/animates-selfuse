package local.animates.selfuse;

import android.app.*;
import android.content.Intent;
import android.os.*;
import android.widget.TextView;

/** Private, separate-process restart helper. Does not clear app data or install anything. */
public final class RecoveryActivity extends Activity {
    @Override public void onCreate(Bundle state){
        super.onCreate(state);TextView text=new TextView(this);text.setPadding(32,48,32,32);text.setTextSize(18);text.setText("正在重新启动角色，聊天和设置会保留…");setContentView(text);
        int previous=getIntent().getIntExtra("previous_process",-1);
        new Handler(Looper.getMainLooper()).postDelayed(()->{
            boolean owned=false;ActivityManager manager=(ActivityManager)getSystemService(ACTIVITY_SERVICE);
            if(manager!=null&&manager.getRunningAppProcesses()!=null)for(ActivityManager.RunningAppProcessInfo process:manager.getRunningAppProcesses())if(process.pid==previous&&process.uid==android.os.Process.myUid()&&process.pid!=android.os.Process.myPid())owned=true;
            if(owned)android.os.Process.killProcess(previous);
            new Handler(Looper.getMainLooper()).postDelayed(()->{Intent launch=getPackageManager().getLaunchIntentForPackage(getPackageName());if(launch==null){text.setText("请从应用图标重新打开，资料已保留");return;}launch.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TASK);startActivity(launch);finish();},700);
        },700);
    }
}
