package local.animates.originalui;

/** Original ComponentActivity supplies the real Lifecycle/SavedState/ViewModel owners. */
public final class OriginalUiActivity extends d.l {
    private OriginalComposeView originalView;
    private android.widget.FrameLayout nativeHost;
    private Object mobile;
    private boolean pipRequested;
    @Override public void onCreate(android.os.Bundle saved){
        super.onCreate(saved);
        // Same original MainActivity policy: phones portrait, sw600dp system orientation.
        setRequestedOrientation(getResources().getBoolean(0x7f050002)?-1:1);
        getWindow().setDecorFitsSystemWindows(false);
        getWindow().setStatusBarColor(android.graphics.Color.TRANSPARENT);
        getWindow().setNavigationBarColor(android.graphics.Color.TRANSPARENT);
        try{
            android.widget.FrameLayout root=new android.widget.FrameLayout(this);nativeHost=new android.widget.FrameLayout(this);
            if(getIntent().getBooleanExtra("fixture-background",false))nativeHost.setBackgroundColor(android.graphics.Color.rgb(20,180,70));
            root.addView(nativeHost,new android.widget.FrameLayout.LayoutParams(-1,-1));
            originalView=new OriginalComposeView(this);root.addView(originalView,new android.widget.FrameLayout.LayoutParams(-1,-1));setContentView(root);
            try{mobile=Class.forName("local.animates.originalui.OriginalMobile").getConstructor(OriginalUiActivity.class,android.view.ViewGroup.class,android.view.View.class).newInstance(this,root,nativeHost);
            }catch(ClassNotFoundException ignored){}
        }
        catch(Exception e){throw new IllegalStateException("Original Compose screen could not be mounted",e);}
    }
    public android.widget.FrameLayout nativeHost(){return nativeHost;}
    public void openConversation(){originalView.openConversation();}
    @Override public void onNewIntent(android.content.Intent intent){super.onNewIntent(intent);setIntent(intent);mobile("intent",new Class<?>[]{android.content.Intent.class},intent);}
    private void notice(String text){android.widget.Toast.makeText(this,text,android.widget.Toast.LENGTH_SHORT).show();}
    private Object mobile(String name,Class<?>[] types,Object...args){if(mobile==null)return null;try{return mobile.getClass().getMethod(name,types).invoke(mobile,args);}catch(Exception e){notice("手机功能暂时无法执行");return null;}}
    public void showScreen(){if(mobile!=null){originalView.openConversation();mobile("screen",new Class<?>[0]);}}
    public void enterPip(){if(mobile!=null){originalView.openConversation();pipRequested=true;if(!Boolean.TRUE.equals(mobile("enter",new Class<?>[0])))pipRequested=false;}}
    public boolean keepSceneActive(){return isInPictureInPictureMode()||pipRequested;}
    @Override public void onPictureInPictureModeChanged(boolean mode,android.content.res.Configuration config){super.onPictureInPictureModeChanged(mode,config);pipRequested=false;mobile("changed",new Class<?>[]{boolean.class},mode);if(mode&&originalView!=null){originalView.lifecycle("onResume");originalView.focus(true);}}
    @Override public void onActivityResult(int request,int result,android.content.Intent data){super.onActivityResult(request,result,data);if(request==43)mobile("result",new Class<?>[]{int.class,android.content.Intent.class},result,data);}
    @Override protected void onStart(){super.onStart();if(originalView!=null)originalView.lifecycle("onStart");}
    @Override protected void onResume(){super.onResume();if(originalView!=null)originalView.lifecycle("onResume");}
    @Override protected void onPause(){if(originalView!=null)originalView.lifecycle("onPause");super.onPause();}
    @Override protected void onStop(){if(originalView!=null)originalView.lifecycle("onStop");super.onStop();}
    @Override public void onWindowFocusChanged(boolean focus){super.onWindowFocusChanged(focus);if(originalView!=null)originalView.focus(focus);}
    @Override public boolean dispatchTouchEvent(android.view.MotionEvent event){if(originalView!=null)originalView.touch(event);return super.dispatchTouchEvent(event);}
    @Override public void onRequestPermissionsResult(int code,String[] permissions,int[] results){super.onRequestPermissionsResult(code,permissions,results);if(originalView!=null)originalView.permissions(code,results);}
    @Override protected void onDestroy(){mobile("close",new Class<?>[0]);if(originalView!=null)originalView.close();super.onDestroy();}
}
