package local.animates.selfuse;

import android.content.ContentValues;
import android.content.Context;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.database.sqlite.SQLiteOpenHelper;
import java.util.ArrayList;
import org.json.*;

/** Local complete archive. Model context limits never delete archived messages. */
public final class ChatStore extends SQLiteOpenHelper {
    private final Context context;
    private static final Object SCHEMA_BACKUP=new Object();
    public ChatStore(Context c){super(c.getApplicationContext(),"selfuse_chat.db",null,2);context=c.getApplicationContext();}
    @Override public void onConfigure(SQLiteDatabase d){if(d.getVersion()==1)synchronized(SCHEMA_BACKUP){java.io.File dir=new java.io.File(context.getFilesDir(),"schema-backups/v1");java.io.File source=new java.io.File(d.getPath()),copy=new java.io.File(dir,"selfuse_chat.db"),complete=new java.io.File(dir,"complete");if(!complete.exists())try{if(d.isWriteAheadLoggingEnabled())try(Cursor c=d.rawQuery("PRAGMA wal_checkpoint(FULL)",null)){while(c.moveToNext()){if(c.getInt(0)!=0)throw new java.io.IOException("Busy checkpoint");}}if(!dir.isDirectory()&&!dir.mkdirs())throw new java.io.IOException();java.nio.file.Files.copy(source.toPath(),copy.toPath(),java.nio.file.StandardCopyOption.REPLACE_EXISTING);for(String suffix:new String[]{"-wal","-shm","-journal"}){java.io.File side=new java.io.File(source.getPath()+suffix);if(side.isFile())java.nio.file.Files.copy(side.toPath(),new java.io.File(dir,source.getName()+suffix).toPath(),java.nio.file.StandardCopyOption.REPLACE_EXISTING);}try(java.io.FileOutputStream marker=new java.io.FileOutputStream(complete)){marker.write("schema1 private backup".getBytes(java.nio.charset.StandardCharsets.UTF_8));marker.getFD().sync();}}catch(Exception e){throw new android.database.sqlite.SQLiteException("升级前本机备份失败，原数据未主动删除",e);}}}
    @Override public void onCreate(SQLiteDatabase d){
        d.execSQL("CREATE TABLE messages(id INTEGER PRIMARY KEY AUTOINCREMENT,character TEXT NOT NULL,pair_id TEXT NOT NULL,role TEXT NOT NULL,content TEXT NOT NULL,incomplete INTEGER NOT NULL DEFAULT 0,finish_reason TEXT NOT NULL DEFAULT '',created_ms INTEGER NOT NULL,UNIQUE(character,pair_id,role))");
        d.execSQL("CREATE INDEX messages_character ON messages(character,id)");
        d.execSQL("CREATE TABLE meta(key TEXT PRIMARY KEY,value TEXT NOT NULL)");
        d.execSQL("CREATE TABLE scratch(character TEXT PRIMARY KEY,draft TEXT NOT NULL DEFAULT '',question TEXT NOT NULL DEFAULT '',answer TEXT NOT NULL DEFAULT '',reason TEXT NOT NULL DEFAULT '',pair_id TEXT NOT NULL DEFAULT '')");
        d.execSQL("CREATE TABLE personas(character TEXT PRIMARY KEY,prompt TEXT NOT NULL)");
        PersonalStore.createSchema(d);
    }
    @Override public void onUpgrade(SQLiteDatabase d,int oldVersion,int newVersion){if(oldVersion==1&&newVersion==2){PersonalStore.createSchema(d);return;}throw new IllegalStateException("不支持的本机档案版本，请保留数据");}
    public synchronized void migrate(String character)throws Exception {
        SQLiteDatabase d=getWritableDatabase();String key="legacy_"+character;
        try(Cursor c=d.rawQuery("SELECT value FROM meta WHERE key=?",new String[]{key})){if(c.moveToFirst())return;}
        JSONArray old=new JSONArray(context.getSharedPreferences("selfuse_chat",0).getString(character,"[]"));
        if(old.length()%2!=0)throw new Exception("旧历史轮次不完整，原文件保持不变");
        d.beginTransaction();try{
            for(int i=0;i<old.length();i++){
                JSONObject m=old.getJSONObject(i);String role=m.getString("role");if(!role.equals(i%2==0?"user":"assistant"))throw new Exception("旧历史顺序异常，原文件保持不变");
                insert(d,character,"legacy_"+i/2,role,m.getString("content"),m.optBoolean("incomplete"),m.optString("finish_reason"));
            }
            d.execSQL("INSERT INTO meta(key,value) VALUES(?,?)",new Object[]{key,"1"});d.setTransactionSuccessful();
        }finally{d.endTransaction();}
    }
    private void insert(SQLiteDatabase d,String character,String pair,String role,String text,boolean incomplete,String reason){
        ContentValues v=new ContentValues();v.put("character",character);v.put("pair_id",pair);v.put("role",role);v.put("content",text);v.put("incomplete",incomplete?1:0);v.put("finish_reason",reason);v.put("created_ms",System.currentTimeMillis());d.insertOrThrow("messages",null,v);
    }
    public synchronized void append(String character,String pair,String question,String answer,boolean incomplete,String reason){
        append(character,pair,question,answer,incomplete,reason,false);
    }
    public synchronized void append(String character,String pair,String question,String answer,boolean incomplete,String reason,boolean memoryRequest){
        SQLiteDatabase d=getWritableDatabase();d.beginTransaction();try{
            int found;try(Cursor c=d.rawQuery("SELECT count(*) FROM messages WHERE character=? AND pair_id=?",new String[]{character,pair})){c.moveToFirst();found=c.getInt(0);}
            if(found==0){insert(d,character,pair,"user",question,false,"");insert(d,character,pair,"assistant",answer,incomplete,reason);}
            else if(found!=2)throw new IllegalStateException("本机消息轮次不完整，未覆盖");
            if(memoryRequest&&!incomplete){try(Cursor c=d.rawQuery("SELECT id FROM messages WHERE character=? AND pair_id=? AND role='assistant'",new String[]{character,pair})){if(!c.moveToFirst())throw new IllegalStateException("无法确认归档轮次，未排队");d.execSQL("INSERT INTO personal_requests(character,target) VALUES(?,?) ON CONFLICT(character) DO UPDATE SET target=max(target,excluded.target)",new Object[]{character,c.getLong(0)});}}
            scratchRow(d,character);ContentValues clear=new ContentValues();for(String key:new String[]{"draft","question","answer","reason","pair_id"})clear.put(key,"");d.update("scratch",clear,"character=?",new String[]{character});d.setTransactionSuccessful();
        }finally{d.endTransaction();}
    }
    public synchronized ArrayList<JSONObject> recent(String character,int limit)throws Exception {
        migrate(character);ArrayList<JSONObject> rows=new ArrayList<>();
        try(Cursor c=getReadableDatabase().rawQuery("SELECT role,content,incomplete,finish_reason,pair_id FROM (SELECT * FROM messages WHERE character=? ORDER BY id DESC LIMIT ?) ORDER BY id",new String[]{character,String.valueOf(limit)})){
            while(c.moveToNext())rows.add(new JSONObject().put("role",c.getString(0)).put("content",c.getString(1)).put("incomplete",c.getInt(2)!=0).put("finish_reason",c.getString(3)).put("client_id",c.getString(4)));
        }return rows;
    }
    public synchronized int count(String character){try(Cursor c=getReadableDatabase().rawQuery("SELECT count(*) FROM messages WHERE character=?",new String[]{character})){c.moveToFirst();return c.getInt(0);}}
    public synchronized void clear(String character){SQLiteDatabase d=getWritableDatabase();d.beginTransaction();try{d.delete("messages","character=?",new String[]{character});d.delete("scratch","character=?",new String[]{character});for(String table:new String[]{"personal_summary","personal_progress","personal_requests","personal_jobs"})d.delete(table,"character=?",new String[]{character});d.setTransactionSuccessful();}finally{d.endTransaction();}context.getSharedPreferences("selfuse_chat",0).edit().remove(character).commit();}
    private void scratchRow(SQLiteDatabase d,String character){ContentValues v=new ContentValues();v.put("character",character);d.insertWithOnConflict("scratch",null,v,SQLiteDatabase.CONFLICT_IGNORE);}
    public synchronized String draft(String character){try(Cursor c=getReadableDatabase().rawQuery("SELECT draft FROM scratch WHERE character=?",new String[]{character})){return c.moveToFirst()?c.getString(0):"";}}
    public synchronized void draft(String character,String text){SQLiteDatabase d=getWritableDatabase();scratchRow(d,character);ContentValues v=new ContentValues();v.put("draft",text);d.update("scratch",v,"character=?",new String[]{character});}
    public synchronized void pending(String character,String pair,String question,String answer,String reason){SQLiteDatabase d=getWritableDatabase();scratchRow(d,character);ContentValues v=new ContentValues();v.put("pair_id",pair);v.put("question",question);v.put("answer",answer);v.put("reason",reason);v.put("draft",question);d.update("scratch",v,"character=?",new String[]{character});}
    public synchronized JSONObject pending(String character)throws Exception {try(Cursor c=getReadableDatabase().rawQuery("SELECT pair_id,question,answer,reason FROM scratch WHERE character=?",new String[]{character})){return c.moveToFirst()?new JSONObject().put("id",c.getString(0)).put("question",c.getString(1)).put("answer",c.getString(2)).put("reason",c.getString(3)):new JSONObject();}}
    public synchronized void discardPending(String character){SQLiteDatabase d=getWritableDatabase();scratchRow(d,character);ContentValues v=new ContentValues();for(String key:new String[]{"pair_id","question","answer","reason"})v.put(key,"");d.update("scratch",v,"character=?",new String[]{character});}
    public synchronized String persona(String character){try(Cursor c=getReadableDatabase().rawQuery("SELECT prompt FROM personas WHERE character=?",new String[]{character})){return c.moveToFirst()?c.getString(0):"";}}
    public synchronized void persona(String character,String prompt){SQLiteDatabase d=getWritableDatabase();if(prompt.trim().isEmpty()){d.delete("personas","character=?",new String[]{character});return;}ContentValues v=new ContentValues();v.put("character",character);v.put("prompt",prompt);d.insertWithOnConflict("personas",null,v,SQLiteDatabase.CONFLICT_REPLACE);}
}
