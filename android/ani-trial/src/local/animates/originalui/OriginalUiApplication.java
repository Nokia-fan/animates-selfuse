package local.animates.originalui;
/** Independent local entry; no vendor account/telemetry application initializers. */
public final class OriginalUiApplication extends android.app.Application {
    @Override public void onCreate(){
        super.onCreate();
        if(new java.io.File(getFilesDir(),"speech-private.json").isFile())try{
            Class.forName("local.animates.selfuse.SpeechSecrets").getMethod("importIfPresent",android.content.Context.class).invoke(null,this);
            getSharedPreferences("selfuse_diagnostics",0).edit().remove("speech_import_error").apply();
        }catch(Exception e){
            Throwable cause=e;while(cause.getCause()!=null)cause=cause.getCause();
            String category=cause.getClass().getSimpleName();getSharedPreferences("selfuse_diagnostics",0).edit().putString("speech_import_error",category).apply();
            android.util.Log.e("OriginalUiSpeech","Private speech import failed ("+category+"); values omitted");
        }
    }
}
