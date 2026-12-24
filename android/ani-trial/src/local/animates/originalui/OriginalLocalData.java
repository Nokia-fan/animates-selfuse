package local.animates.originalui;
import android.app.*;import android.database.Cursor;import android.widget.*;import android.view.Gravity;import java.nio.charset.StandardCharsets;import java.time.*;import java.time.format.DateTimeFormatter;import local.animates.selfuse.*;
/** Role-local archive browsing and explicit self-use persona editing. */
public final class OriginalLocalData {
    private static String name(Activity a,String role){try{return OriginalCharacterData.name(a,role);}catch(Exception e){return role;}}
    private static void notice(Activity a,String t){Toast.makeText(a,t,Toast.LENGTH_LONG).show();}
    public static void persona(Activity a){String role=a.getSharedPreferences("selfuse_config",0).getString("character","Ani");
        LinearLayout form=new LinearLayout(a);form.setOrientation(LinearLayout.VERTICAL);form.setPadding(24,16,24,16);TextView help=new TextView(a);help.setText("下方是阿妮当前使用的角色设定，聊天时会发给你的模型。可以直接编辑，也可以恢复体验版设定。");form.addView(help);EditText input=new EditText(a);input.setContentDescription("persona-prompt");input.setMinLines(5);input.setGravity(Gravity.TOP);try(ChatStore s=new ChatStore(a)){String saved=s.persona(role);input.setText(saved.isEmpty()?AniDefaults.PERSONA:saved);}form.addView(input);ScrollView scroll=new ScrollView(a);scroll.addView(form);
        SettingsPage dialog=new SettingsPage.Builder(a).setTitle(name(a,role)+" · 角色设定").setView(scroll).setNeutralButton("恢复默认",null).setNegativeButton("取消",null).setPositiveButton("保存",null).create();dialog.setOnShowListener(d->{dialog.getButton(-3).setOnClickListener(v->input.setText(AniDefaults.PERSONA));dialog.getButton(-1).setOnClickListener(v->{String text=input.getText().toString();if(text.getBytes(StandardCharsets.UTF_8).length>16000){input.setError("提示词不能超过16000 UTF-8字节");return;}try(ChatStore s=new ChatStore(a)){s.persona(role,text.equals(AniDefaults.PERSONA)?"":text);notice(a,"已保存，下次聊天使用");dialog.dismiss();}catch(Exception e){notice(a,"本机设定保存失败");}});});dialog.show();
    }
    public static void history(Activity a){history(a,a.getSharedPreferences("selfuse_config",0).getString("character","Ani"),Long.MAX_VALUE);}
    private static void history(Activity a,String role,long before){
        LinearLayout form=new LinearLayout(a);form.setOrientation(LinearLayout.VERTICAL);form.setPadding(24,16,24,16);long oldest=before;int shown=0,total=0;
        try(ChatStore store=new ChatStore(a)){total=store.count(role);try(Cursor c=store.getReadableDatabase().rawQuery("SELECT id,role,substr(content,1,2000),length(content),incomplete,created_ms FROM messages WHERE character=? AND id<? ORDER BY id DESC LIMIT 20",new String[]{role,String.valueOf(before)})){
            while(c.moveToNext()){long id=c.getLong(0);oldest=id;shown++;String name=c.getString(1).equals("user")?"我":name(a,role);String date=Instant.ofEpochMilli(c.getLong(5)).atOffset(PersonalStore.ZONE).format(DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm"));TextView row=new TextView(a);row.setText(name+" · "+date+(c.getInt(4)!=0?" · 未完成":"")+"\n"+c.getString(2)+(c.getInt(3)>2000?"\n（长消息，点击查看完整内容）":""));row.setTextIsSelectable(true);row.setPadding(0,12,0,16);form.addView(row);
                if(c.getInt(3)>2000){Button full=new Button(a);full.setText("查看完整内容");full.setOnClickListener(v->full(a,role,id));form.addView(full);}
            }
        }}catch(Exception e){notice(a,"本机聊天记录读取失败");return;}
        if(shown==0){TextView empty=new TextView(a);empty.setText("没有更早的本机聊天记录");form.addView(empty);}
        final long next=oldest;ScrollView scroll=new ScrollView(a);scroll.addView(form);SettingsPage.Builder builder=new SettingsPage.Builder(a).setTitle(name(a,role)+" · 本机聊天记录（共"+total+"条）").setView(scroll).setNegativeButton("关闭",null).setPositiveButton("最新记录",(d,w)->history(a,role,Long.MAX_VALUE));if(shown==20)builder.setNeutralButton("更早记录",(d,w)->history(a,role,next));builder.show();
    }
    private static void full(Activity a,String role,long id){try(ChatStore store=new ChatStore(a);Cursor c=store.getReadableDatabase().rawQuery("SELECT content FROM messages WHERE character=? AND id=?",new String[]{role,String.valueOf(id)})){if(!c.moveToFirst())return;TextView text=new TextView(a);text.setText(c.getString(0));text.setTextIsSelectable(true);text.setPadding(24,16,24,16);ScrollView scroll=new ScrollView(a);scroll.addView(text);new SettingsPage.Builder(a).setTitle("完整消息 · 仅本机查看").setView(scroll).setPositiveButton("关闭",null).show();}catch(Exception e){notice(a,"消息读取失败");}}
}
