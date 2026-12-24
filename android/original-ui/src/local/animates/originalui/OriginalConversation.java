package local.animates.originalui;

import android.app.Activity;
import android.widget.Toast;
import java.lang.reflect.*;
import java.util.*;
import local.animates.selfuse.*;
import org.json.*;

/** The actual gf.b.c ConversationScreen with local archive/API controllers. */
public final class OriginalConversation implements AutoCloseable {
    private static java.lang.ref.WeakReference<OriginalConversation> active=new java.lang.ref.WeakReference<>(null);
    private final Activity activity;private final OriginalAbi abi;private final Object state;
    private final Object[] values,args;private final Method screen;private final ChatStore store;
    private ClientConfig config;private ApiClient request;private int epoch,reveal;private boolean closed;private String activeQuestion="";
    private NativeRuntime runtime;private VoiceController voice;private boolean recording,visible=true,routeVisible=true;
    private OriginalAppearance appearance;
    private boolean continuous;private final android.os.Handler voiceLoop=new android.os.Handler(android.os.Looper.getMainLooper());
    private final Runnable listenAgain=new Runnable(){public void run(){
        if(!continuous||closed)return;
        if(!visible||!routeVisible){endContinuous();return;}
        if(request==null&&voice!=null&&!voice.isBusy()&&runtime!=null&&runtime.canSpeak())voice.beginContinuousRecording();
        if(continuous)voiceLoop.postDelayed(this,300);
    }};
    private void endContinuous(){continuous=false;voiceLoop.removeCallbacks(listenAgain);}
    public static boolean continuousEnabled(Activity a){OriginalConversation c=active.get();return c!=null&&c.activity==a&&c.continuous;}
    public static void continuousToggle(Activity a){OriginalConversation c=active.get();if(c==null||c.activity!=a||c.voice==null)return;
        if(c.continuous){c.endContinuous();c.voice.stop();c.notice("连续语音已关闭");return;}
        try{VoiceConfig v=VoiceConfig.load(a);if(!v.autoSpeak||!v.tts.enabled||!v.stt.enabled)throw new Exception("请先在语音设置启用TTS、STT和自动朗读");v.stt.url("stt");v.tts.url("tts");
            if(a.checkSelfPermission(android.Manifest.permission.RECORD_AUDIO)!=android.content.pm.PackageManager.PERMISSION_GRANTED){a.requestPermissions(new String[]{android.Manifest.permission.RECORD_AUDIO},68);return;}
            new android.app.AlertDialog.Builder(a).setTitle("开启连续语音").setMessage("前台自动收音，说完后交给你的STT API，识别文字自动发送给聊天API。回复播放时暂停收音，播完再听；离开会话或切后台会关闭。麦克风准确率和听感仍需实际检查。")
                .setNegativeButton("取消",null).setPositiveButton("开启",(d,w)->{if(c.closed||!c.visible||!c.routeVisible)return;c.cancel();c.voice.stop();c.continuous=true;c.voiceLoop.post(c.listenAgain);}).show();
        }catch(Exception e){c.notice(e.getMessage());}
    }
    private Toast statusToast;
    public OriginalConversation(Activity activity,Runnable settings,Runnable diary)throws Exception{
        this.activity=activity;abi=new OriginalAbi(activity.getClassLoader());
        ConfigStore.importPrivateProvision(activity);config=ConfigStore.load(activity);store=new ChatStore(activity);
        values=new Object[]{store.draft(config.character),abi.field("aw.b","a"),false,true,false,abi.make("mr.q0",CharacterCatalog.available(activity,config.character)?"开始和我聊聊吧。":"此验证包尚未包含角色场景；聊天使用本机API配置",true,0),false,abi.field("mr.h0","a"),false,false,0L,0,true,false,null,null};
        state=abi.mutable(abi.make("mr.r0",values));
        ArrayList<JSONObject> last=store.recent(config.character,1);
        if(!last.isEmpty()&&last.get(0).optString("role").equals("assistant"))values[5]=abi.make("mr.q0",last.get(0).optString("content"),true,++reveal);
        update();
        Object noAction=abi.function("oy.a",(m,a)->{pending();return abi.unit;});
        OriginalAbi.Body capabilityAction=(m,a)->abi.unit;
        Object onboarding=abi.capability("du.a",abi.make("vr.n",(Object)null),capabilityAction);
        Object nudges=abi.capability("du.a",abi.make("ur.r",(Object)null),capabilityAction);
        Object camera=abi.capability("pr.f",abi.make("pr.o",false),capabilityAction);
        Object memory=abi.capability("du.a",abi.make("sr.v",null,abi.make("d5.r",7,0L,(String)null),false,config.character,null),capabilityAction);
        Object review=abi.capability("du.a",null,capabilityAction);
        Object scene=abi.capability("du.a",abi.make("rr.h",false,null,abi.field("rr.f","a")),capabilityAction);
        Object events=abi.eventFlow(),source=abi.function("fu.c",(m,a)->events);
        Object dispatch=abi.function("oy.c",(m,a)->{action(a[0]);return abi.unit;});
        Object onSettings=abi.function("oy.a",(m,a)->{settings.run();return abi.unit;});
        Object onDiary=abi.function("oy.a",(m,a)->{diary.run();return abi.unit;});
        Object onScreen=abi.function("oy.a",(m,a)->{((OriginalUiActivity)activity).showScreen();return abi.unit;});
        Object onPip=abi.function("oy.a",(m,a)->{((OriginalUiActivity)activity).enterPip();return abi.unit;});
        Object voiceLevel=abi.function("oy.a",(m,a)->0f);
        Object noArg=abi.function("oy.c",(m,a)->{pending();return abi.unit;});
        Object foreground=abi.composable(0x1a8a7133,"oy.g",(m,a)->abi.unit);
        Object background=abi.composable(0x1a8a7134,"oy.g",(m,a)->abi.unit);
        Object bounds=abi.make("yr.r",0f,0f);
        args=new Object[]{null,abi.make("qr.a"),voiceLevel,source,onboarding,nudges,camera,dispatch,memory,review,scene,onSettings,onDiary,noAction,noArg,onScreen,onPip,noAction,noAction,foreground,bounds,null,background,null,0,0};
        screen=abi.method("gf.b","c","mr.r0","qr.a","oy.a","fu.c","du.a","du.a","pr.f","oy.c","du.a","du.a","du.a","oy.a","oy.a","oy.a","oy.c","oy.a","oy.a","oy.a","oy.a","h3.e","yr.r","n3.q","h3.e","x2.g0","int","int");
        active=new java.lang.ref.WeakReference<>(this);
        if(CharacterCatalog.available(activity,config.character)){
            runtime=new NativeRuntime(activity,new NativeRuntime.Listener(){
                public void status(String text){notice(text);}
                public void loaded(String id){values[2]=id.equals(config.character);update();}
                public void appearance(String text,boolean busy){if(appearance!=null)appearance.status(text,busy);}
                public void audio(String id,byte[] pcm,boolean first){if(voice!=null)voice.nativeAudio(id,pcm,first);}
                public void speechDone(String id){if(voice!=null)voice.nativeDone(id);}
                public void speechInterrupted(String id){if(voice!=null)voice.nativeInterrupted(id);}
            });
            voice=new VoiceController(activity,new VoiceController.Engine(){public boolean ready(){return runtime!=null&&runtime.canSpeak();}public void pcm(String id,byte[] pcm){runtime.speakPcm(id,pcm);}public boolean streaming(){return true;}public void append(String id,byte[] pcm,boolean first){runtime.appendSpeech(id,pcm,first);}public void complete(String id){runtime.completeSpeech(id);}public void stop(){if(runtime!=null)runtime.interrupt();}},new VoiceController.Listener(){
                public void status(String text){if(closed)return;recording=voice!=null&&voice.isRecording();values[3]=!recording;update();Toast.makeText(activity,text,Toast.LENGTH_SHORT).show();}
                public void failed(){endContinuous();}
                public void transcript(String text){
                    recording=false;values[3]=true;String draft=(String)values[0];
                    if(text.trim().isEmpty()){endContinuous();notice("未识别到文字，原草稿保留");update();return;}
                    boolean hasDraft=!draft.trim().isEmpty();values[0]=hasDraft?draft+"\n"+text:text;
                    store.draft(config.character,(String)values[0]);update();
                    if(hasDraft){endContinuous();notice("识别文字已追加到草稿，请确认后发送");}else if(continuous)submit();
                }
            });
            runtime.select(config.character);activity.getWindow().getDecorView().post(()->{if(!closed)runtime.initialize(((OriginalUiActivity)activity).nativeHost());});
        }
    }
    private void pending(){Toast.makeText(activity,"此项尚未接入本机引擎",Toast.LENGTH_SHORT).show();}
    private void notice(String text){activity.runOnUiThread(()->{if(closed)return;if(statusToast!=null)statusToast.cancel();statusToast=Toast.makeText(activity,text,Toast.LENGTH_SHORT);statusToast.show();});}
    private void update(){try{if(!closed)abi.set(state,abi.make("mr.r0",values));}catch(Exception e){throw new IllegalStateException("Original conversation state failed",e);}}
    private void message(String text){activity.runOnUiThread(()->{try{if(closed)return;values[5]=abi.make("mr.q0",text,true,++reveal);update();}catch(Exception e){throw new IllegalStateException("Original transcript state failed",e);}});}
    private void action(Object event)throws Exception{
        switch(event.getClass().getName()){
            case "mr.v":values[0]=event.getClass().getField("a").get(event);store.draft(config.character,(String)values[0]);update();break;
            case "mr.d0":submit();break;
            case "mr.f0":toggleRecording();break;
            case "mr.x":endContinuous();cancel();if(voice!=null)voice.stop();message("已停止本轮请求和语音");break;
            case "mr.b0":case "mr.c0":break;
            default:pending();
        }
    }
    private void submit(){
        submit(null);
    }
    private void submit(byte[] image){
        if(request!=null){cancel();message("已停止上一轮；草稿保留");return;}
        final String question=((String)values[0]).trim();if(question.isEmpty())return;
        final ClientConfig snapshot;final ArrayList<JSONObject> history;final String pair=UUID.randomUUID().toString();
        try{
            config=ConfigStore.load(activity);snapshot=ClientConfig.fromJson(config.json(true));snapshot.systemPrompt=store.persona(snapshot.character);
            try(PersonalStore personal=new PersonalStore(activity)){snapshot.sharedContext=personal.shared(snapshot.character);}
            PersonalPolicy p=PersonalPolicy.load(activity);snapshot.memoryToolsEnabled=p.memory&&p.allowed(snapshot);
            if(!store.pending(snapshot.character).optString("answer").isEmpty()){endContinuous();resolvePending();return;}
            snapshot.imageJpeg=image;history=store.recent(snapshot.character,Math.max(2,snapshot.contextTurns*2));snapshot.endpoint();ApiClient.payload(snapshot,history,question);
        }catch(Exception e){endContinuous();message(e.getMessage()==null?"本机配置无法读取":e.getMessage());return;}
        if(voice!=null)voice.stop(); // A valid new turn interrupts the previous spoken reply.
        ApiClient client=new ApiClient();request=client;activeQuestion=question;final int token=++epoch;values[0]="";update();message("正在请求自有API…");
        final StringBuilder partial=new StringBuilder();
        new Thread(()->client.execute(snapshot,history,question,new ApiClient.Listener(){
            public void delta(String text){activity.runOnUiThread(()->{if(closed||token!=epoch)return;partial.append(text);message(partial.toString());});}
            public void complete(String text){activity.runOnUiThread(()->{if(closed||token!=epoch)return;request=null;
                    try{PersonalPolicy p=PersonalPolicy.load(activity);boolean memory=snapshot.memoryRequested&&p.memory&&p.allowed(snapshot);store.append(snapshot.character,pair,question,text,false,"",memory,(String)values[0]);message(text);if(visible&&routeVisible&&voice!=null)voice.auto(text);if(!visible)LocalNotifications.reply(activity,snapshot.character);if(memory)PersonalTasks.kick(activity);}
                catch(Exception e){endContinuous();message("保存失败，请保留本页："+text);}
            });}
            public void incomplete(String text,String reason){activity.runOnUiThread(()->{if(closed||token!=epoch)return;request=null;endContinuous();String nextDraft=((String)values[0]).isEmpty()?question:(String)values[0];store.pending(snapshot.character,pair,question,text,reason,nextDraft);values[0]=nextDraft;update();message("回复未完成，已暂存（"+reason+"）：\n"+text);});}
            public void error(String text){activity.runOnUiThread(()->{if(closed||token!=epoch)return;request=null;endContinuous();if(((String)values[0]).isEmpty())values[0]=question;store.draft(snapshot.character,(String)values[0]);update();message(text);});}
        }),"original-ui-own-api").start();
    }
    private void resolvePending()throws Exception{
        final String character=config.character;final JSONObject pending=store.pending(character);
        new android.app.AlertDialog.Builder(activity).setTitle("上一条回复尚未完成")
            .setMessage(pending.optString("answer")+"\n\n可保存为未完成，或保存后继续生成。")
            .setNegativeButton("返回",null)
            .setNeutralButton("保存为未完成",(d,w)->savePending(character,pending,false))
            .setPositiveButton("继续生成",(d,w)->savePending(character,pending,true)).show();
    }
    private void savePending(String character,JSONObject pending,boolean resume){
        if(closed||!character.equals(config.character))return;
        try{
            String remainingDraft=(String)values[0];boolean hasNextDraft=!remainingDraft.isEmpty()&&!remainingDraft.equals(pending.getString("question"));
            store.append(character,pending.getString("id"),pending.getString("question"),pending.getString("answer"),true,pending.optString("reason"),false,remainingDraft);
            store.discardPending(character);
            if(resume){values[0]="请继续完成下面尚未写完的回复，不要重复已写的内容。\n\n原问题：\n"+pending.getString("question")+"\n\n已写的回复：\n"+pending.getString("answer");store.draft(character,(String)values[0]);update();submit();if(hasNextDraft){values[0]=remainingDraft;store.draft(character,remainingDraft);update();}}
            else message("已保存为未完成；可以继续发送新问题");
        }catch(Exception e){message("未完成回复处理失败，请保留本机数据");}
    }
    private void cancel(){epoch++;ApiClient c=request;request=null;if(c!=null){new Thread(c::cancel,"original-ui-cancel").start();if(((String)values[0]).isEmpty())values[0]=activeQuestion;store.draft(config.character,(String)values[0]);update();}}
    public void selectCharacter(String id)throws Exception{
        endContinuous();
        if(appearance!=null){appearance.close();appearance=null;}
        if(!Arrays.asList(CharacterCatalog.IDS).contains(id))throw new IllegalArgumentException("Unknown local role");
        if(runtime!=null&&!CharacterCatalog.available(activity,id))throw new Exception("此角色资源尚未安装");
        if(request==null)store.draft(config.character,(String)values[0]);cancel();if(voice!=null)voice.stop();config.character=id;ConfigStore.character(activity,id);values[0]=store.draft(id);values[2]=false;
        ArrayList<JSONObject> last=store.recent(id,1);message(last.isEmpty()?"开始和我聊聊吧。":last.get(0).optString("content"));if(runtime!=null)runtime.select(id);else Toast.makeText(activity,"此验证包仅更新选择，尚未包含角色场景",Toast.LENGTH_SHORT).show();update();
    }
    private void toggleRecording(){
        if(continuous){endContinuous();if(voice!=null)voice.stop();return;}
        if(voice==null){pending();return;}
        if(activity.checkSelfPermission(android.Manifest.permission.RECORD_AUDIO)!=android.content.pm.PackageManager.PERMISSION_GRANTED){activity.requestPermissions(new String[]{android.Manifest.permission.RECORD_AUDIO},67);return;}
        if(recording){recording=false;values[3]=true;voice.finishRecording(true);}else{voice.beginRecording();recording=voice.isRecording();values[3]=!recording;}update();
    }
    public void permissions(int requestCode,int[] results){if(requestCode==68){if(results.length>0&&results[0]==android.content.pm.PackageManager.PERMISSION_GRANTED)continuousToggle(activity);else notice("未获麦克风许可，连续语音未开启");return;}if(requestCode==67){if(results.length>0&&results[0]==android.content.pm.PackageManager.PERMISSION_GRANTED)toggleRecording();else Toast.makeText(activity,"未获麦克风许可，未开始录音",Toast.LENGTH_SHORT).show();}}
    public static void preview(Activity activity,VoiceConfig.Endpoint endpoint,String text){OriginalConversation current=active.get();if(current==null||current.activity!=activity||current.voice==null){Toast.makeText(activity,"角色语音尚未就绪",Toast.LENGTH_SHORT).show();return;}current.voice.speak(endpoint,text);}
    public static void stopCurrent(Activity activity){OriginalConversation c=active.get();if(c!=null&&c.activity==activity){c.endContinuous();c.cancel();if(c.voice!=null)c.voice.stop();}}
    public static void showAppearance(Activity activity){OriginalConversation c=active.get();if(c==null||c.activity!=activity||c.runtime==null){Toast.makeText(activity,"当前验证包没有角色场景",Toast.LENGTH_SHORT).show();return;}try{if(c.appearance!=null)c.appearance.close();c.appearance=new OriginalAppearance(activity,c.runtime,c.config.character);c.appearance.show();}catch(Exception e){Toast.makeText(activity,"外观目录无法读取",Toast.LENGTH_SHORT).show();}}
    public static void sendFrame(Activity activity,byte[] jpeg,String question){OriginalConversation c=active.get();if(c==null||c.activity!=activity)return;try{if(c.request!=null||!c.store.pending(c.config.character).optString("answer").isEmpty()){Toast.makeText(activity,"请先完成或处理当前回复，截图未发送",Toast.LENGTH_SHORT).show();return;}c.values[0]=question;c.store.draft(c.config.character,question);c.update();c.submit(jpeg);}catch(Exception e){Toast.makeText(activity,"本机会话无法读取，截图未发送",Toast.LENGTH_SHORT).show();}}
    public static void openRole(Activity activity,String role)throws Exception{OriginalConversation c=active.get();if(c!=null&&c.activity==activity&&!c.config.character.equals(role))c.selectCharacter(role);LocalNotifications.clear(activity,role);}
    public void shown(boolean shown){routeVisible=shown;if(runtime==null)return;if(!shown){endContinuous();if(voice!=null)voice.stop();recording=false;values[3]=true;update();}runtime.lifecycle("onResume");runtime.windowFocus(true);}
    public void lifecycle(String method){if(method.equals("onResume")){visible=true;PersonalTasks.initialize(activity);PersonalTasks.kick(activity);LocalNotifications.clear(activity,config.character);}if(method.equals("onPause")||method.equals("onStop"))visible=false;if(runtime!=null&&!(method.equals("onPause")&&((OriginalUiActivity)activity).keepSceneActive()))runtime.lifecycle(method);if(method.equals("onPause")&&voice!=null){endContinuous();voice.finishRecording(false);recording=false;values[3]=true;update();}if(method.equals("onStop")&&voice!=null){voice.stop();update();}}
    public void focus(boolean focus){if(runtime!=null)runtime.windowFocus(focus||((OriginalUiActivity)activity).keepSceneActive());}
    public void touch(android.view.MotionEvent event){if(runtime!=null)runtime.touch(event);}
    public void compose(Object composer)throws Exception{args[0]=abi.value(state);args[23]=composer;screen.invoke(null,args);}
    public void close(){if(closed)return;endContinuous();closed=true;cancel();if(statusToast!=null)statusToast.cancel();if(appearance!=null)appearance.close();if(voice!=null)voice.close();if(runtime!=null)runtime.detach();store.close();}
}
