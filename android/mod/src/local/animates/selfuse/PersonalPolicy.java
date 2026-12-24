package local.animates.selfuse;

import android.content.*;
import org.json.*;

/** Owned desktop policy port. All automatic processing and chat sharing default off. */
public final class PersonalPolicy {
    public boolean memory,diary,share;public int hour=2,minute=0;public long epoch;public String profile="";
    public static PersonalPolicy load(Context c){android.content.SharedPreferences p=c.getSharedPreferences("selfuse_personal",0);PersonalPolicy v=new PersonalPolicy();v.memory=p.getBoolean("memory",false);v.diary=p.getBoolean("diary",false);v.share=p.getBoolean("share",false);v.hour=p.getInt("hour",2);v.minute=p.getInt("minute",0);v.epoch=p.getLong("epoch",0);v.profile=p.getString("profile","");return v;}
    public boolean allowed(ClientConfig c){return profile.equals(c.profileId());}
    public void save(Context context,ClientConfig cfg)throws Exception{
        if(hour<0||hour>23||minute<0||minute>59)throw new Exception("日记时间无效");if(memory||diary)cfg.endpoint();PersonalPolicy old=load(context);profile=(memory||diary)?cfg.profileId():old.profile;
        epoch=old.epoch+((old.memory!=memory||old.diary!=diary||old.hour!=hour||old.minute!=minute||!old.profile.equals(profile))?1:0);
        if(!context.getSharedPreferences("selfuse_personal",0).edit().putBoolean("memory",memory).putBoolean("diary",diary).putBoolean("share",share).putInt("hour",hour).putInt("minute",minute).putString("profile",profile).putLong("epoch",epoch).commit())throw new Exception("本机策略保存失败");
    }
}
