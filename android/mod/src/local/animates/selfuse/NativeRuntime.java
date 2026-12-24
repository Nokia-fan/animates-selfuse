package local.animates.selfuse;

import android.app.Activity;
import android.content.Context;
import android.content.res.Configuration;
import android.os.Handler;
import android.os.Looper;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import java.lang.reflect.*;
import org.json.JSONObject;

/** Reuses the 1.7.2 Android SDK, its model loader and Unity player unchanged. */
public final class NativeRuntime {
    public interface Listener {void status(String text);void loaded(String id);default void appearance(String text,boolean busy){}default void audio(String speechId,byte[] pcm,boolean first){}default void speechDone(String speechId){}default void speechInterrupted(String speechId){} }
    private final Activity activity;
    private final Listener listener;
    private final Handler ui=new Handler(Looper.getMainLooper());
    private Object player,bridge,callback,tracer;
    private Class<?> bridgeType;
    private boolean ready,loading,unloading,closed,faulted;
    private String wanted="Yuki",loaded;
    private long sceneEpoch;
    private String currentCloth="",currentHair="";
    private volatile String nativeSpeechId="";
    private AppearanceJob appearance;
    private static final class AppearanceJob {
        final String role,cloth,hair;final boolean persist,defaults;
        int type=-1;String expected="";
        AppearanceJob(String r,String c,String h,boolean p,boolean d){role=r;cloth=c;hair=h;persist=p;defaults=d;}
    }

    public NativeRuntime(Activity a,Listener l){activity=a;listener=l;}
    private void status(String s){android.util.Log.i("SelfUseNative",s);ui.post(()->{if(!closed)listener.status(s);});}
    private static Throwable cause(Throwable e){return e instanceof InvocationTargetException&&e.getCause()!=null?e.getCause():e;}
    private void failure(Throwable e){Throwable t=cause(e);String message="角色引擎错误："+t.getClass().getSimpleName()+" · "+String.valueOf(t.getMessage()).replaceAll("[\\r\\n]+"," ");ui.post(()->sceneFailed(message));}
    private void sceneFailed(String message){if(closed)return;String id=nativeSpeechId;nativeSpeechId="";if(!id.isEmpty())listener.speechInterrupted(id);sceneEpoch++;loading=false;unloading=false;faulted=true;appearance=null;listener.appearance("外观操作已停止，未保存新选择",false);status(message+"；可重试，或重新启动角色");}
    private void deadline(String label){final long epoch=++sceneEpoch;ui.postDelayed(()->{if(!closed&&epoch==sceneEpoch&&(loading||unloading))sceneFailed(label+"超时");},60000);}
    private Object invoke(Object object,String method,Class<?>[] types,Object...args)throws Exception{return object.getClass().getMethod(method,types).invoke(object,args);}

