package local.animates.originalui;

import android.app.*;
import android.graphics.Color;
import android.text.InputType;
import android.widget.*;
import java.util.*;
import local.animates.selfuse.*;

/** Additional self-use API controls; original Settings rows remain the navigation surface. */
public final class LocalApiDialogs {
    private static EditText field(Activity a,LinearLayout f,String label,String value,String id,boolean secret){
        TextView t=new TextView(a);t.setText(label);t.setTextColor(Color.WHITE);f.addView(t);
        EditText e=new EditText(a);e.setSingleLine(true);e.setTextColor(Color.WHITE);e.setText(value);e.setContentDescription(id);if(secret)e.setInputType(InputType.TYPE_CLASS_TEXT|InputType.TYPE_TEXT_VARIATION_PASSWORD);f.addView(e);return e;
    }
    private static Spinner choice(Activity a,LinearLayout f,String label,String value,String... options){TextView t=new TextView(a);t.setText(label);t.setTextColor(Color.WHITE);f.addView(t);Spinner s=SettingsPage.choice(a,options);s.setSelection(Math.max(0,Arrays.asList(options).indexOf(value)));f.addView(s);return s;}
    private static void status(Activity a,String text){Toast.makeText(a,text,Toast.LENGTH_LONG).show();}
    public static void show(Activity a,String kind){
        if(kind.equals("speech")){VoiceSettingsDialog.show(a,new VoiceSettingsDialog.Listener(){public void saved(){status(a,"语音配置已加密保存，未自动调用服务");}public void preview(VoiceConfig.Endpoint e,String text){OriginalConversation.preview(a,e,text);}public void error(String text){status(a,text);}});return;}
        try{
            ClientConfig config=ConfigStore.load(a);ScrollView sc=new ScrollView(a);LinearLayout f=new LinearLayout(a);f.setOrientation(LinearLayout.VERTICAL);f.setPadding(24,16,24,16);f.setBackgroundColor(Color.rgb(30,31,40));sc.addView(f);
            EditText base=field(a,f,"API 基础地址",config.base,"llm-base",false),model=field(a,f,"模型",config.model,"llm-model",false),key=field(a,f,"API Key（仅本机加密保存）",config.key,"llm-key",true);
            Spinner protocol=choice(a,f,"思考协议",config.protocol,"default","deepseek","openai"),mode=choice(a,f,"思考模式",config.mode,"default","on","off"),effort=choice(a,f,"思考强度",config.effort,"default","minimal","low","medium","high","xhigh");
            EditText max=field(a,f,"最大输出 Token",String.valueOf(config.maxTokens),"llm-max",false),turns=field(a,f,"上下文轮数",String.valueOf(config.contextTurns),"llm-turns",false),budget=field(a,f,"文本预算（UTF-8字节）",String.valueOf(config.budgetBytes),"llm-budget",false),temp=field(a,f,"温度",String.valueOf(config.temperature),"llm-temperature",false);
            CheckBox stream=new CheckBox(a);stream.setTextColor(Color.WHITE);stream.setText("流式回复");stream.setChecked(config.stream);f.addView(stream);
            Button load=new Button(a);load.setText("读取此地址＋模型的已存配置");load.setOnClickListener(v->{try{ClientConfig p=ConfigStore.profile(a,base.getText().toString(),model.getText().toString());key.setText(p.key);protocol.setSelection(Math.max(0,Arrays.asList("default","deepseek","openai").indexOf(p.protocol)));mode.setSelection(Math.max(0,Arrays.asList("default","on","off").indexOf(p.mode)));effort.setSelection(Math.max(0,Arrays.asList("default","minimal","low","medium","high","xhigh").indexOf(p.effort)));max.setText(String.valueOf(p.maxTokens));turns.setText(String.valueOf(p.contextTurns));budget.setText(String.valueOf(p.budgetBytes));temp.setText(String.valueOf(p.temperature));stream.setChecked(p.stream);}catch(Exception e){status(a,"本机配置读取失败");}});f.addView(load);
            SettingsPage dialog=new SettingsPage.Builder(a).setTitle("自有聊天 API").setView(sc).setNeutralButton("从电脑导入",null).setNegativeButton("取消",null).setPositiveButton("保存",null).create();dialog.setOnShowListener(d->{dialog.getButton(-3).setContentDescription("chat-import-computer");dialog.getButton(-3).setOnClickListener(v->ConnectedSetup.show(a,dialog::dismiss));dialog.getButton(-1).setOnClickListener(v->{try{ClientConfig c=ClientConfig.fromJson(config.json(false));c.base=base.getText().toString().trim();c.model=model.getText().toString().trim();c.key=key.getText().toString();c.protocol=protocol.getSelectedItem().toString();c.mode=mode.getSelectedItem().toString();c.effort=effort.getSelectedItem().toString();c.maxTokens=Integer.parseInt(max.getText().toString());c.contextTurns=Integer.parseInt(turns.getText().toString());c.budgetBytes=Integer.parseInt(budget.getText().toString());c.temperature=Double.parseDouble(temp.getText().toString());c.stream=stream.isChecked();ConfigStore.save(a,c);dialog.dismiss();status(a,"聊天配置已加密保存");}catch(Exception e){status(a,e.getMessage());}});});dialog.show();
        }catch(Exception e){status(a,"本机API配置无法读取");}
    }
}
