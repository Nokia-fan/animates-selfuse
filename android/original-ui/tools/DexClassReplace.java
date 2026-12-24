import java.io.File;
import java.util.*;
import org.jf.dexlib2.*;
import org.jf.dexlib2.iface.*;
import org.jf.dexlib2.writer.pool.DexPool;
import org.jf.dexlib2.writer.io.FileDataStore;

/** Replaces only the explicit adapter classes, preserving every other definition. */
public final class DexClassReplace {
    public static void main(String[] args)throws Exception{
        Opcodes ops=Opcodes.forApi(30);
        DexFile source=DexFileFactory.loadDexFile(new File(args[0]),ops);
        DexFile replacement=DexFileFactory.loadDexFile(new File(args[1]),ops);
        Set<String> allowed=new HashSet<>(Arrays.asList(args[3].split(",")));
        Map<String,ClassDef> changes=new HashMap<>();
        for(ClassDef changed:replacement.getClasses()){
            if(!allowed.contains(changed.getType()))throw new IllegalArgumentException("Unexpected class");
            changes.put(changed.getType(),changed);
        }
        if(!changes.keySet().equals(allowed))throw new IllegalArgumentException("Missing explicit replacement");
        DexPool pool=new DexPool(ops);int count=0,replaced=0;
        for(ClassDef original:source.getClasses()){
            ClassDef changed=changes.get(original.getType());
            pool.internClass(changed==null?original:changed);
            if(changed!=null)replaced++;
            count++;
        }
        if(replaced!=changes.size())throw new IllegalStateException("Replacement count mismatch");
        FileDataStore store=new FileDataStore(new File(args[2]));
        try{pool.writeTo(store);}finally{store.close();}
        System.out.println("Retained classes: "+(count-replaced)+"; explicit replacements: "+allowed);
    }
}
