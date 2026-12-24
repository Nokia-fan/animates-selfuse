import java.io.File;
import org.jf.dexlib2.*;
import org.jf.dexlib2.iface.*;
import org.jf.dexlib2.iface.instruction.*;
import org.jf.dexlib2.iface.reference.*;
/** Fast, non-string cross-reference lookup against APK DEX; never prints constant data. */
public final class DexReferences {
    public static void main(String[] args)throws Exception{
        MultiDexContainer<?> container=DexFileFactory.loadDexContainer(new File(args[0]),Opcodes.forApi(30));
        for(String entry:container.getDexEntryNames()){
            DexFile dex=container.getEntry(entry).getDexFile();
            for(ClassDef c:dex.getClasses())for(Method m:c.getMethods()){
                MethodImplementation body=m.getImplementation();if(body==null)continue;int offset=0;
                for(Instruction i:body.getInstructions()){
                    if(i instanceof ReferenceInstruction){Reference ref=((ReferenceInstruction)i).getReference();String owner=null,name=null;
                        if(ref instanceof MethodReference){owner=((MethodReference)ref).getDefiningClass();name=((MethodReference)ref).getName();}
                        if(ref instanceof FieldReference){owner=((FieldReference)ref).getDefiningClass();name=((FieldReference)ref).getName();}
                        if(args[1].equals(owner)&&(args.length<3||args[2].equals(name)))System.out.println(entry+" "+c.getType()+"->"+m.getName()+" +"+offset+" "+i.getOpcode()+" "+ref);
                    }offset+=i.getCodeUnits();
                }
            }
        }
    }
}
