package local.animates.originalui;

import android.app.Activity;
import android.content.Context;
import android.graphics.drawable.GradientDrawable;
import android.text.Editable;
import android.text.InputType;
import android.text.TextWatcher;
import android.text.method.PasswordTransformationMethod;
import android.view.View;
import android.widget.EditText;
import java.lang.reflect.Method;
import java.util.function.Consumer;

/** Local settings fields hosted by the shipped Compose runtime and Animates components. */
public final class OriginalSettingFields {
    public interface Content { void compose(Object composer) throws Exception; }

    private static final String COMPOSER="x2.g0", MODIFIER="n3.q", STRING="java.lang.String";
    private static final String LAYOUT="androidx.compose.foundation.layout.b";
    private final OriginalAbi abi;
    private final Object base;
    private final Method tag, fillWidth, row, field, heading, switchControl, androidView;
    private final Method startGroup, endGroup, startNode, createNode, useNode, readLocals, setNode, setModifier, updateNodeHash;

    public OriginalSettingFields(Activity owner) throws Exception {
        abi=new OriginalAbi(owner.getClassLoader());
        base=abi.field("n3.n","b");
        tag=abi.method("androidx.compose.ui.platform.a","a",MODIFIER,STRING);
        fillWidth=abi.method(LAYOUT,"c",MODIFIER,"float");
        row=abi.method("zg.b","n",STRING,"oy.a","y3.a",MODIFIER,STRING,"long","oy.e","oy.e",
                "boolean","boolean","boolean",COMPOSER,"int","int","int");
        field=abi.method("iw.d","a",STRING,"oy.c",MODIFIER,"boolean","iw.a",STRING,"oy.a","g2.y0","g2.x0",
                "int","int","float",COMPOSER,"int","int","int");
        heading=abi.method("u2.s2","b",STRING,MODIFIER,"long","long","long","j5.l","j5.k",
                "long","int","boolean","int","int","y4.o0",COMPOSER,"int","int","int");
        switchControl=abi.method("mp.o","f","boolean","oy.c",COMPOSER,"int");
        androidView=abi.method("n5.j","a","oy.c",MODIFIER,"oy.c","oy.c","oy.c",COMPOSER,"int","int");
        startGroup=abi.method(COMPOSER,"a0","int");
        endGroup=abi.method(COMPOSER,"q","boolean");
        startNode=abi.method(COMPOSER,"d0");
        createNode=abi.method(COMPOSER,"k","oy.a");
        useNode=abi.method(COMPOSER,"n0");
        readLocals=abi.method(COMPOSER,"l");
        setNode=abi.method("x2.q","H","java.lang.Object","oy.e",COMPOSER);
        setModifier=abi.method("n3.a","c",MODIFIER,COMPOSER);
        updateNodeHash=abi.method("x2.q","D",COMPOSER,"oy.c");
    }

    public void page(String title,Runnable back,Content body,Object scroll,Object composer) throws Exception {
        Object fill=abi.field(LAYOUT,"c");
        fill=abi.call("hx.i","g",new String[]{MODIFIER,"pv.d","int"},
                modifier(fill,"settings_screen"),abi.field("mp.o","a"),6);
        column(fill,0x1a8a7220,true,composer,c->{
            Object expanded=abi.function("oy.a",(name,args)->1f);
            Object backIcon=abi.call("lh.a2","y",new String[0]);
            abi.call("jw.c","a",new String[]{STRING,"oy.a",MODIFIER,"a4.g","boolean","oy.a",COMPOSER,"int"},
                    title,expanded,modifier(base,"settings_page_title"),backIcon,false,click(back),c,0);
            column(contentColumn(c,scroll),0x1a8a7221,false,c,body);
        });
    }

    public void sheet(String title,Runnable back,Content body,Object scroll,Object composer) throws Exception {
        Object content=abi.composable(0x1a8a7223,"oy.f",(name,args)->{
            Object c=args[1];
            column(contentColumn(c,scroll),0x1a8a7224,false,c,inner->{
                abi.call("hw.g","b",new String[]{"int","int",MODIFIER,COMPOSER},0,1,base,inner);
                label(title,"settings_sheet_title",inner);
                body.compose(inner);
            });
            return abi.unit;
        });
        abi.call("hw.g","a",new String[]{"boolean","oy.a",MODIFIER,"boolean","h3.e",COMPOSER,"int"},
                true,click(back),base,false,content,composer,0);
    }

