package local.animates.originalui;

import android.app.Activity;
import android.content.*;
import android.widget.Toast;
import java.lang.reflect.*;
import java.util.*;

/** Local state adapter for the shipped mp.o.e screen. No vendor ViewModel/DI is started. */
public final class OriginalSettings {
    private static java.lang.ref.WeakReference<OriginalSettings> active=new java.lang.ref.WeakReference<>(null);
    private final Activity activity;private final ClassLoader loader;private final Runnable licenses,characters,back;
    private final SharedPreferences prefs;private final Object state,audio,dispatch,audioDispatch,onBack,unit;
    private final Method getter,setter,screen;private final Object[] values;
    private Object audioDropdown;
    OriginalSettings(Activity activity,ClassLoader loader,Runnable licenses,Runnable characters,Runnable back)throws Exception{
        this.activity=activity;this.loader=loader;this.licenses=licenses;this.characters=characters;this.back=back;
        prefs=activity.getSharedPreferences("original_ui_local",0);unit=field("yx.b0","a");
        Object empty=field("cz.j","b");
        values=new Object[]{"Yuki","1.7.2 · 自用界面验证",null,null,false,"",false,true,null,"Yuki","",empty,false,true,false,false,false,null,
            field("gr.a",prefs.getBoolean("start_selection",false)?"b":"a"),false,false,null,false,false,false,field("op.i","a")};
        state=mutable(model("mp.k1",values));getter=state.getClass().getMethod("getValue");setter=state.getClass().getMethod("setValue",Object.class);
        audio=mutable(audioModel());
        dispatch=callback("oy.c",args->{action(args[0]);return unit;});
        audioDispatch=callback("oy.c",args->{audioAction(args[0]);return unit;});
        onBack=callback("oy.a",args->{back.run();return unit;});
        screen=type("mp.o").getMethod("e",type("mp.k1"),type("nq.i"),type("oy.c"),type("oy.c"),type("oy.a"),type("x2.g0"),int.class);
        active=new java.lang.ref.WeakReference<>(this);
        refreshCharacter();
    }
    private Class<?> type(String n)throws Exception{return Class.forName(n,true,loader);}
    private Object field(String n,String f)throws Exception{return type(n).getField(f).get(null);}
    private Object model(String name,Object... args)throws Exception{
        for(Constructor<?> c:type(name).getConstructors())if(c.getParameterCount()==args.length)return c.newInstance(args);
        throw new NoSuchMethodException(name+" constructor");
    }
    private Object mutable(Object value)throws Exception{return type("x2.q").getMethod("y",Object.class).invoke(null,value);}
    private interface Callback{Object invoke(Object[] args)throws Exception;}
    private Object callback(String name,Callback callback)throws Exception{
        return Proxy.newProxyInstance(loader,new Class<?>[]{type(name)},(proxy,m,args)->{
            if(m.getDeclaringClass()==Object.class){if(m.getName().equals("hashCode"))return System.identityHashCode(proxy);if(m.getName().equals("equals"))return proxy==args[0];return "OriginalSettingsLocalCallback";}
            return callback.invoke(args==null?new Object[0]:args);
        });
    }
    private Object audioModel()throws Exception{
        Object mic=field("ot.b","c"),empty=field("cz.j","b");
        Object micList=type("cz.j").getMethod("f",Collection.class).invoke(empty,Arrays.asList(mic));
        Object micState=model("nq.l",mic,micList,mic);
        // The small UI probe has no DSP implementation. Expose only the real standard path.
        Object legacy=field("mq.b","c"),processingList=type("cz.j").getMethod("f",Collection.class).invoke(empty,Arrays.asList(legacy));
        return model("nq.i",micState,model("nq.m",legacy,processingList,field("mq.a","a")),audioDropdown);
    }
    private void update()throws Exception{setter.invoke(state,model("mp.k1",values));}
    private void pending(){Toast.makeText(activity,"此项尚未接入本机引擎",Toast.LENGTH_SHORT).show();}
    private void action(Object event)throws Exception{
        String name=event.getClass().getName();
        android.util.Log.i("OriginalUiProbe","Settings action "+name);
        switch(name){
            case "mp.g0":licenses.run();break;
            case "mp.z0":characters.run();break;
            case "mp.q":values[19]=true;update();break;
            case "mp.y":values[19]=false;update();break;
            case "mp.r0":values[18]=event.getClass().getField("a").get(event);values[19]=false;
                prefs.edit().putBoolean("start_selection",values[18]==field("gr.a","b")).commit();update();break;
            case "mp.w":((android.content.ClipboardManager)activity.getSystemService(Context.CLIPBOARD_SERVICE)).setPrimaryClip(ClipData.newPlainText("Animates",(String)values[1]));break;
            // Unwired actions explicitly report their state; no fake subscription or successful mutation.
            default:pending();
        }
    }
    private void audioAction(Object event)throws Exception{
        switch(event.getClass().getName()){
            case "nq.a":audioDropdown=null;break;
            case "nq.b":audioDropdown=field("nq.h","a");break;
            case "nq.c":audioDropdown=field("nq.h","b");break;
            case "nq.d":audioDropdown=null;break;
            default:pending();return;
        }
        setter.invoke(audio,audioModel());
    }
    void compose(Object composer)throws Exception{screen.invoke(null,getter.invoke(state),getter.invoke(audio),dispatch,audioDispatch,onBack,composer,0);}
    public void refreshCharacter()throws Exception{
        String id=activity.getSharedPreferences("selfuse_config",0).getString("character","Yuki");values[0]=OriginalCharacterData.name(activity,id);values[9]=OriginalCharacterData.name(activity,id);
        String avatar=OriginalCharacterData.avatar(activity,id);values[10]=avatar==null?"":avatar;update();
    }
    /** Called only by the local no-account branch in the independent patched DEX. */
    public static void composeLocalSection(Object composer){
        OriginalSettings current=active.get();if(current==null)return;
        try{current.localSection(composer);}catch(Exception e){throw new IllegalStateException("Local API settings section failed",e);}
    }
    private void localSection(Object composer)throws Exception{
        OriginalAbi abi=new OriginalAbi(loader);
        Method row=abi.method("zg.b","m","java.lang.String","a4.g","oy.a","n3.q","java.lang.String","long","oy.e","boolean","boolean","boolean","x2.g0","int","int");
        Object gear=type("sb.f").getMethod("x").invoke(null);
        for(String[] entry:new String[][]{{"聊天模型 API","llm"},{"语音 TTS / STT API","speech"},{"手机功能与本机资料","mobile"}}){
            Object click=callback("oy.a",args->{try{if(entry[1].equals("mobile"))type("local.animates.originalui.OriginalMobile").getMethod("show",Activity.class).invoke(null,activity);else type("local.animates.originalui.LocalApiDialogs").getMethod("show",Activity.class,String.class).invoke(null,activity,entry[1]);}catch(ClassNotFoundException e){pending();}return unit;});
            row.invoke(null,entry[0],gear,click,null,null,0L,null,false,true,false,composer,805306368,3576);
        }
    }
}
