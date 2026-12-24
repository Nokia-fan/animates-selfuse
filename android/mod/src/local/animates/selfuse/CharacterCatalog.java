package local.animates.selfuse;

import android.content.Context;
import java.io.IOException;
import java.util.HashSet;
import java.util.Locale;
import java.util.Set;

/** Local scene inventory only. Downloaded characters need a separate verified registry. */
public final class CharacterCatalog {
    public static final String[] IDS={"Yuki","Nixie","Bot","Raccoon","Jareth","Ani","Mika","Valentine"};
    private static Set<String> bundled;
    public static synchronized boolean available(Context context,String id){
        if(bundled==null){
            bundled=new HashSet<>();
            try{
                String[] files=context.getAssets().list("aa/Android");
                if(files!=null)for(String role:IDS)for(String file:files){
                    String name=file.toLowerCase(Locale.ROOT);
                    if(name.startsWith(role.toLowerCase(Locale.ROOT)+"_scenes_")&&name.endsWith(".bundle")){bundled.add(role);break;}
                }
            }catch(IOException e){android.util.Log.e("SelfUseNative","Local scene inventory unavailable");}
        }
        return bundled.contains(id);
    }
    public static String firstAvailable(Context context){for(String id:IDS)if(available(context,id))return id;return IDS[0];}
    public static String[] labels(Context context){String[] labels=new String[IDS.length];for(int i=0;i<IDS.length;i++)labels[i]=available(context,IDS[i])?IDS[i]:IDS[i]+" · 本地资源未安装";return labels;}
}
