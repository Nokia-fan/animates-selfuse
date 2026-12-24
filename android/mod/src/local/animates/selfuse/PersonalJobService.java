package local.animates.selfuse;

import android.app.job.*;
import android.os.*;

/** System-owned app job entry; no boot receiver or foreground keep-alive loop. */
public final class PersonalJobService extends JobService {
    private final Handler ui=new Handler(Looper.getMainLooper());
    @Override public boolean onStartJob(JobParameters parameters){if(!getSystemService(UserManager.class).isUserUnlocked())return false;return PersonalTasks.run(this,()->ui.post(()->jobFinished(parameters,false)));}
    @Override public boolean onStopJob(JobParameters parameters){PersonalTasks.cancel();return true;}
}
