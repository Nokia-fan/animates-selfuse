package local.animates.originalui;

import android.app.Activity;
import java.io.*;
import java.lang.reflect.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Original theme and screen binaries with local state, navigation and action adapters. */
public final class OriginalRenderer {
    interface Body{Object run(Object[] args)throws Exception;}
    private final Activity activity;private final ClassLoader loader;private final Class<?> composer,fn2;
    private final Object unit,root,state,route;private final Method rootInvoke,setState,getState,screen;
    private final OriginalSettings settings;
    private final Object settingsRevision;
    private OriginalSettingFields settingsFields;
    private int settingsChanges;
    private Object conversation,characters,diary;
    private final List<Object> notices=new ArrayList<>();private final Constructor<?> notice;
    public OriginalRenderer(Activity activity)throws Exception{
        this.activity=activity;loader=activity.getClassLoader();composer=type("x2.g0");fn2=type("oy.e");unit=type("yx.b0").getField("a").get(null);
        notice=type("np.h").getConstructor(String.class,String.class,String.class,List.class,boolean.class);
        List<?> assets=(List<?>)type("np.e").getField("c").get(null);
        for(Object asset:assets){String path=(String)asset.getClass().getField("c").get(asset);int title=asset.getClass().getField("a").getInt(asset),subtitle=asset.getClass().getField("b").getInt(asset);String text;
            try(InputStream in=activity.getAssets().open(path);ByteArrayOutputStream out=new ByteArrayOutputStream()){byte[] b=new byte[8192];int n;while((n=in.read(b))!=-1)out.write(b,0,n);text=out.toString("UTF-8");}
            notices.add(notice.newInstance(path,activity.getString(title),activity.getString(subtitle),Arrays.asList(text.split("\\r?\\n\\s*\\r?\\n")),false));
        }
        for(String[] own:new String[][]{{"selfuse-java-websocket.txt","Java-WebSocket 1.6.0"},{"selfuse-slf4j.txt","SLF4J 2.0.13"}}){
            if(!Arrays.asList(activity.getAssets().list("licenses")).contains(own[0]))continue;
            String path="licenses/"+own[0];String text;try(InputStream in=activity.getAssets().open(path);ByteArrayOutputStream out=new ByteArrayOutputStream()){byte[] b=new byte[8192];int n;while((n=in.read(b))!=-1)out.write(b,0,n);text=out.toString("UTF-8");}
            notices.add(notice.newInstance(path,own[1],"MIT License · 自用语音依赖",Arrays.asList(text.split("\\r?\\n\\s*\\r?\\n")),false));
        }
        Object licenseState=type("np.i").getConstructor(List.class,boolean.class).newInstance(new ArrayList<>(notices),false);
        state=type("x2.q").getMethod("y",Object.class).invoke(null,licenseState);getState=state.getClass().getMethod("getValue");setState=state.getClass().getMethod("setValue",Object.class);
        Object dispatch=function("oy.c",args->{String id=(String)args[0].getClass().getField("a").get(args[0]);toggle(id);return unit;});
        String requested=activity.getIntent().getStringExtra("screen");
        String notified=activity.getIntent().getStringExtra("notification_character");if("local.animates.selfuse.OPEN_ROLE".equals(activity.getIntent().getAction())&&"Ani".equals(notified)){activity.getSharedPreferences("selfuse_config",0).edit().putString("character",notified).commit();requested="conversation";}
        if(requested==null)try{type("local.animates.originalui.OriginalConversation");requested="conversation";}catch(ClassNotFoundException ignored){}
        String initial="conversation".equals(requested)?"conversation":"characters".equals(requested)?"characters":"settings".equals(requested)?"settings":"licenses";
        route=type("x2.q").getMethod("y",Object.class).invoke(null,initial);
        settingsRevision=type("x2.q").getMethod("y",Object.class).invoke(null,0);
        settings=new OriginalSettings(activity,loader,()->navigate("licenses"),()->navigate("characters"),()->{if(conversation!=null)navigate("conversation");else activity.finish();});
        if("conversation".equals(initial))conversation=type("local.animates.originalui.OriginalConversation").getConstructor(Activity.class,Runnable.class,Runnable.class).newInstance(activity,(Runnable)()->navigate("settings"),(Runnable)()->navigate("diary"));
        if("characters".equals(initial)){createCharacters();characters.getClass().getMethod("startup",boolean.class).invoke(characters,true);}
        Object back=function("oy.a",args->{if(!"licenses".equals(initial))navigate("settings");else activity.finish();return unit;});
        screen=type("np.b").getMethod("a",type("np.i"),type("oy.c"),type("oy.a"),composer,int.class);
        Object systemBack=function("oy.a",args->{String page=(String)getState.invoke(route);if("diary".equals(page)&&Boolean.TRUE.equals(diary.getClass().getMethod("closeDetailOrMenu").invoke(diary)))return unit;if("licenses".equals(page)||"characters".equals(page))navigate("settings");else navigate(initial);return unit;});
        Method backHandler=type("u7.f").getMethod("b",boolean.class,type("oy.a"),composer,int.class,int.class);
        Method startPage=composer.getMethod("a0",int.class),endPage=composer.getMethod("q",boolean.class);
        Method rememberSettingsState=type("k3.l").getMethod("f",composer);
        Method provideSettingsState=type("k3.e").getMethod("a",Object.class,type("h3.e"),composer,int.class);
        Object settingsContent=composable(0x1a8a7103,args->{settings.compose(args[0]);return unit;});
        Object content=composable(0x1a8a7102,args->{
            String page=(String)getState.invoke(route);
            getState.invoke(settingsRevision);
            SettingsPage form=((OriginalUiActivity)activity).currentSettingsPage();
            // Keep the saver outside the route branch. The covered full page leaves composition,
            // while its shipped rememberSaveable ScrollState stays in this route's saved state.
            Object settingsSavedState=rememberSettingsState.invoke(null,args[0]);
            backHandler.invoke(null,form==null&&!initial.equals(page),systemBack,args[0],0,0);
            if(form==null||form.isSheet()){
                if("settings".equals(page))provideSettingsState.invoke(settingsSavedState,"settings-home",settingsContent,args[0],0);
                else if("characters".equals(page))characters.getClass().getMethod("compose",Object.class).invoke(characters,args[0]);
                else if("diary".equals(page))diary.getClass().getMethod("compose",Object.class).invoke(diary,args[0]);
                else if("conversation".equals(page))conversation.getClass().getMethod("compose",Object.class).invoke(conversation,args[0]);
                else screen.invoke(null,getState.invoke(state),dispatch,back,args[0],0);
            }
            if(form!=null){
                if(settingsFields==null)settingsFields=new OriginalSettingFields(activity);
                startPage.invoke(args[0],form.compositionKey);
                form.compose(settingsFields,args[0]);
                endPage.invoke(args[0],false);
            }
            return unit;
        });
        Object quality=type("pw.f").getField("a").get(null),clamp=type("xo.q").getField("d").get(null);
        Method theme=type("android.support.v4.media.session.a").getMethod("a",type("pw.f"),type("pw.l"),type("h3.e"),composer,int.class);
        Object themed=composable(0x1a8a7101,args->{theme.invoke(null,quality,clamp,content,args[0],432);return unit;});
        Object local=type("rv.c").getField("a").get(null),provided=local.getClass().getMethod("a",Object.class).invoke(local,OriginalImages.get(activity));
        Method provider=type("x2.q").getMethod("a",type("x2.p1"),type("oy.e"),composer,int.class);
        root=composable(0x1a8a7100,args->{provider.invoke(null,provided,themed,args[0],0);return unit;});rootInvoke=root.getClass().getMethod("a",int.class,composer);
        android.util.Log.i("OriginalUiProbe","Original screen/theme loaded; local notices="+notices.size());
    }
    private Class<?> type(String name)throws Exception{return Class.forName(name,true,loader);}
    private Object function(String name,Body body)throws Exception{
        return Proxy.newProxyInstance(loader,new Class<?>[]{type(name)},(proxy,method,args)->{
            if(method.getDeclaringClass()==Object.class){switch(method.getName()){case "hashCode":return System.identityHashCode(proxy);case "equals":return proxy==args[0];case "toString":return "OriginalUiLocalCallback";}}
            try{return body.run(args==null?new Object[0]:args);}catch(InvocationTargetException e){throw e.getCause();}
        });
    }
    private Object composable(int key,Body body)throws Exception{return type("h3.e").getConstructor(int.class,boolean.class,type("yx.e")).newInstance(key,true,function("oy.e",body));}
    private void createCharacters()throws Exception{
        java.util.function.Consumer<String> selected=id->{try{
            if(conversation==null)conversation=type("local.animates.originalui.OriginalConversation").getConstructor(Activity.class,Runnable.class,Runnable.class).newInstance(activity,(Runnable)()->navigate("settings"),(Runnable)()->navigate("diary"));
            conversation.getClass().getMethod("selectCharacter",String.class).invoke(conversation,id);settings.refreshCharacter();navigate("conversation");
        }catch(Exception e){throw new IllegalStateException("Local character selection failed",e);}};
        characters=type("local.animates.originalui.OriginalCharacters").getConstructor(Activity.class,java.util.function.Consumer.class,Runnable.class).newInstance(activity,selected,(Runnable)()->navigate("settings"));
    }
    private void navigate(String name){
        try{
            String previous=(String)getState.invoke(route);
            boolean enteringDiary="diary".equals(name)&&!"diary".equals(previous);
            if("characters".equals(name)){
                if(characters==null)try{createCharacters();}
                catch(ClassNotFoundException e){android.widget.Toast.makeText(activity,"角色页暂时无法打开",android.widget.Toast.LENGTH_SHORT).show();return;}
                else characters.getClass().getMethod("refresh",String.class).invoke(characters,activity.getSharedPreferences("selfuse_config",0).getString("character","Ani"));
            }
            if("settings".equals(name))settings.refreshCharacter();
            if(enteringDiary){
                if(diary==null)diary=type("local.animates.originalui.OriginalDiary").getConstructor(Activity.class,Runnable.class).newInstance(activity,(Runnable)()->navigate("conversation"));
                diary.getClass().getMethod("shown",boolean.class).invoke(diary,true);
            }else if(diary!=null&&"diary".equals(previous)&&!"diary".equals(name)){
                diary.getClass().getMethod("shown",boolean.class).invoke(diary,false);
            }
            setState.invoke(route,name);
            if(conversation!=null)conversation.getClass().getMethod("shown",boolean.class).invoke(conversation,"conversation".equals(name));
        }catch(Exception e){throw new IllegalStateException("Local navigation failed",e);}
    }
    public void lifecycle(String name){callConversation("lifecycle",String.class,name);}
    void refreshSettingsPage(){
        try{setState.invoke(settingsRevision,++settingsChanges);}
        catch(Exception e){throw new IllegalStateException("Could not refresh settings page",e);}
    }
    public void openConversation(){try{if(conversation==null)conversation=type("local.animates.originalui.OriginalConversation").getConstructor(Activity.class,Runnable.class,Runnable.class).newInstance(activity,(Runnable)()->navigate("settings"),(Runnable)()->navigate("diary"));navigate("conversation");}catch(Exception e){throw new IllegalStateException(e);}}
    public void focus(boolean focus){callConversation("focus",boolean.class,focus);}
    public void permissions(int code,int[] results){if(conversation!=null)try{conversation.getClass().getMethod("permissions",int.class,int[].class).invoke(conversation,code,results);}catch(Exception e){throw new IllegalStateException("Permission callback failed",e);}}
    public void touch(android.view.MotionEvent event){try{if("conversation".equals(getState.invoke(route)))callConversation("touch",android.view.MotionEvent.class,event);}catch(Exception e){throw new IllegalStateException("Touch route failed",e);}}
    private void callConversation(String name,Class<?> type,Object arg){if(conversation!=null)try{conversation.getClass().getMethod(name,type).invoke(conversation,arg);}catch(Exception e){throw new IllegalStateException("Conversation lifecycle failed",e);}}
    public void close(){if(diary!=null)try{diary.getClass().getMethod("shown",boolean.class).invoke(diary,false);}catch(Exception ignored){android.util.Log.w("OriginalUiProbe","Diary cleanup failed");}if(conversation!=null)try{conversation.getClass().getMethod("close").invoke(conversation);}catch(Exception ignored){android.util.Log.w("OriginalUiProbe","Conversation cleanup failed");}}
    private void toggle(String id)throws Exception{
        for(int i=0;i<notices.size();i++){Object old=notices.get(i);Class<?> c=old.getClass();if(id.equals(c.getField("a").get(old))){notices.set(i,notice.newInstance(id,c.getField("b").get(old),c.getField("c").get(old),c.getField("d").get(old),!c.getField("e").getBoolean(old)));break;}}
        setState.invoke(state,type("np.i").getConstructor(List.class,boolean.class).newInstance(new ArrayList<>(notices),false));android.util.Log.i("OriginalUiProbe","Original notice toggle handled locally");
    }
    public void compose(Object composer,int changed){try{rootInvoke.invoke(root,changed,composer);}catch(Exception e){Throwable cause=e instanceof InvocationTargetException?e.getCause():e;throw new IllegalStateException("Original Compose rendering failed",cause);}}
}