    public void initialize(FrameLayout host){
        try{
            // Mirrors bv.u.a: AssetManager/native model configuration, launch arguments,
            // global Unity player and NativeBridge initialization. No account/billing DI.
            Class<?> unity=Class.forName("com.unity3d.player.UnityPlayer");
            try{unity.getField("currentActivity").set(null,activity);}catch(NoSuchFieldException ignored){}
            Class.forName("bv.u").getMethod("a",Context.class).invoke(null,activity.getApplicationContext());
            Class<?> holder=Class.forName("ev.t");
            for(Field f:holder.getDeclaredFields()){
                if(Modifier.isStatic(f.getModifiers())&&f.getType().getName().equals("com.unity3d.player.UnityPlayerForActivityOrService")){
                    f.setAccessible(true);player=f.get(null);break;
                }
            }
            if(player==null)throw new IllegalStateException("原 Unity 播放器未初始化");
            // Preserve the existing native performance bridge. Without the vendor Sentry
            // application/provider initialization, its normal hub is the no-op default.
            Class<?> tracing=Class.forName("inc.animation.sdk.tracing.UnityTracerBridge");
            tracer=tracing.getConstructor(Class.forName("nu.a")).newInstance(Class.forName("ou.f").getDeclaredConstructor().newInstance());
            invoke(tracer,"initialize",new Class<?>[0]);
            bridgeType=Class.forName("inc.animation.sdk.internal.unity.NativeBridge");
            bridge=bridgeType.getField("INSTANCE").get(null);
            Class<?> cb=Class.forName("inc.animation.sdk.internal.unity.NativeBridge$Callback");
            callback=Proxy.newProxyInstance(cb.getClassLoader(),new Class<?>[]{cb},(proxy,method,args)->{
                String n=method.getName();
                if(n.equals("hashCode"))return System.identityHashCode(proxy);
                if(n.equals("equals"))return args!=null&&args.length==1&&proxy==args[0];
                if(n.equals("toString"))return "SelfUseNativeCallbacks";
                if(n.equals("onInferenceAudioReady")){String id=nativeSpeechId;byte[] pcm=(byte[])args[0];boolean first=(Boolean)args[1];ui.post(()->{if(!closed&&!id.isEmpty()&&id.equals(nativeSpeechId))listener.audio(id,pcm,first);});return null;}
                ui.post(()->onEvent(n,args));return null;
            });
            bridgeType.getMethod("registerCallback",cb).invoke(bridge,callback);
            View v=(View)invoke(player,"getFrameLayout",new Class<?>[0]);
            if(v==null)throw new IllegalStateException("角色显示窗口不可用");
            if(v.getParent() instanceof ViewGroup)((ViewGroup)v.getParent()).removeView(v);
            host.addView(v,new FrameLayout.LayoutParams(-1,-1));
            lifecycle("onStart");lifecycle("onResume");windowFocus(true);
            ready=(Boolean)bridgeType.getMethod("isEngineLoaded").invoke(bridge);
            status(ready?"角色引擎已启动":"正在启动角色引擎");if(ready)reattachScene();
        }catch(Throwable e){failure(e);}
    }
    private void reattachScene(){
        try{
            // NativeBridge keeps its StateFlow across Activity recreation. Its
            // beginUnloadingCharacter contract: Idle/Unloading are no-ops, while
            // Loaded/Loading must drain before any new load (original ev.e/f/g/h).
            Object flow=bridgeType.getMethod("getCharacterState").invoke(bridge);Object state=Class.forName("kz.r1").getMethod("getValue").invoke(flow);String type=state.getClass().getName();
            if(type.equals("ev.e")){loadWanted();return;}
            if(!type.equals("ev.f")&&!type.equals("ev.g")&&!type.equals("ev.h"))throw new IllegalStateException("无法识别原角色状态，请重新启动角色");
            loaded=null;loading=false;unloading=true;deadline("角色重新连接");status("正在恢复已有角色引擎，等待旧场景卸载");
            if(!type.equals("ev.h"))queue(()->call("beginUnloadingCharacter",new Class<?>[0]));
        }catch(Throwable e){failure(e);}
    }
    private void onEvent(String name,Object[] args){
        if(closed)return;
        if(name.equals("onStartSceneLoaded")){ready=true;status("角色引擎已启动");loadWanted();}
        else if(name.equals("onCharacterLoaded")){
            loaded=String.valueOf(args[0]);if(unloading)return;
            sceneEpoch++;loading=false;faulted=false;currentCloth="";currentHair="";status("角色已载入："+loaded);listener.loaded(loaded);
            queue(()->call("setActivityAnimationsEnabled",new Class<?>[]{boolean.class},true));
            if(!loaded.equals(wanted)){appearance=null;loadWanted();return;}
            try{
                if(appearance!=null&&appearance.role.equals(loaded))advanceAppearance();
                else{org.json.JSONObject saved=WardrobeCatalog.saved(activity,loaded);appearance=new AppearanceJob(loaded,saved.optString("cloth"),saved.optString("hair"),false,false);advanceAppearance();}
            }catch(Exception e){listener.appearance("外观恢复失败，请恢复默认："+e.getMessage(),false);}
        }else if(name.equals("onCharacterUnloaded")){loaded=null;if(loading&&!unloading)return;sceneEpoch++;unloading=false;loading=false;faulted=false;currentCloth="";currentHair="";loadWanted();}
        else if(name.equals("onCharacterLoadingFailed")||name.equals("onSceneLoadingFailed")){sceneFailed("场景加载失败："+String.valueOf(args[1]));}
        else if(name.equals("onOutfitChanged")){
            String id=String.valueOf(args[0]);int type=((Number)args[1]).intValue();
            android.util.Log.i("SelfUseWardrobe","changed role="+loaded+" type="+type+" id="+id);
            if(appearance!=null&&appearance.role.equals(loaded)&&appearance.type==type&&appearance.expected.equals(id)){
                if(type==0)currentCloth=id;else if(type==1)currentHair=id;
                appearance.type=-1;appearance.expected="";advanceAppearance();
            }
        }else if(name.equals("onOutfitLoadingFailed")){
            if(appearance!=null&&appearance.role.equals(loaded)&&appearance.type==((Number)args[1]).intValue()&&appearance.expected.equals(String.valueOf(args[0])))appearanceFailed("原生外观加载失败");
        }else if(name.equals("onSceneVisualStateChanged")){
            try{String id=new JSONObject(String.valueOf(args[0])).optString("outfitId");if(loaded!=null&&!id.isEmpty())currentCloth=WardrobeCatalog.normalize(activity,loaded,"cloth",id);}catch(Exception ignored){}
        }else if(name.equals("onCharacterSpeechIsCompleted")){String id=String.valueOf(args[0]);if(id.equals(nativeSpeechId)){listener.speechDone(id);nativeSpeechId="";}}
        else if(name.equals("onCharacterSpeechInterrupted")){String id=String.valueOf(args[0]);listener.speechInterrupted(id);if(id.equals(nativeSpeechId))nativeSpeechId="";}
    }
    private interface NativeCall{void run()throws Exception;}
    private void queue(NativeCall action){
        if(player==null||closed)return;
        try{invoke(player,"invokeOnMainThread",new Class<?>[]{Runnable.class},(Runnable)()->{
            try{if(!closed)action.run();}catch(Throwable e){failure(e);}
        });}catch(Throwable e){failure(e);}
    }
    private void call(String method,Class<?>[] types,Object...args)throws Exception{bridgeType.getMethod(method,types).invoke(bridge,args);}
    public void select(String id){if(!CharacterCatalog.available(activity,id)){status(id+" 的本地角色资源未安装");return;}if(!wanted.equals(id)){appearance=null;listener.appearance("切换角色，新外观操作未保存",false);}wanted=id;if(ready)loadWanted();}
    private void loadWanted(){
        if(closed||!ready||loading||unloading||faulted)return;
        if(!CharacterCatalog.available(activity,wanted)){status(wanted+" 的本地角色资源未安装");return;}
        if(wanted.equals(loaded))return;
        if(loaded!=null){unloading=true;deadline("角色卸载");queue(()->call("beginUnloadingCharacter",new Class<?>[0]));return;}
        final String id=wanted;loading=true;deadline("角色加载");status("正在载入角色："+id);
        queue(()->{
            // Source: gj/z.smali case 16 + fv.d/e, not a guessed backend entitlement.
            JSONObject background=new JSONObject().put("backgroundType",0).put("backgroundIndex",0);
            JSONObject scene=new JSONObject().put("cameraIndex",0).put("backgroundAlpha",1.0).put("backgroundsConfig",background);
            JSONObject config=new JSONObject().put("characterSceneConfig",scene);
            call("beginLoadingCharacter",new Class<?>[]{String.class,String.class},id,config.toString());
        });
    }
    public boolean appearanceBusy(){return appearance!=null||loading||unloading;}
    public void retry(){
        if(closed||!ready){status("角色引擎尚未就绪，请等待或重新打开应用");return;}
        if(unloading){status("场景正在恢复，请等待");return;}
        // Drain the original scene first; never start a second load after timeout.
        appearance=null;faulted=false;loading=false;unloading=true;deadline("场景恢复");status("正在恢复角色场景");queue(()->call("beginUnloadingCharacter",new Class<?>[0]));
    }
    public void applyAppearance(String cloth,String hair,boolean defaults){
        try{
            if(closed||!ready||faulted||loading||unloading||loaded==null||!loaded.equals(wanted)||appearance!=null)throw new Exception("角色尚未就绪或正在换装");
            cloth=WardrobeCatalog.normalize(activity,loaded,"cloth",cloth);hair=WardrobeCatalog.normalize(activity,loaded,"hair",hair);
            appearance=new AppearanceJob(loaded,cloth,hair,true,defaults);listener.appearance("正在应用外观，等待角色回执",true);
            // Default outfits are embedded in scenes and may not have standalone
            // Addressables entries. Reload without injecting guessed default IDs.
            if(defaults||(cloth.isEmpty()&&!currentCloth.isEmpty())||(hair.isEmpty()&&!currentHair.isEmpty())){
                unloading=true;deadline("外观场景重载");queue(()->call("beginUnloadingCharacter",new Class<?>[0]));
            }else advanceAppearance();
        }catch(Exception e){listener.appearance(e.getMessage(),false);}
    }
    private void appearanceFailed(String reason){appearance=null;faulted=true;listener.appearance(reason+"；未保存。点重试角色还原已保存外观",false);}
    private void advanceAppearance(){
        AppearanceJob job=appearance;if(job==null||closed||!job.role.equals(loaded)||!job.role.equals(wanted)||loading||unloading)return;
        if(!job.cloth.equals(currentCloth)){job.type=0;job.expected=job.cloth;}
        else if(!job.hair.equals(currentHair)){job.type=1;job.expected=job.hair;}
        else{
            appearance=null;
            try{if(job.persist){if(job.defaults)WardrobeCatalog.defaults(activity,job.role);else WardrobeCatalog.save(activity,job.role,job.cloth,job.hair);}listener.appearance(job.persist?"外观已应用并保存":"外观已恢复",false);}
            catch(Exception e){listener.appearance(e.getMessage(),false);}return;
        }
        if(job.expected.isEmpty()){appearanceFailed("默认外观需重新加载场景");return;}
        final int type=job.type;final String id=job.expected;listener.appearance(type==0?"正在加载服装":"正在加载发型",true);
        queue(()->{if(type==0)call("changeCloth",new Class<?>[]{String.class,boolean.class},id,false);else call("changeHair",new Class<?>[]{String.class},id);});
        ui.postDelayed(()->{if(appearance==job&&job.type==type&&job.expected.equals(id))appearanceFailed("外观回执超时");},30000);
    }
    public boolean canSpeak(){return !closed&&ready&&!faulted&&!loading&&!unloading&&appearance==null&&loaded!=null&&loaded.equals(wanted);}
    public void speakPcm(String id,byte[] pcm){if(!canSpeak()||pcm.length==0||pcm.length%2!=0){status("角色未就绪或语音格式无效");return;}nativeSpeechId=id;queue(()->{call("appendInferenceSpeech",new Class<?>[]{String.class,byte[].class},id,pcm);call("completeInferenceSpeech",new Class<?>[]{String.class},id);});}
    public void interrupt(){nativeSpeechId="";if(bridge!=null&&ready)queue(()->call("interruptInference",new Class<?>[0]));}
    public void lifecycle(String method){if(player!=null)try{invoke(player,method,new Class<?>[0]);}catch(Throwable e){failure(e);}}
    public void windowFocus(boolean hasFocus){if(player!=null)try{if(hasFocus)invoke(player,"onResume",new Class<?>[0]);invoke(player,"windowFocusChanged",new Class<?>[]{boolean.class},hasFocus);}catch(Throwable e){failure(e);}}
    public void configuration(Configuration config){if(player!=null)try{invoke(player,"configurationChanged",new Class<?>[]{Configuration.class},config);}catch(Throwable e){failure(e);}}
    public void detach(){
        closed=true;
        if(bridge!=null&&callback!=null)try{bridgeType.getMethod("unregisterCallback",Class.forName("inc.animation.sdk.internal.unity.NativeBridge$Callback")).invoke(bridge,callback);}catch(Exception ignored){}
        lifecycle("onPause");lifecycle("onStop");
        // Match the original application-wide player ownership: do not destroy its
        // process-wide engine during Activity recreation.
    }
}
