package local.animates.originalui;

import android.app.Activity;
import android.content.SharedPreferences;
import android.media.AudioAttributes;
import android.media.MediaPlayer;
import android.widget.Toast;

final class TrialMedia {
    private static SharedPreferences preferences(Activity activity) {
        return activity.getSharedPreferences("ani_media", 0);
    }

    static boolean background(Activity activity) {
        return preferences(activity).getBoolean("background", true);
    }

    static boolean music(Activity activity) {
        return preferences(activity).getBoolean("music", false);
    }

    static void setBackground(Activity activity, boolean enabled) {
        preferences(activity).edit().putBoolean("background", enabled).apply();
        OriginalConversation.refreshBackground();
    }

    static void setMusic(Activity activity, boolean enabled) {
        preferences(activity).edit().putBoolean("music", enabled).apply();
        ((OriginalUiActivity) activity).refreshMusic();
    }

    private MediaPlayer player;

    void resume(Activity activity) {
        if (!music(activity)) {
            pause();
            return;
        }
        if (player != null) return;
        try (android.content.res.AssetFileDescriptor track = activity.getAssets().openFd("selfuse/ambient.wav")) {
            player = new MediaPlayer();
            player.setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA)
                .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build());
            player.setDataSource(track.getFileDescriptor(), track.getStartOffset(), track.getLength());
            player.setLooping(true);
            player.setVolume(0.22f, 0.22f);
            player.prepare();
            player.start();
        } catch (Exception error) {
            pause();
            Toast.makeText(activity, "背景音乐暂时无法播放", Toast.LENGTH_SHORT).show();
        }
    }

    void pause() {
        if (player == null) return;
        player.release();
        player = null;
    }
}
