package local.animates.selfuse;

import android.content.*;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.*;
import java.util.*;
import org.json.*;

/** Local personal data and durable jobs, ported from desktop local_store/conversation_archive. */
public final class PersonalStore implements AutoCloseable {
    public static final ZoneOffset ZONE=ZoneOffset.ofHours(8);
    public static final String MEMORY_PROMPT="只提炼用户明确陈述且对今后有用的事实、偏好和约定。区分说话者；推测、角色虚构、模型说法不是用户事实。没有可靠信息时返回空列表。";
    public static final String DIARY_PROMPT="用当前角色第一人称写一篇简短日记，记录对话中的真实事件与感受；不编造共同经历。";
    private final ChatStore archive;private final Context context;
    public PersonalStore(Context c){context=c.getApplicationContext();archive=new ChatStore(context);}
    private SQLiteDatabase db(){return archive.getWritableDatabase();}
    public static void createSchema(SQLiteDatabase d){
        d.execSQL("CREATE TABLE IF NOT EXISTS personal_entries(id TEXT PRIMARY KEY,character TEXT NOT NULL,kind TEXT NOT NULL,title TEXT NOT NULL,body TEXT NOT NULL,mood TEXT NOT NULL DEFAULT 'love',send_to_api INTEGER NOT NULL DEFAULT 0,revision INTEGER NOT NULL DEFAULT 1,deleted INTEGER NOT NULL DEFAULT 0,day TEXT NOT NULL DEFAULT '',read_ms INTEGER NOT NULL DEFAULT 0,created_ms INTEGER NOT NULL,updated_ms INTEGER NOT NULL)");
        d.execSQL("CREATE INDEX IF NOT EXISTS personal_entries_role ON personal_entries(character,kind,updated_ms)");
        d.execSQL("CREATE TABLE IF NOT EXISTS personal_revisions(entry_id TEXT NOT NULL,revision INTEGER NOT NULL,snapshot TEXT NOT NULL,created_ms INTEGER NOT NULL,PRIMARY KEY(entry_id,revision))");
        d.execSQL("CREATE TABLE IF NOT EXISTS personal_summary(character TEXT PRIMARY KEY,upto INTEGER NOT NULL,body TEXT NOT NULL,revision INTEGER NOT NULL DEFAULT 1,approved_digest TEXT NOT NULL DEFAULT '')");
        d.execSQL("CREATE TABLE IF NOT EXISTS personal_progress(character TEXT NOT NULL,kind TEXT NOT NULL,upto INTEGER NOT NULL,PRIMARY KEY(character,kind))");
        d.execSQL("CREATE TABLE IF NOT EXISTS personal_requests(character TEXT PRIMARY KEY,target INTEGER NOT NULL)");
        d.execSQL("CREATE TABLE IF NOT EXISTS personal_jobs(id TEXT PRIMARY KEY,character TEXT NOT NULL,kind TEXT NOT NULL,upto INTEGER NOT NULL,day TEXT NOT NULL,payload TEXT NOT NULL,state TEXT NOT NULL DEFAULT 'pending',attempts INTEGER NOT NULL DEFAULT 0,due_ms INTEGER NOT NULL,error TEXT NOT NULL DEFAULT '')");
        d.execSQL("CREATE TABLE IF NOT EXISTS personal_prompts(character TEXT NOT NULL,kind TEXT NOT NULL,body TEXT NOT NULL,PRIMARY KEY(character,kind))");
    }
    public static String digest(String text){try{byte[] b=MessageDigest.getInstance("SHA-256").digest(text.getBytes(StandardCharsets.UTF_8));StringBuilder out=new StringBuilder();for(byte x:b)out.append(String.format(java.util.Locale.ROOT,"%02x",x&255));return out.toString();}catch(Exception e){throw new IllegalStateException(e);}}
    public static String day(long millis){return Instant.ofEpochMilli(millis).atOffset(ZONE).toLocalDate().toString();}
    private static JSONObject row(Cursor c)throws Exception{JSONObject o=new JSONObject();for(int i=0;i<c.getColumnCount();i++)if(c.getType(i)==Cursor.FIELD_TYPE_INTEGER)o.put(c.getColumnName(i),c.getLong(i));else o.put(c.getColumnName(i),c.isNull(i)?JSONObject.NULL:c.getString(i));return o;}
    private JSONObject one(String sql,String...args)throws Exception{try(Cursor c=db().rawQuery(sql,args)){return c.moveToFirst()?row(c):null;}}
    public JSONArray entries(String role,String kind)throws Exception{if(!kind.equals("memory")&&!kind.equals("diary"))throw new Exception("未知条目类别");JSONArray a=new JSONArray();try(Cursor c=db().rawQuery("SELECT * FROM personal_entries WHERE character=? AND kind=? AND deleted=0 ORDER BY updated_ms DESC",new String[]{role,kind})){while(c.moveToNext())a.put(row(c));}return a;}
    private static void text(String title,String body)throws Exception{if(title.trim().isEmpty()||title.length()>200||body.trim().isEmpty()||body.length()>200000)throw new Exception("标题须1–200字符，正文须1–200000字符");}
    private void revision(SQLiteDatabase d,JSONObject old)throws Exception{d.execSQL("INSERT OR IGNORE INTO personal_revisions(entry_id,revision,snapshot,created_ms) VALUES(?,?,?,?)",new Object[]{old.getString("id"),old.getLong("revision"),old.toString(),System.currentTimeMillis()});}
    public synchronized String save(String role,String kind,String id,String title,String body,String mood,boolean approved)throws Exception{
        return save(role,kind,id,title,body,mood,approved,-1);
    }
    public synchronized String save(String role,String kind,String id,String title,String body,String mood,boolean approved,long expectedRevision)throws Exception{
        if(!kind.equals("memory")&&!kind.equals("diary"))throw new Exception("未知条目类别");text(title,body);if(!Arrays.asList("love","shy","wow","cry","rage").contains(mood))throw new Exception("情绪枚举无效");SQLiteDatabase d=db();d.beginTransaction();try{
            JSONObject old=id==null?null:one("SELECT * FROM personal_entries WHERE id=? AND character=? AND kind=? AND deleted=0",id,role,kind);if(id!=null&&old==null)throw new Exception("条目不存在或不属于当前角色");long now=System.currentTimeMillis();if(old==null){id=UUID.randomUUID().toString();d.execSQL("INSERT INTO personal_entries(id,character,kind,title,body,mood,send_to_api,created_ms,updated_ms) VALUES(?,?,?,?,?,?,?,?,?)",new Object[]{id,role,kind,title,body,mood,0,now,now});}
            else{if(expectedRevision>=0&&old.getLong("revision")!=expectedRevision)throw new Exception("条目已被更新，请重新打开后编辑/批准，未覆盖新内容");boolean changed=!title.equals(old.getString("title"))||!body.equals(old.getString("body"))||!mood.equals(old.getString("mood"));revision(d,old);d.execSQL("UPDATE personal_entries SET title=?,body=?,mood=?,send_to_api=?,revision=revision+1,updated_ms=? WHERE id=?",new Object[]{title,body,mood,changed?0:(approved?1:0),now,id});}if(old==null&&kind.equals("diary"))d.execSQL("UPDATE personal_entries SET read_ms=? WHERE id=?",new Object[]{now,id});d.setTransactionSuccessful();return id;
        }finally{d.endTransaction();}
    }
    public synchronized void delete(String role,String id)throws Exception{SQLiteDatabase d=db();d.beginTransaction();try{JSONObject old=one("SELECT * FROM personal_entries WHERE id=? AND character=? AND deleted=0",id,role);if(old==null)throw new Exception("当前角色没有该条目");revision(d,old);d.execSQL("UPDATE personal_entries SET deleted=1,send_to_api=0,revision=revision+1,updated_ms=? WHERE id=?",new Object[]{System.currentTimeMillis(),id});d.setTransactionSuccessful();}finally{d.endTransaction();}}
    public JSONObject summary(String role)throws Exception{JSONObject s=one("SELECT * FROM personal_summary WHERE character=?",role);if(s==null)return new JSONObject().put("body","").put("digest","").put("approved",false);String hash=digest(s.getLong("upto")+"\n"+s.getString("body"));s.put("digest",hash).put("approved",hash.equals(s.getString("approved_digest")));return s;}
    public synchronized void approveSummary(String role,String hash,boolean approved)throws Exception{SQLiteDatabase d=db();d.beginTransaction();try{JSONObject s=summary(role);if(hash.isEmpty()||!hash.equals(s.getString("digest")))throw new Exception("摘要版本已经变化，请重新预览再批准");d.execSQL("UPDATE personal_summary SET approved_digest=? WHERE character=?",new Object[]{approved?hash:"",role});d.setTransactionSuccessful();}finally{d.endTransaction();}}
    public String shared(String role)throws Exception{if(!PersonalPolicy.load(context).share)return "";JSONObject data=new JSONObject();JSONArray a=new JSONArray();for(String kind:new String[]{"memory","diary"}){JSONArray all=entries(role,kind);for(int i=0;i<all.length();i++){JSONObject e=all.getJSONObject(i);if(e.getInt("send_to_api")==1)a.put(new JSONObject().put("kind",kind).put("title",e.getString("title")).put("body",e.getString("body")));}}if(a.length()>0)data.put("entries",a);JSONObject s=summary(role);if(s.getBoolean("approved"))data.put("summary",s.getString("body"));String result=data.length()==0?"":data.toString();if(result.getBytes(StandardCharsets.UTF_8).length>200000)throw new Exception("已许可本机资料超过200000 UTF-8字节，请减少引用；未自动压缩或调用摘要模型");return result;}
    public String prompt(String role,String kind)throws Exception{JSONObject p=one("SELECT body FROM personal_prompts WHERE character=? AND kind=?",role,kind);return p==null?(kind.equals("memory")?MEMORY_PROMPT:DIARY_PROMPT):p.getString("body");}
    public synchronized void prompt(String role,String kind,String body)throws Exception{if(!kind.equals("memory")&&!kind.equals("diary")||body.trim().isEmpty()||body.getBytes(StandardCharsets.UTF_8).length>16000)throw new Exception("整理提示词类别或长度无效");db().execSQL("INSERT INTO personal_prompts(character,kind,body) VALUES(?,?,?) ON CONFLICT(character,kind) DO UPDATE SET body=excluded.body",new Object[]{role,kind,body});}
    public synchronized long lastTurn(String role){try(Cursor c=db().rawQuery("SELECT coalesce(max(id),0) FROM messages WHERE character=? AND role='assistant' AND incomplete=0",new String[]{role})){c.moveToFirst();return c.getLong(0);}}
    public synchronized void requestMemory(String role,long target){if(target<=0)return;db().execSQL("INSERT INTO personal_requests(character,target) VALUES(?,?) ON CONFLICT(character) DO UPDATE SET target=max(target,excluded.target)",new Object[]{role,target});}
    private long progress(String role,String kind)throws Exception{JSONObject p=one("SELECT upto FROM personal_progress WHERE character=? AND kind=?",role,kind);return p==null?0:p.getLong("upto");}
    public synchronized void recover(){db().execSQL("UPDATE personal_jobs SET state=CASE WHEN attempts>=3 THEN 'failed' ELSE 'pending' END,error='上次进程结束，任务尚未完成' WHERE state='running'");}
    public synchronized void plan(PersonalPolicy policy,long now)throws Exception{
        SQLiteDatabase d=db();d.beginTransaction();try{
            ArrayList<String> roles=new ArrayList<>();try(Cursor c=d.rawQuery("SELECT DISTINCT character FROM messages",null)){while(c.moveToNext())roles.add(c.getString(0));}
            OffsetDateTime local=Instant.ofEpochMilli(now).atOffset(ZONE);long today=local.toLocalDate().atStartOfDay().toInstant(ZONE).toEpochMilli();
            for(String kind:new String[]{"memory","diary"}){
                if(!(kind.equals("memory")?policy.memory:policy.diary))continue;
                for(String role:roles){
                    if(one("SELECT id FROM personal_jobs WHERE character=? AND kind=? AND state IN ('pending','running','failed') LIMIT 1",role,kind)!=null)continue;long start=progress(role,kind),target=Long.MAX_VALUE;
                    if(kind.equals("memory")){JSONObject requested=one("SELECT target FROM personal_requests WHERE character=?",role);if(requested==null||requested.getLong("target")<=start)continue;target=requested.getLong("target");}
                    long cutoff=local.getHour()*60+local.getMinute()<policy.hour*60+policy.minute?local.toLocalDate().minusDays(1).atStartOfDay().toInstant(ZONE).toEpochMilli():today;
                    String extra=kind.equals("diary")?" AND substr(a.pair_id,1,7)!='legacy_'":"";
                    JSONArray turns=new JSONArray();int size=0;long upto=0;String date="";
                    try(Cursor c=d.rawQuery("SELECT a.id,a.pair_id,a.created_ms,u.content AS question,a.content AS answer FROM messages a JOIN messages u ON u.character=a.character AND u.pair_id=a.pair_id AND u.role='user' WHERE a.character=? AND a.role='assistant' AND a.incomplete=0 AND a.id>? AND a.id<=?"+extra+" ORDER BY a.id LIMIT 12",new String[]{role,Long.toString(start),Long.toString(target)})){
                        while(c.moveToNext()){long stamp=c.getLong(2);if(kind.equals("diary")&&stamp>=cutoff)break;String rowDay=day(stamp);if(kind.equals("diary")&&turns.length()>0&&!rowDay.equals(date))break;String question=c.getString(3),answer=c.getString(4);int n=(question+answer).getBytes(StandardCharsets.UTF_8).length;if(turns.length()>0&&size+n>10000)break;date=rowDay;size+=n;upto=c.getLong(0);turns.put(new JSONObject().put("user",question).put("assistant",answer).put("date",c.getString(1).startsWith("legacy_")?"unknown_import_date":rowDay));}
                    }
                    if(turns.length()==0)continue;JSONObject payload=new JSONObject().put("turns",turns);if(kind.equals("memory"))payload.put("previous_summary",summary(role).getString("body"));
                    String id=digest(role+"\n"+kind+"\n"+upto);d.execSQL("INSERT OR IGNORE INTO personal_jobs(id,character,kind,upto,day,payload,due_ms) VALUES(?,?,?,?,?,?,?)",new Object[]{id,role,kind,upto,date,payload.toString(),now});
                }
            }d.setTransactionSuccessful();
        }finally{d.endTransaction();}
    }
    public synchronized JSONObject claim(PersonalPolicy p,long now)throws Exception{
        SQLiteDatabase d=db();d.beginTransaction();try{JSONObject selected=null;try(Cursor c=d.rawQuery("SELECT * FROM personal_jobs WHERE state='pending' AND due_ms<=? ORDER BY due_ms,id",new String[]{Long.toString(now)})){while(c.moveToNext()){JSONObject row=row(c);if(row.getString("kind").equals("memory")?p.memory:p.diary){selected=row;break;}}}
            if(selected!=null){if(selected.getInt("attempts")>=3){d.execSQL("UPDATE personal_jobs SET state='failed',error='已达到三次上限，请手动重试' WHERE id=?",new Object[]{selected.getString("id")});selected=null;}else{d.execSQL("UPDATE personal_jobs SET state='running',attempts=attempts+1 WHERE id=?",new Object[]{selected.getString("id")});selected.put("attempts",selected.getInt("attempts")+1);}}d.setTransactionSuccessful();return selected;
        }finally{d.endTransaction();}
    }
    public static JSONObject validate(String kind,String source)throws Exception{
        String text=source.trim();if(text.startsWith("```")){String[] lines=text.split("\n",-1);if(lines.length<3||!(lines[0].trim().equals("```")||lines[0].trim().equalsIgnoreCase("```json"))||!lines[lines.length-1].trim().equals("```"))throw new Exception("整理结果不是完整JSON");text=String.join("\n",Arrays.copyOfRange(lines,1,lines.length-1));}if(text.length()>50000)throw new Exception("整理结果过长");int depth=0;boolean quoted=false,escaped=false;for(int i=0;i<text.length();i++){char ch=text.charAt(i);if(quoted){if(escaped)escaped=false;else if(ch=='\\')escaped=true;else if(ch=='\"')quoted=false;}else if(ch=='\"')quoted=true;else if(ch=='{'||ch=='['){if(++depth>32)throw new Exception("任务JSON嵌套过深");}else if(ch=='}'||ch==']')depth--;}JSONTokener tokens=new JSONTokener(text);Object decoded=tokens.nextValue();if(!(decoded instanceof JSONObject)||tokens.nextClean()!=0)throw new Exception("任务JSON包含非对象或额外内容");JSONObject result=(JSONObject)decoded;
        if(kind.equals("memory")){Object summary=result.opt("summary");if(!(summary instanceof String)||((String)summary).length()>2000)throw new Exception("记忆摘要结构无效");JSONArray memories=result.getJSONArray("memories");if(memories.length()>8)throw new Exception("记忆条目超过8条");if(((String)summary).trim().isEmpty()&&memories.length()>0)throw new Exception("非空记忆须有滚动摘要，未覆盖已有摘要");for(int i=0;i<memories.length();i++)validateEntry(memories.getJSONObject(i),false);}
        else if(kind.equals("diary"))validateEntry(result.getJSONObject("diary"),true);else throw new Exception("未知整理类别");return result;
    }
    private static void validateEntry(JSONObject item,boolean diary)throws Exception{if(!(item.opt("title") instanceof String)||!(item.opt("body") instanceof String))throw new Exception("整理条目不是文本");String title=item.getString("title"),body=item.getString("body");if(title.trim().isEmpty()||title.length()>200||body.trim().isEmpty()||body.length()>12000)throw new Exception("整理条目长度无效");if(diary&&!Arrays.asList("love","shy","wow","cry","rage").contains(item.optString("mood","love")))throw new Exception("日记情绪枚举无效");}
    public synchronized void commit(JSONObject job,JSONObject result)throws Exception{
        SQLiteDatabase d=db();d.beginTransaction();try{String id=job.getString("id"),role=job.getString("character"),kind=job.getString("kind");JSONObject live=one("SELECT state FROM personal_jobs WHERE id=?",id);if(live==null||!live.getString("state").equals("running"))throw new Exception("任务状态已变化，未提交");long now=System.currentTimeMillis();String state="done",notice="";
            if(kind.equals("memory")){
                JSONArray memories=result.getJSONArray("memories");for(int i=0;i<memories.length();i++){JSONObject item=memories.getJSONObject(i);if(one("SELECT id FROM personal_entries WHERE character=? AND kind='memory' AND deleted=0 AND trim(body)=?",role,item.getString("body").trim())==null)d.execSQL("INSERT INTO personal_entries(id,character,kind,title,body,created_ms,updated_ms) VALUES(?,?,'memory',?,?,?,?)",new Object[]{UUID.randomUUID().toString(),role,item.getString("title"),item.getString("body"),now,now});}
                String summaryBody=result.getString("summary");if(summaryBody.trim().isEmpty()){summaryBody=summary(role).getString("body");notice="没有新增可靠资料，保留已有摘要，未编造记忆";}
                d.execSQL("INSERT INTO personal_summary(character,upto,body) VALUES(?,?,?) ON CONFLICT(character) DO UPDATE SET upto=excluded.upto,body=excluded.body,revision=revision+1,approved_digest=''",new Object[]{role,job.getLong("upto"),summaryBody});
            }else{
                String date=job.getString("day"),entry="auto-diary-"+digest(role+"\n"+date);JSONObject old=one("SELECT * FROM personal_entries WHERE id=?",entry),item=result.getJSONObject("diary");
                if(old!=null&&old.getInt("deleted")==1){state="skipped";notice="用户已删除该日期日记，未自动重建";}
                else if(old!=null){String body=old.getString("body")+"\n\n"+item.getString("body");if(body.length()>200000)throw new Exception("本日日记超过本机长度上限，未裁剪旧正文");revision(d,old);d.execSQL("UPDATE personal_entries SET body=?,send_to_api=0,read_ms=0,revision=revision+1,updated_ms=? WHERE id=?",new Object[]{body,now,entry});}
                else d.execSQL("INSERT INTO personal_entries(id,character,kind,title,body,mood,day,created_ms,updated_ms) VALUES(?,?,'diary',?,?,?,?,?,?)",new Object[]{entry,role,(date+" "+item.getString("title")).substring(0,Math.min(200,date.length()+1+item.getString("title").length())),item.getString("body"),item.optString("mood","love"),date,now,now});
            }
            d.execSQL("INSERT INTO personal_progress(character,kind,upto) VALUES(?,?,?) ON CONFLICT(character,kind) DO UPDATE SET upto=excluded.upto",new Object[]{role,kind,job.getLong("upto")});d.execSQL("UPDATE personal_jobs SET state=?,error=? WHERE id=?",new Object[]{state,notice,id});d.setTransactionSuccessful();
        }finally{d.endTransaction();}
    }
    public synchronized void fail(JSONObject job,String reason,boolean cancelled)throws Exception{int attempts=job.getInt("attempts");String state=attempts>=3?"failed":"pending";db().execSQL("UPDATE personal_jobs SET state=?,due_ms=?,error=? WHERE id=? AND state='running'",new Object[]{state,System.currentTimeMillis()+60000L*attempts,(cancelled?"已取消/等待恢复：":"整理未完成：")+reason,job.getString("id")});}
    public synchronized void retry(String role){db().execSQL("UPDATE personal_jobs SET state='pending',attempts=0,due_ms=?,error='' WHERE character=? AND state='failed'",new Object[]{System.currentTimeMillis(),role});}
    public JSONArray jobs(String role)throws Exception{JSONArray a=new JSONArray();try(Cursor c=db().rawQuery("SELECT id,kind,state,attempts,due_ms,error,day,upto FROM personal_jobs WHERE character=? ORDER BY due_ms DESC LIMIT 30",new String[]{role})){while(c.moveToNext())a.put(row(c));}return a;}
    public void markRead(String role,String id){db().execSQL("UPDATE personal_entries SET read_ms=? WHERE character=? AND id=? AND kind='diary' AND deleted=0",new Object[]{System.currentTimeMillis(),role,id});}
    @Override public void close(){archive.close();}
}
