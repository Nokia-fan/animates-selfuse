package local.animates.originalui;

import android.content.res.Configuration;
import android.graphics.Canvas;
import java.lang.reflect.Field;
import java.lang.reflect.Method;

/** Positions the original thought capsule on tablet widths, as seen in the supplied diary photo. */
public final class TabletDiaryThought {
    private static final float START_DP = 192f;
    private static final float TOP_ADJUST_DP = 13f;
    private static final float COLUMN_DP = 290f; // Includes the original 49dp end padding.
    private static OriginalAbi abi;
    private static Object upperTail;

    private TabletDiaryThought() {}

    private static OriginalAbi bindings() throws Exception {
        if (abi == null) abi = new OriginalAbi(TabletDiaryThought.class.getClassLoader());
        return abi;
    }

    public static boolean wide(Object composer) throws Exception {
        OriginalAbi a = bindings();
        Configuration config = (Configuration) a.method("x2.g0", "j", "x2.o1")
                .invoke(composer, a.field("o4.j0", "a"));
        return config.smallestScreenWidthDp >= 600 && config.screenWidthDp >= 600;
    }

    public static float portraitSize(float original, Object composer) throws Exception {
        return wide(composer) ? 208f : original;
    }

    public static float portraitInset(float original, Object composer) throws Exception {
        return wide(composer) ? original - 6f : original;
    }

    public static void wordmark(Object base, Object composer) throws Exception {
        if (!wide(composer)) return;
        OriginalAbi a = bindings();
        android.content.Context context = (android.content.Context) a.method("x2.g0","j","x2.o1")
                .invoke(composer, a.field("o4.j0","b"));
        android.content.res.Resources resources = context.getResources();
        int id = resources.getIdentifier("selfuse_diary_wordmark", "drawable",
                resources.getResourcePackageName(0x7f050002));
        Object painter = a.call("ie.a","H",new String[]{"int","x2.g0"},id,composer);
        Object aligned = a.method("y1.s","a","n3.q","n3.d")
                .invoke(a.field("y1.s","a"), base, a.field("n3.b","b"));
        Object offset = a.call("y1.c","u",new String[]{"n3.q","float","float"},aligned,0f,42f);
        Object box = a.call("androidx.compose.foundation.layout.b","k",new String[]{"n3.q","float","float"},
                offset,103f,25.75f);
        a.call("s1.m","c",new String[]{"y3.a","java.lang.String","n3.q","n3.d","l4.i","float","u3.k",
                "x2.g0","int","int"},painter,null,box,null,null,1f,null,composer,0,120);
    }

    public static Object position(Object original, Object base, Object composer) throws Exception {
        if (!wide(composer)) return original;
        OriginalAbi a = bindings();
        Object aligned = a.method("y1.s", "a", "n3.q", "n3.d")
                .invoke(a.field("y1.s", "a"), base, a.field("n3.b", "a"));
        Object padded = a.call("y1.c", "B", new String[]{"n3.q","float","float","float","float","int"},
                aligned, START_DP, TOP_ADJUST_DP, 0f, 0f, 0);
        return a.call("androidx.compose.foundation.layout.b", "o", new String[]{"n3.q", "float"}, padded, COLUMN_DP);
    }

    public static Object tail(Object original, Object composer) throws Exception {
        if (!wide(composer)) return original;
        if (upperTail != null) return upperTail;
        OriginalAbi a = bindings();
        Method context = a.method("w3.d", "j0");
        Method canvasOf = a.method("zl.b", "x");
        Field nativeCanvas = a.type("u3.a").getField("a");
        Method size = a.method("w3.d", "c");
        Method draw = a.method("oy.c", "b", "java.lang.Object");
        upperTail = a.function("oy.c", (name, args) -> {
            Object scope = args[0];
            Canvas canvas = (Canvas) nativeCanvas.get(canvasOf.invoke(context.invoke(scope)));
            float height = Float.intBitsToFloat((int)(long)(Long)size.invoke(scope));
            int checkpoint = canvas.save();
            try {
                // Mirror only the capsule and its original dots. Text is drawn separately.
                canvas.scale(1f, -1f, 0f, height / 2f);
                return draw.invoke(original, scope);
            } finally {
                canvas.restoreToCount(checkpoint);
            }
        });
        return upperTail;
    }
}