    Object newScrollState() throws Exception { return abi.make("s1.v1",0); }

    private Object contentColumn(Object composer,Object scroll) throws Exception {
        Object dimensions=abi.method(COMPOSER,"j","x2.o1").invoke(composer,abi.field("pw.h","a"));
        float maxWidth=abi.type("pw.b").getField("x").getFloat(dimensions);
        float horizontal=abi.type("pw.b").getField("g").getFloat(dimensions);
        float vertical=abi.type("pw.b").getField("d").getFloat(dimensions);
        Object limited=abi.call(LAYOUT,"o",new String[]{MODIFIER,"float"},base,maxWidth);
        Object width=fillWidth.invoke(null,limited,1f);
        Object scrolling=abi.call("s1.m","r",new String[]{MODIFIER,"s1.v1"},width,scroll);
        return abi.call("y1.c","y",new String[]{MODIFIER,"float","float"},scrolling,horizontal,vertical);
    }

    public void label(String text,String id,Object composer) throws Exception {
        Object palette=abi.method(COMPOSER,"j","x2.o1").invoke(composer,abi.field("pw.e","b"));
        long color=abi.type("pw.a").getField("h").getLong(palette);
        Object styles=abi.method(COMPOSER,"j","x2.o1").invoke(composer,abi.field("pw.o","e"));
        Object body=abi.type("pw.d").getField("h").get(styles);
        Object width=modifier(fillWidth.invoke(null,base,1f),id);
        Object start=abi.make("j5.k",5);
        heading.invoke(null,text,width,color,0L,0L,null,start,0L,0,false,0,0,body,composer,0,0,130552);
    }

    public void text(String label,String value,String id,boolean password,boolean multiline,
                     Consumer<String> changed,Object composer) throws Exception {
        if(label!=null&&!label.isEmpty())label(label,null,composer);
        Object width=modifier(fillWidth.invoke(null,base,1f),id);
        if(password){
            secureText(label,value,id,width,changed,composer);
            return;
        }
        field.invoke(null,value,change(changed),width,true,null,label,null,null,null,1,multiline?5:1,8f,
                composer,0,0,0x1d8);
    }

    public void select(String label,String summary,String id,boolean enabled,Runnable click,Object composer) throws Exception {
        settingsRow(label,summary,id,enabled,click,null,composer);
    }

    public void toggle(String label,String id,boolean value,boolean enabled,Consumer<Boolean> changed,
                       Object composer) throws Exception {
        Object trailing=abi.composable(0x1a8a7222,"oy.e",(name,args)->{
            switchControl.invoke(null,value,enabled?change(changed):change(ignored->{}),args[0],0);
            return abi.unit;
        });
        settingsRow(label,null,id,enabled,()->changed.accept(!value),trailing,composer);
    }

    public void button(String label,String id,boolean enabled,Runnable action,Object composer) throws Exception {
        settingsRow(label,null,id,enabled,action,null,composer);
    }

    void action(String label,String id,boolean primary,boolean enabled,Runnable action,Object composer) throws Exception {
        Object width=fillWidth.invoke(null,base,1f);
        Object padded=abi.call("y1.c","y",new String[]{MODIFIER,"float","float"},width,0f,4f);
        abi.call(primary?"u5.c":"u7.f",primary?"g":"f",
                new String[]{STRING,"oy.a",MODIFIER,"boolean","boolean","a4.g","y4.o0",COMPOSER,"int","int"},
                label,click(action),modifier(padded,id),enabled,false,null,null,composer,0,0xe0);
    }

    private void settingsRow(String label,String summary,String id,boolean enabled,Runnable action,Object trailing,
                             Object composer) throws Exception {
        row.invoke(null,label,click(enabled?action:()->{}),null,modifier(base,id),summary,0L,null,trailing,
                false,enabled,false,composer,0,0,0xc20);
    }

