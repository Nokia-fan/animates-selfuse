package local.animates.originalui;

/** Reuses the shipped Compose host. Local account-section changes are tracked by the builder. */
public final class OriginalComposeView extends o4.a {
    private final OriginalRenderer renderer;
    public OriginalComposeView(android.app.Activity activity)throws Exception{super(activity);renderer=new OriginalRenderer(activity);}
    @Override public boolean getShouldCreateCompositionOnAttachedToWindow(){return renderer!=null;}
    @Override public void a(int changed,x2.g0 composer){renderer.compose(composer,changed);}
    public void close(){renderer.close();}
    public void lifecycle(String method){renderer.lifecycle(method);}
    public void focus(boolean focus){renderer.focus(focus);}
    public void touch(android.view.MotionEvent event){renderer.touch(event);}
    public void permissions(int code,int[] results){renderer.permissions(code,results);}
    public void openConversation(){renderer.openConversation();}
    void refreshSettingsPage(){renderer.refreshSettingsPage();}
}
