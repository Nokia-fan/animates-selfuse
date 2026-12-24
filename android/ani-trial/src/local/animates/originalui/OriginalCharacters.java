package local.animates.originalui;

import android.app.Activity;
import java.lang.reflect.Method;
import java.util.*;
import java.util.function.Consumer;
import local.animates.selfuse.*;
import org.json.*;

/** Shipped hr.p.b selector; local verified role IDs and existing workspace UI images. */
public final class OriginalCharacters {
    private final OriginalAbi abi;private final Object state,dispatch,onBack;private final Method screen;
    private final List<Object> roles=new ArrayList<>();private final Consumer<String> selected;private String current,picked;private boolean muted=true,startup;
    public OriginalCharacters(Activity activity,Consumer<String> selected,Runnable back)throws Exception{
        this.selected=selected;abi=new OriginalAbi(activity.getClassLoader());current=activity.getSharedPreferences("selfuse_config",0).getString("character","Ani");picked=current;
        JSONArray catalog=OriginalCharacterData.load(activity).getJSONArray("characters");
        for(int i=0;i<catalog.length();i++){JSONObject row=catalog.getJSONObject(i);String id=row.getString("id");
            if(!Arrays.asList(CharacterCatalog.IDS).contains(id))throw new IllegalArgumentException("Unknown local role");
            ArrayList<Object> tags=new ArrayList<>();JSONArray labels=row.getJSONArray("tags");
            Method color=abi.method("hc.g","G","java.lang.String");
            for(int j=0;j<labels.length();j++){JSONObject tag=labels.getJSONObject(j);tags.add(abi.make("jv.p",tag.getString("text"),color.invoke(null,tag.getString("background")),color.invoke(null,tag.getString("foreground")),0f));}
            roles.add(abi.make("hr.z",id,row.getString("name"),tags,OriginalCharacterData.asset(row,"video"),OriginalCharacterData.asset(row,"poster"),OriginalCharacterData.asset(row,"avatar"),abi.make("jv.f",row.getString("intro"),Collections.emptyList())));
        }
        if(roles.size()!=CharacterCatalog.IDS.length)throw new IllegalStateException("Incomplete local role catalog");
        state=abi.mutable(model());
        dispatch=abi.function("oy.c",(method,args)->{Object event=args[0];switch(event.getClass().getName()){
            case "hr.r":String id=(String)event.getClass().getField("a").get(event);if(Arrays.asList(CharacterCatalog.IDS).contains(id)){picked=id;abi.set(state,model());}break;
            case "hr.s":this.selected.accept(picked);current=picked;abi.set(state,model());break;
            case "hr.t":muted=!muted;abi.set(state,model());break;
            default:throw new IllegalStateException("Unsupported original character action");
        }return abi.unit;});
        onBack=abi.function("oy.a",(method,args)->{back.run();return abi.unit;});
        screen=abi.method("hr.p","b","hr.w","oy.c","oy.a","n3.q","s1.v1","x2.g0","int");
    }
    private Object model()throws Exception{return abi.make("hr.w",abi.field("hr.q",startup?"d":"b"),true,roles,picked,startup?null:current,muted,false);}
    public void startup(boolean value)throws Exception{startup=value;abi.set(state,model());}
    public void refresh(String role)throws Exception{startup=false;current=role;picked=role;abi.set(state,model());}
    public void compose(Object composer)throws Exception{screen.invoke(null,abi.value(state),dispatch,onBack,abi.field("n3.n","b"),null,composer,0);}
}
