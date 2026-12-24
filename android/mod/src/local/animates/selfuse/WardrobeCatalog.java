package local.animates.selfuse;

import android.content.Context;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import org.json.*;

/** Android resource inventory, not account entitlements. Defaults reload the original scene. */
public final class WardrobeCatalog {
    public static final class Item {
        public final String id,label;public final boolean available,isDefault;
        Item(JSONObject o){id=o.optString("id");label=o.optString("label");available=o.optBoolean("available");isDefault=o.optBoolean("default");}
        public String toString(){return label+(available?"":" · 本地资源未安装");}
    }
    private static JSONObject catalog;
    private static synchronized JSONObject catalog(Context c)throws Exception {
        if(catalog==null){try(InputStream in=c.getAssets().open("selfuse/wardrobe.json")){ByteArrayOutputStream out=new ByteArrayOutputStream();byte[] b=new byte[4096];int n;while((n=in.read(b))!=-1)out.write(b,0,n);catalog=new JSONObject(new String(out.toByteArray(),StandardCharsets.UTF_8)).getJSONObject("roles");}}
        return catalog;
    }
    public static Item[] items(Context c,String role,String kind)throws Exception {
        if(!kind.equals("cloth")&&!kind.equals("hair"))throw new IllegalArgumentException("未知外观类型");
        JSONArray a=catalog(c).getJSONObject(role).getJSONArray(kind);ArrayList<Item> result=new ArrayList<>();for(int i=0;i<a.length();i++)result.add(new Item(a.getJSONObject(i)));return result.toArray(new Item[0]);
    }
    public static String normalize(Context c,String role,String kind,String id)throws Exception {
        if(id.isEmpty())return "";
        for(Item item:items(c,role,kind))if(item.id.equals(id)){if(!item.available)throw new Exception("此外观本地资源未安装");return item.isDefault?"":id;}
        throw new Exception("此外观不属于当前角色");
    }
    public static JSONObject saved(Context c,String role)throws Exception {JSONObject o=new JSONObject(c.getSharedPreferences("selfuse_appearance",0).getString(role,"{}"));o.put("cloth",normalize(c,role,"cloth",o.optString("cloth")));o.put("hair",normalize(c,role,"hair",o.optString("hair")));return o;}
    public static void save(Context c,String role,String cloth,String hair)throws Exception {
        JSONObject o=new JSONObject().put("cloth",normalize(c,role,"cloth",cloth)).put("hair",normalize(c,role,"hair",hair));
        if(!c.getSharedPreferences("selfuse_appearance",0).edit().putString(role,o.toString()).commit())throw new Exception("穿戴成功，但本机外观保存失败");
    }
    public static void defaults(Context c,String role)throws Exception {if(!c.getSharedPreferences("selfuse_appearance",0).edit().remove(role).commit())throw new Exception("默认外观保存失败");}
}
