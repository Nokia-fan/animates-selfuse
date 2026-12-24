package local.animates.selfuse;

import android.app.*;
import android.graphics.Color;
import android.text.InputType;
import android.widget.*;

/** Native settings UI; secrets only reach the explicitly configured service. */
public final class VoiceSettingsDialog {
    public interface Listener{void saved();void preview(VoiceConfig.Endpoint endpoint,String sample);void error(String message);}
    private static TextView label(Activity a,LinearLayout form,String text){TextView v=new TextView(a);v.setText(text);v.setTextColor(Color.WHITE);v.setPadding(8,10,8,4);form.addView(v);return v;}
    private static EditText field(Activity a,LinearLayout form,String title,String value,String id,boolean secret){label(a,form,title);EditText e=new EditText(a);e.setTextColor(Color.WHITE);e.setText(value);e.setSingleLine(true);e.setContentDescription(id);if(secret)e.setInputType(InputType.TYPE_CLASS_TEXT|InputType.TYPE_TEXT_VARIATION_PASSWORD);form.addView(e);return e;}
    private static CheckBox check(Activity a,LinearLayout form,String label,boolean value,String id){CheckBox c=new CheckBox(a);c.setText(label);c.setTextColor(Color.WHITE);c.setChecked(value);c.setContentDescription(id);form.addView(c);return c;}
    private static final class Fields{
        final VoiceConfig.Endpoint original;final CheckBox enabled;final EditText base,model,key,voice,rate,speed,language;final Spinner format;
        Fields(Activity a,LinearLayout form,String kind,VoiceConfig.Endpoint e){
            original=e;label(a,form,kind.equals("tts")?"TTS · 文字转语音":"STT · 录音转文字");enabled=check(a,form,"启用 "+kind.toUpperCase()+" API",e.enabled,kind+"-enabled");
            base=field(a,form,"API基础地址或完整服务地址",e.base,kind+"-base",false);model=field(a,form,"模型",e.model,kind+"-model",false);key=field(a,form,"API Key（仅本机加密保存）",e.key,kind+"-key",true);
            if(kind.equals("tts")){
                voice=field(a,form,"音色 / voice",e.voice,"tts-voice",false);label(a,form,"响应格式");format=new Spinner(a);format.setContentDescription("tts-format");format.setAdapter(new ArrayAdapter<String>(a,android.R.layout.simple_spinner_dropdown_item,new String[]{"wav","pcm"}));format.setSelection(e.format.equals("pcm")?1:0);form.addView(format);rate=field(a,form,"裸PCM采样率（WAV使用文件自身采样率）",String.valueOf(e.sampleRate),"tts-rate",false);speed=field(a,form,"语速",String.valueOf(e.speed),"tts-speed",false);language=null;
            }else{voice=null;format=null;rate=null;speed=null;language=field(a,form,"语言（可留空）",e.language,"stt-language",false);}
        }
        VoiceConfig.Endpoint read()throws Exception{
            VoiceConfig.Endpoint e=VoiceConfig.Endpoint.from(original.json());e.enabled=enabled.isChecked();e.base=base.getText().toString().trim();e.model=model.getText().toString().trim();e.key=key.getText().toString();
            if(voice!=null){e.voice=voice.getText().toString().trim();e.format=format.getSelectedItem().toString();e.sampleRate=Integer.parseInt(rate.getText().toString());e.speed=Double.parseDouble(speed.getText().toString());}else e.language=language.getText().toString().trim();return e;
        }
    }
    public static void show(Activity a,Listener listener){
        try{
            VoiceConfig c=VoiceConfig.load(a);ScrollView scroll=new ScrollView(a);LinearLayout form=new LinearLayout(a);form.setOrientation(LinearLayout.VERTICAL);form.setPadding(16,12,16,12);form.setBackgroundColor(Color.rgb(30,31,40));scroll.addView(form);
            label(a,form,"使用你自己的兼容语音API：TTS /audio/speech，STT /audio/transcriptions。默认关闭；不会复用Windows语音或自动借用聊天Key。录音识别后先填入输入框，不自动发送聊天。");
            Fields tts=new Fields(a,form,"tts",c.tts),stt=new Fields(a,form,"stt",c.stt);CheckBox auto=check(a,form,"完整回复后自动调用TTS朗读（会向TTS服务发送回复正文）",c.autoSpeak,"voice-auto");
            Button preview=new Button(a);preview.setText("用当前TTS配置试听一条短句");preview.setContentDescription("voice-preview");preview.setOnClickListener(v->{try{listener.preview(tts.read(),"你好，语音测试。准备好和你聊天了。");}catch(Exception e){listener.error(e.getMessage());}});form.addView(preview);
            AlertDialog dialog=new AlertDialog.Builder(a).setTitle("自有语音 API").setView(scroll).setNegativeButton("取消",null).setPositiveButton("保存",null).create();dialog.setOnShowListener(d->dialog.getButton(-1).setOnClickListener(v->{try{VoiceConfig next=new VoiceConfig();next.tts=tts.read();next.stt=stt.read();next.autoSpeak=auto.isChecked();next.save(a);listener.saved();dialog.dismiss();}catch(Exception e){listener.error(e.getMessage());Toast.makeText(a,e.getMessage(),Toast.LENGTH_LONG).show();}}));dialog.show();
        }catch(Exception e){listener.error("语音设置无法读取："+e.getMessage());}
    }
}
