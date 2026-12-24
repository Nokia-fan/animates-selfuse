package local.animates.originalui;

import android.content.Context;

/** Shipped Coil builder, held once per app process and provided through its original Local. */
final class OriginalImages {
    private static Object loader;
    static synchronized Object get(Context context)throws Exception{
        if(loader==null){Class<?> builder=Class.forName("a8.o",true,context.getClassLoader());Object value=builder.getConstructor(Context.class).newInstance(context.getApplicationContext());loader=builder.getMethod("z").invoke(value);}
        return loader;
    }
}
