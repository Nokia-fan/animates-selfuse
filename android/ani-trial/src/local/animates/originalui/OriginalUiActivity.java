package local.animates.originalui;

/** Original ComponentActivity supplies the real Lifecycle/SavedState/ViewModel owners. */
public final class OriginalUiActivity extends d.l {
    private OriginalComposeView originalView;
    private android.widget.FrameLayout root;
    private android.widget.FrameLayout nativeHost;
    private android.widget.FrameLayout connectionCover;
    private final java.util.ArrayDeque<SettingsPage> settingsPages=new java.util.ArrayDeque<>();
    private android.window.OnBackInvokedCallback settingsBack;
    private Object mobile;
    private boolean pipRequested;
    private final TrialMedia trialMedia = new TrialMedia();
    public void refreshMusic(){trialMedia.resume(this); }
    @Override public void onCreate(android.os.Bundle saved){
        super.onCreate(saved);
        // Same original MainActivity policy: phones portrait, sw600dp system orientation.
        setRequestedOrientation(getResources().getBoolean(0x7f050002)?-1:1);
        getWindow().setDecorFitsSystemWindows(false);
        getWindow().setStatusBarColor(android.graphics.Color.TRANSPARENT);
        getWindow().setNavigationBarColor(android.graphics.Color.TRANSPARENT);
        try{
            root=new android.widget.FrameLayout(this);nativeHost=new android.widget.FrameLayout(this);
            if(getIntent().getBooleanExtra("fixture-background",false))nativeHost.setBackgroundColor(android.graphics.Color.rgb(20,180,70));
            root.addView(nativeHost,new android.widget.FrameLayout.LayoutParams(-1,-1));
            originalView=new OriginalComposeView(this);root.addView(originalView,new android.widget.FrameLayout.LayoutParams(-1,-1));
            if(connectionCover!=null)connectionCover.bringToFront();
            setContentView(root);
            try{mobile=Class.forName("local.animates.originalui.OriginalMobile").getConstructor(OriginalUiActivity.class,android.view.ViewGroup.class,android.view.View.class).newInstance(this,root,nativeHost);
            }catch(ClassNotFoundException ignored){}
        }
        catch(Exception e){throw new IllegalStateException("Original Compose screen could not be mounted",e);}
    }
    public android.widget.FrameLayout nativeHost(){return nativeHost;}
    void showConnectionCover(boolean show,String avatar){
        if(!show){if(connectionCover!=null){root.removeView(connectionCover);connectionCover=null;}return;}
        if(connectionCover!=null)return;
        connectionCover=new android.widget.FrameLayout(this);
        connectionCover.setBackgroundColor(android.graphics.Color.BLACK);
        connectionCover.setClickable(true);
        connectionCover.setContentDescription("正在连接阿妮");
        float density=getResources().getDisplayMetrics().density;
        int icon=Math.round(84*density),ring=Math.round(102*density);
        android.widget.ImageView image=new android.widget.ImageView(this);
        image.setScaleType(android.widget.ImageView.ScaleType.CENTER_CROP);
        if(avatar!=null&&avatar.startsWith("file:///android_asset/")){
            try(java.io.InputStream input=getAssets().open(avatar.substring("file:///android_asset/".length()))){image.setImageBitmap(android.graphics.BitmapFactory.decodeStream(input));}
            catch(java.io.IOException ignored){android.util.Log.w("AniEntry","avatar_unavailable");}
        }
        android.graphics.drawable.GradientDrawable round=new android.graphics.drawable.GradientDrawable();
        round.setShape(android.graphics.drawable.GradientDrawable.OVAL);
        round.setColor(android.graphics.Color.rgb(40,40,40));
        image.setBackground(round);
        image.setClipToOutline(true);
        connectionCover.addView(image,new android.widget.FrameLayout.LayoutParams(icon,icon,android.view.Gravity.CENTER));
        android.view.View spinner=new android.view.View(this){
            private final android.graphics.Paint paint=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
            private final android.graphics.RectF bounds=new android.graphics.RectF();
            @Override protected void onDraw(android.graphics.Canvas canvas){
                float inset=2*density;
                bounds.set(inset,inset,getWidth()-inset,getHeight()-inset);
                paint.setColor(android.graphics.Color.WHITE);
                paint.setStrokeWidth(2.25f*density);
                paint.setStyle(android.graphics.Paint.Style.STROKE);
                paint.setStrokeCap(android.graphics.Paint.Cap.ROUND);
                float angle=(android.os.SystemClock.uptimeMillis()%1300)*360f/1300f;
                canvas.drawArc(bounds,angle,245,false,paint);
                if(isShown())postInvalidateOnAnimation();
            }
        };
        connectionCover.addView(spinner,new android.widget.FrameLayout.LayoutParams(ring,ring,android.view.Gravity.CENTER));
        root.addView(connectionCover,new android.widget.FrameLayout.LayoutParams(-1,-1));
        android.util.Log.i("AniEntry","cover_shown");
    }
    void offerEarlyEntry(Runnable enter){
        android.widget.FrameLayout cover=connectionCover;
        if(cover==null||cover.findViewWithTag("early_entry")!=null)return;
        float density=getResources().getDisplayMetrics().density;
        android.widget.TextView action=new android.widget.TextView(this);
        action.setTag("early_entry");
        action.setText("先进入聊天");
        action.setTextSize(15);
        action.setTextColor(android.graphics.Color.WHITE);
        action.setGravity(android.view.Gravity.CENTER);
        action.setMinHeight(Math.round(48*density));
        action.setMinWidth(Math.round(120*density));
        action.setFocusable(true);
        action.setOnClickListener(view->{if(connectionCover==cover)enter.run();});
        action.setTranslationY(93*density);
        cover.addView(action,new android.widget.FrameLayout.LayoutParams(-2,-2,android.view.Gravity.CENTER));
        android.util.Log.i("AniEntry","early_entry_offered");
    }
    void hideVoiceKeyboard(){
        android.view.WindowInsetsController controller=root.getWindowInsetsController();
        if(controller!=null)controller.hide(android.view.WindowInsets.Type.ime());
    }
    public void openConversation(){closeSettingsPages();originalView.openConversation();}
    void showSettingsPage(SettingsPage page){
        if(settingsPages.isEmpty()&&android.os.Build.VERSION.SDK_INT>=33){
            settingsBack=()->{SettingsPage current=settingsPages.peek();if(current!=null)current.dismiss();};
            getOnBackInvokedDispatcher().registerOnBackInvokedCallback(android.window.OnBackInvokedDispatcher.PRIORITY_DEFAULT,settingsBack);
        }
        settingsPages.push(page);
        refreshSettingsPage();
    }
    void closeSettingsPage(SettingsPage page){
        boolean wasActive=settingsPages.peek()==page;
        settingsPages.remove(page);
        if(wasActive){
            android.view.WindowInsetsController controller=root.getWindowInsetsController();
            if(controller!=null)controller.hide(android.view.WindowInsets.Type.ime());
        }
        refreshSettingsPage();
        if(settingsPages.isEmpty()&&android.os.Build.VERSION.SDK_INT>=33&&settingsBack!=null){
            getOnBackInvokedDispatcher().unregisterOnBackInvokedCallback(settingsBack);
            settingsBack=null;
        }
    }
    private void closeSettingsPages(){while(!settingsPages.isEmpty())settingsPages.peek().dismiss();}
    SettingsPage currentSettingsPage(){return settingsPages.peek();}
    void refreshSettingsPage(){originalView.refreshSettingsPage();}
    boolean settingsPageVisible(){return !settingsPages.isEmpty();}
    @Override public void onNewIntent(android.content.Intent intent){super.onNewIntent(intent);setIntent(intent);mobile("intent",new Class<?>[]{android.content.Intent.class},intent);}
    private void notice(String text){android.widget.Toast.makeText(this,text,android.widget.Toast.LENGTH_SHORT).show();}
    private Object mobile(String name,Class<?>[] types,Object...args){if(mobile==null)return null;try{return mobile.getClass().getMethod(name,types).invoke(mobile,args);}catch(Exception e){notice("手机功能暂时无法执行");return null;}}
    public void showScreen(){if(mobile!=null){openConversation();mobile("screen",new Class<?>[0]);}}
    @Override protected void onUserLeaveHint(){
        super.onUserLeaveHint();
        if(TrialBackground.pip(this)&&!isFinishing()&&!isInPictureInPictureMode())enterPip();
    }
    public void enterPip(){if(mobile!=null){openConversation();pipRequested=true;if(!Boolean.TRUE.equals(mobile("enter",new Class<?>[0])))pipRequested=false;}}
    public boolean keepSceneActive(){return isInPictureInPictureMode()||pipRequested;}
    @Override public void onPictureInPictureModeChanged(boolean mode,android.content.res.Configuration config){super.onPictureInPictureModeChanged(mode,config);pipRequested=false;mobile("changed",new Class<?>[]{boolean.class},mode);if(mode&&originalView!=null){originalView.lifecycle("onResume");originalView.focus(true);}}
    @Override public void onActivityResult(int request,int result,android.content.Intent data){super.onActivityResult(request,result,data);if(request==43)mobile("result",new Class<?>[]{int.class,android.content.Intent.class},result,data);}
    @Override protected void onStart(){super.onStart();if(originalView!=null)originalView.lifecycle("onStart");}
    @Override protected void onResume(){super.onResume();refreshMusic();mobile("resumed",new Class<?>[0]);if(originalView!=null)originalView.lifecycle("onResume");}
    @Override protected void onPause(){if(originalView!=null)originalView.lifecycle("onPause");super.onPause();}
    @Override protected void onStop(){trialMedia.pause();if(originalView!=null)originalView.lifecycle("onStop");super.onStop();}
    @Override public void onWindowFocusChanged(boolean focus){super.onWindowFocusChanged(focus);if(originalView!=null)originalView.focus(focus);}
    @Override public boolean dispatchKeyEvent(android.view.KeyEvent event){
        if(settingsPageVisible()){
            if(event.getKeyCode()==android.view.KeyEvent.KEYCODE_BACK){
                if(event.getAction()==android.view.KeyEvent.ACTION_UP&&!event.isCanceled()){
                    android.view.WindowInsets insets=root.getRootWindowInsets();
                    if(insets!=null&&insets.isVisible(android.view.WindowInsets.Type.ime())){
                        android.view.WindowInsetsController controller=root.getWindowInsetsController();
                        if(controller!=null)controller.hide(android.view.WindowInsets.Type.ime());
                    }else settingsPages.peek().dismiss();
                }
                return true;
            }
            return super.dispatchKeyEvent(event);
        }
        return TrialKeyboard.key(this,event) || super.dispatchKeyEvent(event);
    }
    @Override public boolean dispatchTouchEvent(android.view.MotionEvent event){if(originalView!=null&&settingsPages.isEmpty()&&connectionCover==null)originalView.touch(event);return super.dispatchTouchEvent(event);}
    @Override public void onRequestPermissionsResult(int code,String[] permissions,int[] results){super.onRequestPermissionsResult(code,permissions,results);if(code==42)mobile("resumed",new Class<?>[0]);if(originalView!=null)originalView.permissions(code,results);}
    @Override protected void onDestroy(){closeSettingsPages();mobile("close",new Class<?>[0]);if(originalView!=null)originalView.close();super.onDestroy();}
}
