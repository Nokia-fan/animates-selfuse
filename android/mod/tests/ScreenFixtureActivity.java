package local.animates.selfuse.tests;

import android.app.Activity;
import android.os.Bundle;
import android.content.Context;
import android.graphics.*;
import android.view.View;

/** Only synthetic pixels. Never displays or reads a user's applications or data. */
public final class ScreenFixtureActivity extends Activity {
    @Override public void onCreate(Bundle state){super.onCreate(state);setContentView(new Pattern(this));}
    static final class Pattern extends View {
        final Paint p=new Paint();Pattern(Context c){super(c);setContentDescription("synthetic-screen-fixture");}
        @Override protected void onDraw(Canvas c){int w=getWidth(),h=getHeight();p.setColor(Color.RED);c.drawRect(0,0,w/3f,h,p);p.setColor(Color.GREEN);c.drawRect(w/3f,0,2*w/3f,h,p);p.setColor(Color.BLUE);c.drawRect(2*w/3f,0,w,h,p);p.setColor(Color.WHITE);p.setTextSize(36);c.drawText("SYNTHETIC_SCREEN_TEST",30,65,p);}
    }
}
