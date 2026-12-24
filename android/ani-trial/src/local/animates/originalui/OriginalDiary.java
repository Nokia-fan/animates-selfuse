package local.animates.originalui;

import android.app.Activity;

import android.database.Cursor;
import android.os.Handler;
import android.os.Looper;
import android.widget.Toast;
import java.lang.reflect.Method;
import java.time.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicBoolean;
import org.json.*;
import local.animates.selfuse.*;

/** Shipped diary screen over role-isolated local records; no vendor services. */
public final class OriginalDiary {
    private final Activity activity;private final OriginalAbi abi;private final Runnable back;
    private final Object state,dispatch,onBack;private final Method screen;
    private Object headerMood;
    private String thoughtTitle;
    private Object pager,checkpoint,share,opened;private String role,openedId;private boolean menu;private int daysTogether;
    private final Handler ui=new Handler(Looper.getMainLooper());
    private AutoCloseable observation;
    private int observationGeneration;
    private final Map<String,Object> entries=new LinkedHashMap<>();
    private final Map<LocalDate,List<String>> byDay=new LinkedHashMap<>();
    public OriginalDiary(Activity activity,Runnable back)throws Exception{
        this.activity=activity;this.back=back;abi=new OriginalAbi(activity.getClassLoader());
        role=activity.getSharedPreferences("selfuse_config",0).getString("character","Ani");
        state=abi.mutable(model());
        dispatch=abi.function("oy.c",(m,a)->{switch(a[0].getClass().getName()){
            case "wq.e":openedId=null;opened=null;update();break;
            case "wq.j":menu=true;update();break;
            case "wq.h":menu=false;update();break;
            case "wq.d":menu=false;update();new SettingsPage.Builder(activity).setTitle("本机日记与记忆").setMessage("日记按角色保存在本机。相伴天数按本机最早聊天日期计算；自动整理默认关闭，可在本机管理中配置。仅当总许可和单条许可同时开启，资料才会随聊天发送。原厂云端日记不在本机存档中。").setPositiveButton("本机管理",(d,w)->{try{manage();}catch(Exception e){notice("无法打开本机管理");}}).setNegativeButton("关闭",null).show();break;
            case "wq.l":menu=false;update();new SettingsPage.Builder(activity).setTitle("管理本机记忆").setMessage("原版云端重置不适用于本机存档。可进入管理逐条查看和删除记忆；不会清空聊天或其他角色的数据。").setPositiveButton("进入管理",(d,w)->{try{manage();}catch(Exception e){notice("无法打开本机管理");}}).setNegativeButton("取消",null).show();break;
            case "wq.i":menu=false;update();break;
            default:Toast.makeText(activity,"此连接功能尚未配置",Toast.LENGTH_SHORT).show();
        }return abi.unit;});
        onBack=abi.function("oy.a",(m,a)->{if(!closeDetailOrMenu())back.run();return abi.unit;});
        screen=abi.method("wq.b","a","wq.u","du.a","du.a","oy.c","oy.a","x2.g0","int");refresh();
    }
    private Object model()throws Exception{
        String portrait=OriginalCharacterData.diaryPortrait(activity,role);
        Object photo=portrait==null?null:abi.make("wq.e0",portrait,0f,false);
        return abi.make("wq.u",false,OriginalCharacterData.name(activity,role),photo,headerMood,thoughtTitle,null,
            daysTogether,null,false,opened,menu,false,false,null);
    }
    private void update()throws Exception{abi.set(state,model());}
    public boolean closeDetailOrMenu()throws Exception{
        if(menu)menu=false;
        else if(openedId!=null){openedId=null;opened=null;}
        else return false;
        update();
        return true;
    }
    private Object date(LocalDate d)throws Exception{return abi.make("sz.o",d);}
    private Object markup(String s)throws Exception{return abi.make("kw.o",s,abi.field("cz.j","b"),abi.field("cz.j","b"));}
    private String selectedRole(){return activity.getSharedPreferences("selfuse_config",0).getString("character","Ani");}
    public void shown(boolean visible)throws Exception{
        observationGeneration++;
        if(observation!=null){observation.close();observation=null;}
        if(!visible)return;
        String observedRole=selectedRole();
        int generation=observationGeneration;
        AtomicBoolean queued=new AtomicBoolean();
        observation=PersonalStore.observeDiary(observedRole,()->{
            if(!queued.compareAndSet(false,true))return;
            ui.post(()->{
                queued.set(false);
                if(generation!=observationGeneration || !observedRole.equals(selectedRole()))return;
                try{refreshKeepingView();}catch(Exception e){notice("日记刷新失败");}
            });
        });
        try{refresh();}catch(Exception e){shown(false);throw e;}
    }
    public void refresh()throws Exception{
        openedId=null;
        menu=false;
        refreshKeepingView();
    }
    public void refreshKeepingView()throws Exception{
        String activeRole=selectedRole();
        if(!activeRole.equals(role)){
            role=activeRole;
            openedId=null;
            menu=false;
        }
        entries.clear();byDay.clear();
        List<Object> rows=new ArrayList<>();Set<LocalDate> dates=new HashSet<>(),unread=new HashSet<>();
        LocalDate today=LocalDate.now(PersonalStore.ZONE);daysTogether=0;
        try(ChatStore chat=new ChatStore(activity);Cursor c=chat.getReadableDatabase().rawQuery("SELECT min(created_ms) FROM messages WHERE character=?",new String[]{role})){if(c.moveToFirst()&&!c.isNull(0)){LocalDate first=Instant.ofEpochMilli(c.getLong(0)).atOffset(PersonalStore.ZONE).toLocalDate();daysTogether=(int)Math.max(0,java.time.temporal.ChronoUnit.DAYS.between(first,today)+1);}}
        try(PersonalStore store=new PersonalStore(activity)){
            JSONArray all=store.entries(role,"diary");
            List<JSONObject> sorted=new ArrayList<>();for(int i=0;i<all.length();i++)sorted.add(all.getJSONObject(i));
            sorted.sort(Comparator.comparingLong((JSONObject row)->row.optLong("created_ms"))
                .thenComparing(row->row.optString("id")).reversed());
            thoughtTitle=sorted.isEmpty()?null:teaser(sorted.get(0));
            for(JSONObject row:sorted){
                LocalDateTime time=Instant.ofEpochMilli(row.getLong("created_ms")).atOffset(PersonalStore.ZONE).toLocalDateTime();
                LocalDate day=row.optString("day").isEmpty()?time.toLocalDate():LocalDate.parse(row.getString("day"));dates.add(day);
                if(row.optLong("read_ms")==0)unread.add(day);
                Object mood=diaryMood(row.optString("mood"));
                Object item=abi.make("wq.d0",row.getString("id"),date(day),abi.make("wq.f0",abi.make("sz.s",time)),markup(row.getString("title")),markup(row.getString("body")),true,null,mood);
                rows.add(item);entries.put(row.getString("id"),item);
                byDay.computeIfAbsent(day,k->new ArrayList<>()).add(row.getString("id"));
            }
        }
        SortedSet<LocalDate> mondays=new TreeSet<>();mondays.add(today.minusDays(today.getDayOfWeek().getValue()-1));for(LocalDate d:dates)mondays.add(d.minusDays(d.getDayOfWeek().getValue()-1));
        List<Object> weeks=new ArrayList<>();for(LocalDate monday:mondays){List<Object> days=new ArrayList<>();for(int i=0;i<7;i++){LocalDate d=monday.plusDays(i);days.add(abi.make("wq.j0",date(d),d.getDayOfMonth(),d.equals(today),dates.contains(d),unread.contains(d),false,false));}weeks.add(abi.make("wq.k0",date(monday),days));}
        Object content=abi.make("wq.b0",thoughtTitle,daysTogether,null,false,weeks,rows,date(today),false);
        // The shipped DiaryContentUi derives heroEmotion from its first entry.
        headerMood=content.getClass().getField("i").get(content);
        Object next=abi.make("zq.l0",false,false,false,false,content,null);
        if(pager==null){
            checkpoint=abi.call("kz.h1","c",new String[]{"java.lang.Object"},next);
            pager=abi.capabilityFromFlow("du.a",checkpoint,(m,a)->{
            Object event=a[0];String type=event.getClass().getName();
            if(type.equals("zq.g")||type.equals("zq.l"))open((String)event.getClass().getField("a").get(event));
            else if(type.equals("zq.f")){Object date=event.getClass().getField("a").get(event);LocalDate day=(LocalDate)date.getClass().getField("a").get(date);List<String> ids=byDay.get(day);if(ids==null)notice("这一天没有本机日记");else if(ids.size()==1)open(ids.get(0));else{String[] labels=new String[ids.size()];for(int i=0;i<labels.length;i++)labels[i]="日记 "+(i+1);new SettingsPage.Builder(activity).setTitle(day.toString()).setItems(labels,(d,w)->{try{open(ids.get(w));}catch(Exception e){notice("日记打开失败");}}).show();}}
            else if(type.equals("zq.j")||type.equals("zq.k"))refreshKeepingView();
            return abi.unit;
            });
            share=abi.capability("du.a",abi.make("br.b0",(Object)null),(m,a)->{Toast.makeText(activity,"分享尚未接入；日记保留在本机",Toast.LENGTH_SHORT).show();return abi.unit;});
        }else abi.method("kz.t1","m","java.lang.Object").invoke(checkpoint,next);
        opened=openedId==null?null:entries.get(openedId);
        if(opened==null)openedId=null;
        update();
    }
    private Object diaryMood(String source)throws Exception{
        String key=source.trim().toLowerCase(Locale.ROOT);
        switch(key){
            case "happy":key="wow";break;
            case "sad":key="cry";break;
            case "love":case "shy":case "wow":case "cry":case "rage":break;
            default:return null;
        }
        return abi.type("vq.c").getMethod("valueOf",String.class).invoke(null,key.toUpperCase(Locale.ROOT));
    }
    private static String teaser(JSONObject row){
        String title=row.optString("title").trim();
        String day=row.optString("day");
        // Earlier local daily jobs stored the calendar date as a prefix in the title.
        if(row.optString("id").startsWith("auto-diary-")&&!day.isEmpty()&&title.startsWith(day+" ")){
            title=title.substring(day.length()+1).trim();
        }
        return title.isEmpty()?null:title;
    }
    private void notice(String text){Toast.makeText(activity,text,Toast.LENGTH_SHORT).show();}
    private void open(String id)throws Exception{
        Object entry=entries.get(id);
        if(entry==null)return;
        openedId=id;
        opened=entry;
        try(PersonalStore store=new PersonalStore(activity)){store.markRead(role,id);}
        update();
    }
    private void manage()throws Exception{menu=false;update();PersonalDialogs.show(activity,role,new PersonalDialogs.Listener(){public void changed(){}public void status(String text){Toast.makeText(activity,text,Toast.LENGTH_SHORT).show();}});}
    public void compose(Object composer)throws Exception{screen.invoke(null,abi.value(state),pager,share,dispatch,onBack,composer,0);}
}
