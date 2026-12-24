package local.animates.originalui;

import android.content.Context;
import org.json.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Local presentation metadata, with per-field provenance in the bundled catalog. */
public final class OriginalCharacterData {
    private static JSONObject catalog;
    public static synchronized JSONObject load(Context context)throws Exception{
        if(catalog!=null)return catalog;
        try(InputStream in=context.getAssets().open("selfuse/character-catalog.json");ByteArrayOutputStream out=new ByteArrayOutputStream()){
            byte[] b=new byte[8192];int n;while((n=in.read(b))!=-1){out.write(b,0,n);if(out.size()>131072)throw new IOException("Character catalog too large");}
            catalog=new JSONObject(out.toString(StandardCharsets.UTF_8.name()));return catalog;
        }catch(FileNotFoundException ignored){return new JSONObject().put("characters",new JSONArray());}
    }
    public static String name(Context context,String id)throws Exception{
        JSONArray rows=load(context).getJSONArray("characters");
        for(int i=0;i<rows.length();i++){JSONObject row=rows.getJSONObject(i);if(id.equals(row.getString("id")))return row.getString("name");}
        return id;
    }
    public static String avatar(Context context,String id)throws Exception{
        return artwork(context,id,"avatar");
    }
    public static String diaryPortrait(Context context,String id)throws Exception{
        return artwork(context,id,"diary_portrait");
    }
    private static String artwork(Context context,String id,String key)throws Exception{
        JSONArray rows=load(context).getJSONArray("characters");
        for(int i=0;i<rows.length();i++){JSONObject row=rows.getJSONObject(i);if(id.equals(row.getString("id")))return asset(row,key);}
        return null;
    }
    static String asset(JSONObject row,String key){String file=row.optString(key,"");return file.isEmpty()?null:"file:///android_asset/selfuse/"+file;}
}
