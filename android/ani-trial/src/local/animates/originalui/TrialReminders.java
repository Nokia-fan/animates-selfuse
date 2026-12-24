package local.animates.originalui;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import java.time.LocalDate;
import java.time.LocalTime;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.util.concurrent.ThreadLocalRandom;
import local.animates.selfuse.LocalNotifications;

/** One day of local reminder times is retained across activity and app restarts. */
public final class TrialReminders extends BroadcastReceiver {
    private static final String FIRE = "local.animates.originalui.ANI_REMINDER";

    private static android.content.SharedPreferences prefs(Context c) {
        return c.getSharedPreferences("ani_reminders", Context.MODE_PRIVATE);
    }

    static boolean enabled(Context c) {
        return prefs(c).getBoolean("enabled", true) && LocalNotifications.reminderAllowed(c);
    }

    static void enable(OriginalUiActivity a, boolean enabled) {
        prefs(a).edit().putBoolean("enabled", enabled).apply();
        if (enabled && !LocalNotifications.reminderAllowed(a)) {
            if (android.os.Build.VERSION.SDK_INT >= 33 &&
                    a.checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS)
                    != android.content.pm.PackageManager.PERMISSION_GRANTED) {
                LocalNotifications.requestPermission(a);
            } else {
                a.startActivity(new Intent(android.provider.Settings.ACTION_APP_NOTIFICATION_SETTINGS)
                        .putExtra(android.provider.Settings.EXTRA_APP_PACKAGE, a.getPackageName()));
            }
        }
        schedule(a, false);
        if (!enabled) LocalNotifications.clearReminder(a);
    }

    private static long slot(LocalDate date, ZoneId zone, int startHour, int endHour) {
        int minutes = ThreadLocalRandom.current().nextInt(startHour * 60, endHour * 60);
        return date.atTime(LocalTime.of(minutes / 60, minutes % 60)).atZone(zone).toInstant().toEpochMilli();
    }

    static void schedule(Context c, boolean fired) {
        schedule(c, fired, ZonedDateTime.now());
    }

    private static void schedule(Context c, boolean fired, ZonedDateTime now) {
        AlarmManager alarms = c.getSystemService(AlarmManager.class);
        if (alarms == null) return;
        PendingIntent alarm = PendingIntent.getBroadcast(c, 3180,
                new Intent(c, TrialReminders.class).setAction(FIRE),
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        if (!enabled(c)) {
            alarms.cancel(alarm);
            return;
        }

        var state = prefs(c);
        String day = now.toLocalDate().toString();
        if (!day.equals(state.getString("day", "")) || !now.getZone().getId().equals(state.getString("zone", ""))) {
            LocalDate date = now.toLocalDate();
            ZoneId zone = now.getZone();
            long first = slot(date, zone, 10, 15);
            long second = ThreadLocalRandom.current().nextBoolean() ? slot(date, zone, 16, 21) : 0;
            if (first <= now.toInstant().toEpochMilli() && second <= now.toInstant().toEpochMilli()
                    && now.getHour() < 20) {
                int minute = now.getHour() * 60 + now.getMinute() + 1;
                int chosen = ThreadLocalRandom.current().nextInt(minute, 21 * 60);
                first = date.atTime(chosen / 60, chosen % 60).atZone(zone).toInstant().toEpochMilli();
            }
            state.edit().putString("day", day).putString("zone", zone.getId())
                    .putLong("first", first).putLong("second", second).apply();
        }

        long first = state.getLong("first", 0);
        long second = state.getLong("second", 0);
        long current = now.toInstant().toEpochMilli();
        if (fired && (first > 0 && first <= current || second > 0 && second <= current)) {
            state.edit().putLong("first", first <= current ? 0 : first)
                    .putLong("second", second <= current ? 0 : second).apply();
            // Delayed delivery outside waking hours is skipped.
            if (now.getHour() >= 10 && now.getHour() < 22) LocalNotifications.reminder(c);
        }
        long next = first > current ? first : second > current ? second
                : now.toLocalDate().plusDays(1).atStartOfDay(now.getZone()).toInstant().toEpochMilli();
        alarms.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, next, alarm);
    }

    @Override public void onReceive(Context context, Intent intent) {
        schedule(context, FIRE.equals(intent.getAction()));
    }
}