    private void secureText(String label,String value,String id,Object width,Consumer<String> changed,Object composer)
            throws Exception {
        // The optimized shipped TextField has no password transformation. Its own AndroidView
        // interop hosts a platform password editor with protected rendering and IME semantics.
        Object colors=abi.call("vk.h","B",new String[]{"long",COMPOSER,"int"},0L,composer,1);
        int background=(Integer)abi.call("u3.y","G",new String[]{"long"},abi.type("iw.a").getField("a").getLong(colors));
        int foreground=(Integer)abi.call("u3.y","G",new String[]{"long"},abi.type("iw.a").getField("d").getLong(colors));
        Object factory=abi.function("oy.c",(name,args)->new PasswordEditor((Context)args[0]));
        Object update=abi.function("oy.c",(name,args)->{
            ((PasswordEditor)args[0]).bind(label,value,id,background,foreground,changed);
            return abi.unit;
        });
        androidView.invoke(null,factory,width,null,null,update,composer,0,0x0c);
    }

    private static final class PasswordEditor extends EditText implements TextWatcher {
        private Consumer<String> changed;
        private boolean syncing;

        PasswordEditor(Context context) {
            super(context);
            setSingleLine(true);
            setInputType(InputType.TYPE_CLASS_TEXT|InputType.TYPE_TEXT_VARIATION_PASSWORD);
            setTransformationMethod(PasswordTransformationMethod.getInstance());
            setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO);
            setGravity(android.view.Gravity.CENTER_VERTICAL);
            setMinHeight(dp(48));
            setPadding(dp(16),dp(8),dp(16),dp(8));
            setTextSize(16f);
            addTextChangedListener(this);
        }

        private int dp(int value){return Math.round(value*getResources().getDisplayMetrics().density);}

        void bind(String label,String value,String id,int background,int foreground,Consumer<String> callback) {
            GradientDrawable surface=new GradientDrawable();
            surface.setColor(background);
            surface.setCornerRadius(dp(24));
            surface.setStroke(dp(1),0x3cffffff);
            setBackground(surface);
            setTextColor(foreground);
            setHintTextColor((foreground&0x00ffffff)|0x67000000);
            changed=callback;
            setHint(label);
            setTag(id);
            setContentDescription(id);
            if(!value.contentEquals(getText())){
                syncing=true;
                try{
                    setText(value);
                    setSelection(length());
                }finally{syncing=false;}
            }
        }

        public void beforeTextChanged(CharSequence s,int start,int count,int after){}
        public void onTextChanged(CharSequence s,int start,int before,int count){
            if(!syncing&&changed!=null)changed.accept(s.toString());
        }
        public void afterTextChanged(Editable value){}
    }

    private Object modifier(Object source,String id) throws Exception {
        return id==null||id.isEmpty()?source:tag.invoke(null,source,id);
    }

    private Object click(Runnable action) throws Exception {
        return abi.function("oy.a",(name,args)->{action.run();return abi.unit;});
    }

    @SuppressWarnings("unchecked")
    private <T> Object change(Consumer<T> action) throws Exception {
        return abi.function("oy.c",(name,args)->{action.accept((T)args[0]);return abi.unit;});
    }

    private void column(Object modifier,int key,boolean center,Object composer,Content children) throws Exception {
        startGroup.invoke(composer,key);
        Object measure=abi.call("y1.u","a",new String[]{"y1.h","n3.g",COMPOSER,"int"},
                abi.field("y1.i","c"),abi.field("n3.b",center?"X":"m"),composer,0);
        Object locals=readLocals.invoke(composer);
        int hash=Long.hashCode(abi.type(COMPOSER).getField("T").getLong(composer));
        Object materialized=setModifier.invoke(null,modifier,composer);
        startNode.invoke(composer);
        if(abi.type(COMPOSER).getField("S").getBoolean(composer))createNode.invoke(composer,abi.field("n4.g","b"));
        else useNode.invoke(composer);
        setNode.invoke(null,measure,abi.field("n4.g","f"),composer);
        setNode.invoke(null,locals,abi.field("n4.g","e"),composer);
        setNode.invoke(null,hash,abi.field("n4.g","g"),composer);
        updateNodeHash.invoke(null,composer,abi.field("n4.g","h"));
        setNode.invoke(null,materialized,abi.field("n4.g","d"),composer);
        children.compose(composer);
        endGroup.invoke(composer,true);
        endGroup.invoke(composer,false);
    }
}
