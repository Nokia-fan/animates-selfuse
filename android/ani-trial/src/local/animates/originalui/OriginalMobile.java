package local.animates.originalui;
import android.app.*;import android.content.*;import android.widget.*;import android.view.*;
import local.animates.selfuse.*;
/** System services owned by the original Activity, with explicit capture/send consent. */
public final class OriginalMobile {
    private final OriginalUiActivity activity;private final ScreenController screen;private final PipController pip;
    public OriginalMobile(OriginalUiActivity a,ViewGroup root,View scene){activity=a;
        screen=new ScreenController(a,new ScreenController.Listener(){public void status(String t){notice(t);}public void stopped(){}public void send(byte[] jpeg,String q){OriginalConversation.sendFrame(a,jpeg,q);}});
        pip=new PipController(a,root,scene,new PipController.Listener(){public void stop(){OriginalConversation.stopCurrent(a);}public void status(String t){notice(t);}public void capture(){screen.take();}});
    }
    private void notice(String t){Toast.makeText(activity,t,Toast.LENGTH_SHORT).show();}

    public void resumed(){TrialReminders.schedule(activity,false);}
    public void screen(){screen.show();}public boolean enter(){return pip.enter();}public void changed(boolean mode){pip.changed(mode);}
    public void result(int code,Intent data){screen.result(code,data);}public void close(){screen.close();pip.close();}
    public void intent(Intent intent)throws Exception{String role=intent.getStringExtra(LocalNotifications.ROLE);if(LocalNotifications.OPEN_ROLE.equals(intent.getAction())&&java.util.Arrays.asList(CharacterCatalog.IDS).contains(role)){activity.openConversation();OriginalConversation.openRole(activity,role);}}
    public static void memories(Activity a){
        PersonalDialogs.show(a,"Ani",new PersonalDialogs.Listener(){public void changed(){}public void status(String message){Toast.makeText(a,message,Toast.LENGTH_SHORT).show();}});
    }
    public static void show(Activity a){new SettingsPage.Builder(a).setTitle("手机功能").setItems(new String[]{"人物小窗","屏幕授权 / 单帧预览",LocalNotifications.enabled(a)?"关闭回复通知":"开启回复通知","本机记忆与日记","服装 / 发型","角色设定","本机聊天记录",OriginalConversation.continuousEnabled(a)?"关闭连续语音":"开启连续语音",TrialReminders.enabled(a)?"关闭阿妮主动问候通知":"开启阿妮主动问候通知"},(d,w)->{OriginalUiActivity owner=(OriginalUiActivity)a;if(w==0)owner.enterPip();else if(w==1)owner.showScreen();else if(w==2){LocalNotifications.enable(a,!LocalNotifications.enabled(a));Toast.makeText(a,LocalNotifications.enabled(a)?"通知已启用，仍需系统允许":"回复通知已关闭",Toast.LENGTH_SHORT).show();}else if(w==4){owner.openConversation();OriginalConversation.showAppearance(a);}else if(w==5){OriginalLocalData.persona(a);}else if(w==6){OriginalLocalData.history(a);}else if(w==7){owner.openConversation();OriginalConversation.continuousToggle(a);}else if(w==8){TrialReminders.enable(owner,!TrialReminders.enabled(owner));}else{String role=a.getSharedPreferences("selfuse_config",0).getString("character","Ani");PersonalDialogs.show(a,role,new PersonalDialogs.Listener(){public void changed(){}public void status(String t){Toast.makeText(a,t,Toast.LENGTH_SHORT).show();}});}}).setNegativeButton("关闭",null).show();}
}
