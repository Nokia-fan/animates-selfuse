package local.animates.selfuse;

import android.app.Application;

/** Local client entry. The original native/Unity classes remain in the APK. */
public final class SelfUseApplication extends Application {
    @Override public void onCreate() {
        super.onCreate();
        ConfigStore.importPrivateProvision(this);
    }
}
