package local.animates.selfuse;

import android.app.*;
import android.content.*;
import android.content.res.Configuration;
import android.graphics.Color;
import android.os.Bundle;
import android.text.InputType;
import android.view.*;
import android.widget.*;
import java.util.*;
import org.json.*;

/** Independent self-use entry point; keeps original model/animation binaries. */
public final class SelfUseActivity extends Activity {
    private final String[] roles=CharacterCatalog.IDS;
    private ClientConfig config=new ClientConfig();
    private NativeRuntime runtime;
    private TextView engine,chat,network;
    private EditText input;
    private ScrollView chatScroll;
    private Button send;
    private Spinner role;
    private TextView appearanceStatus,wardrobeInfo;
    private AlertDialog wardrobeDialog;
    private LinearLayout unfinishedActions;
    private String activeQuestion="",unfinishedQuestion="",unfinishedAnswer="",unfinishedReason="";
    private String unfinishedId="";
    private ApiClient request;
    private int generation;
    private ChatStore store;
    private boolean historyReady;
    private int displayLimit=60;
    private Button older;
    private VoiceController voice;
    private TextView voiceStatus;
    private boolean visible;
    private PipController pip;
    private ScreenController screen;
    private boolean pipRequested,activeImageRequest;
    private String partial="";
    private ArrayList<JSONObject> history=new ArrayList<>();
    private int dp(int n){return (int)(n*getResources().getDisplayMetrics().density+.5f);}
    private TextView text(String value,int size){TextView v=new TextView(this);v.setText(value);v.setTextSize(size);v.setTextColor(Color.WHITE);v.setPadding(dp(8),dp(4),dp(8),dp(4));return v;}
    private Button button(String value,String description,Runnable action){Button b=new Button(this);b.setText(value);b.setContentDescription(description);b.setOnClickListener(v->action.run());return b;}
    private LinearLayout column(){LinearLayout l=new LinearLayout(this);l.setOrientation(LinearLayout.VERTICAL);return l;}
    @Override public void onCreate(Bundle state){
        super.onCreate(state);getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
        store=new ChatStore(this);reload();String launchRole=notificationRole(getIntent());if(launchRole!=null){config.character=launchRole;ConfigStore.character(this,launchRole);}LocalNotifications.clear(this,config.character);LinearLayout root=column();root.setBackgroundColor(Color.rgb(22,23,31));setContentView(root);
        LinearLayout bar=new LinearLayout(this);root.addView(bar);
        role=new Spinner(this);role.setContentDescription("selfuse-character");
        role.setAdapter(new ArrayAdapter<String>(this,android.R.layout.simple_spinner_dropdown_item,CharacterCatalog.labels(this)){
            @Override public boolean areAllItemsEnabled(){return false;}
            @Override public boolean isEnabled(int position){return CharacterCatalog.available(SelfUseActivity.this,roles[position]);}
        });
        bar.addView(role,new LinearLayout.LayoutParams(0,dp(48),1));bar.addView(button("外观","selfuse-wardrobe",()->wardrobe()));bar.addView(button("API 设置","selfuse-settings",()->settings()));
        bar.addView(button("手机功能","selfuse-mobile",()->mobile()));
        engine=text("正在启动角色引擎",13);engine.setContentDescription("selfuse-engine");root.addView(engine);
        LinearLayout appearanceBar=new LinearLayout(this);appearanceStatus=text("默认外观",12);appearanceStatus.setContentDescription("selfuse-appearance");appearanceBar.addView(appearanceStatus,new LinearLayout.LayoutParams(0,-2,1));appearanceBar.addView(button("重试角色","selfuse-retry",()->runtime.retry()));appearanceBar.addView(button("重新启动角色","selfuse-restart",()->restartRole()));root.addView(appearanceBar);
        FrameLayout scene=new FrameLayout(this);root.addView(scene,new LinearLayout.LayoutParams(-1,0,5));
        network=text("自用预览 · 不使用厂商登录或充值 · 自有语音API请在语音设置中配置",12);network.setContentDescription("selfuse-status");root.addView(network);
        LinearLayout voiceBar=new LinearLayout(this);voiceBar.addView(button("语音设置","selfuse-voice-settings",()->voiceSettings()));voiceBar.addView(button("朗读回复","selfuse-speak",()->speakLast()));Button record=button("按住说话","selfuse-record",()->{});record.setOnTouchListener((v,event)->{if(event.getAction()==MotionEvent.ACTION_DOWN){if(checkSelfPermission(android.Manifest.permission.RECORD_AUDIO)!=android.content.pm.PackageManager.PERMISSION_GRANTED){requestPermissions(new String[]{android.Manifest.permission.RECORD_AUDIO},41);voiceStatus.setText("允许麦克风后，请重新按住说话");return true;}cancel(false);voice.beginRecording();return true;}if(event.getAction()==MotionEvent.ACTION_UP){voice.finishRecording(true);return true;}if(event.getAction()==MotionEvent.ACTION_CANCEL){voice.finishRecording(false);return true;}return true;});voiceBar.addView(record);voiceStatus=text("语音API未配置时不会调用；录音识别后先显示文字",12);voiceStatus.setContentDescription("selfuse-voice-status");voiceBar.addView(voiceStatus,new LinearLayout.LayoutParams(0,-2,1));root.addView(voiceBar);
        chatScroll=new ScrollView(this);chat=text("",16);chat.setTextIsSelectable(true);chat.setContentDescription("selfuse-chat");chatScroll.addView(chat);root.addView(chatScroll,new LinearLayout.LayoutParams(-1,0,4));
        LinearLayout entry=new LinearLayout(this);input=new EditText(this);input.setTextColor(Color.WHITE);input.setHintTextColor(Color.LTGRAY);input.setHint("和角色说点什么");input.setMaxLines(3);input.setContentDescription("selfuse-input");entry.addView(input,new LinearLayout.LayoutParams(0,-2,1));
        send=button("发送","selfuse-send",()->submit());entry.addView(send);entry.addView(button("停止","selfuse-cancel",()->cancel(true)));root.addView(entry);
        input.setText(draft());unfinishedActions=new LinearLayout(this);unfinishedActions.addView(button("继续生成","selfuse-continue",()->{if(saveUnfinished()){input.setText("请接着上一段继续，不要重复已写的内容。");submit();}}));unfinishedActions.addView(button("保存为未完成","selfuse-save-partial",()->saveUnfinished()));unfinishedActions.setVisibility(View.GONE);root.addView(unfinishedActions);
        older=button("更多本机历史","selfuse-older",()->{displayLimit+=60;history=loadHistory();render();});root.addView(older);
        root.addView(button("清空当前角色的本机对话","selfuse-clear",()->new AlertDialog.Builder(this).setMessage("删除此角色的完整本机聊天档案、待处理文本、对话摘要及整理进度？已有记忆/日记保留，可在本机资料中另删。").setNegativeButton("取消",null).setPositiveButton("清空",(d,w)->{cancel(false);try{PersonalTasks.cancelRole(config.character);store.clear(config.character);history=loadHistory();input.setText("");render();}catch(Exception e){network.setText("清空失败，原档案未确认删除");}}).show()));
        int selected=Arrays.asList(roles).indexOf(config.character);if(selected<0){selected=0;config.character=roles[0];}role.setSelection(selected);
        history=loadHistory();restoreUnfinished();render();PersonalTasks.initialize(this);runtime=new NativeRuntime(this,new NativeRuntime.Listener(){public void status(String s){engine.setText(s);}public void loaded(String id){engine.setText("角色已载入："+id);}public void appearance(String s,boolean busy){appearanceStatus.setText(s);if(wardrobeInfo!=null)wardrobeInfo.setText(s);if(wardrobeDialog!=null&&wardrobeDialog.isShowing())wardrobeDialog.getButton(-1).setEnabled(!busy);}public void audio(String id,byte[] pcm,boolean first){if(voice!=null)voice.nativeAudio(id,pcm,first);}public void speechDone(String id){if(voice!=null)voice.nativeDone(id);}public void speechInterrupted(String id){if(voice!=null)voice.nativeInterrupted(id);}});
        voice=new VoiceController(this,new VoiceController.Engine(){public boolean ready(){return runtime.canSpeak();}public void pcm(String id,byte[] pcm){runtime.speakPcm(id,pcm);}public void stop(){runtime.interrupt();}},new VoiceController.Listener(){public void status(String s){voiceStatus.setText(s);}public void transcript(String s){input.setText(s);draft(s);}});
        screen=new ScreenController(this,new ScreenController.Listener(){public void status(String text){network.setText(text);}public void send(byte[] jpeg,String question){if(request!=null||input.getText().length()>0){network.setText("请先处理当前回复或输入框中的草稿，再重新取帧发送");return;}input.setText(question);submit(jpeg);}public void stopped(){if(activeImageRequest)cancel(true);}});
        pip=new PipController(this,root,scene,new PipController.Listener(){public void stop(){cancel(true);}public void status(String text){network.setText(text);}public void capture(){screen.take();}});
        role.setOnItemSelectedListener(new android.widget.AdapterView.OnItemSelectedListener(){
            public void onNothingSelected(android.widget.AdapterView<?> parent){}
            public void onItemSelected(android.widget.AdapterView<?> parent,View view,int pos,long id){String next=roles[pos];if(!CharacterCatalog.available(SelfUseActivity.this,next)){role.setSelection(Arrays.asList(roles).indexOf(config.character));network.setText(next+" 的本地资源尚未安装");return;}if(!next.equals(config.character)){saveCurrentDraft();cancel(false);if(wardrobeDialog!=null)wardrobeDialog.dismiss();config.character=next;ConfigStore.character(SelfUseActivity.this,next);displayLimit=60;history=loadHistory();input.setText(draft());partial="";restoreUnfinished();render();}runtime.select(next);}
        });
        runtime.select(config.character);scene.post(()->runtime.initialize(scene));
    }
    private void reload(){ConfigStore.importPrivateProvision(this);try{config=ConfigStore.load(this);}catch(Exception e){config=new ClientConfig();Toast.makeText(this,"本机配置读取失败，请重新填写",Toast.LENGTH_LONG).show();}if(!CharacterCatalog.available(this,config.character)){config.character=CharacterCatalog.firstAvailable(this);ConfigStore.character(this,config.character);}}
    @Override protected void onNewIntent(Intent intent){super.onNewIntent(intent);setIntent(intent);String target=notificationRole(intent);if(target!=null){role.setSelection(Arrays.asList(roles).indexOf(target));LocalNotifications.clear(this,target);return;}if(!new java.io.File(getFilesDir(),"selfuse-private.json").isFile())return;saveCurrentDraft();cancel(false);reload();history=loadHistory();input.setText(draft());restoreUnfinished();render();role.setSelection(Arrays.asList(roles).indexOf(config.character));if(runtime!=null)runtime.select(config.character);}
    private String notificationRole(Intent intent){if(intent==null||!LocalNotifications.OPEN_ROLE.equals(intent.getAction()))return null;String id=intent.getStringExtra(LocalNotifications.ROLE);intent.removeExtra(LocalNotifications.ROLE);intent.setAction(Intent.ACTION_MAIN);intent.setData(null);return id!=null&&CharacterCatalog.available(this,id)?id:null;}
    private void mobile(){String label=LocalNotifications.enabled(this)?"关闭后台回复通知":"启用后台回复通知";new AlertDialog.Builder(this).setTitle("手机功能").setItems(new String[]{"人物小窗", "屏幕截图与预览",label,"停止屏幕共享","本机记忆 / 日记"},(d,item)->{if(item==0){if(!runtime.canSpeak()){network.setText("角色尚未就绪，请稍后打开小窗");return;}getWindow().getDecorView().clearFocus();pipRequested=pip.enter();}else if(item==1)screen.show();else if(item==2){try{LocalNotifications.enable(this,!LocalNotifications.enabled(this));network.setText(LocalNotifications.enabled(this)?"回复通知已开启，需系统许可；仅后台完整回复提示，不含正文":"回复通知已关闭");}catch(Exception e){network.setText(e.getMessage());}}else if(item==3)screen.stop();else personal();}).show();}
    private ArrayList<JSONObject> loadHistory(){historyReady=false;try{ArrayList<JSONObject> list=store.recent(config.character,displayLimit);historyReady=true;return list;}catch(Exception e){Toast.makeText(this,"本机档案无法读取，暂停发送以保留原资料",Toast.LENGTH_LONG).show();return new ArrayList<>();}}
    private String draft(){try{return store.draft(config.character);}catch(Exception e){return "";}}
    private void draft(String value){try{store.draft(config.character,value);}catch(Exception e){if(network!=null)network.setText("本机草稿保存失败");}}
    private void saveCurrentDraft(){if(input!=null)draft(input.getText().length()>0?input.getText().toString():!activeQuestion.isEmpty()?activeQuestion:unfinishedQuestion);}
    private void clearUnfinished(){unfinishedId="";unfinishedQuestion="";unfinishedAnswer="";unfinishedReason="";if(unfinishedActions!=null)unfinishedActions.setVisibility(View.GONE);}
    private void restoreUnfinished(){try{JSONObject p=store.pending(config.character);if(p.optString("answer").isEmpty())return;unfinishedId=p.getString("id");unfinishedQuestion=p.getString("question");unfinishedAnswer=p.getString("answer");unfinishedReason=p.getString("reason");partial="你："+unfinishedQuestion+"\n\n"+config.character+"（未完成）："+unfinishedAnswer;input.setText("");unfinishedActions.setVisibility(View.VISIBLE);network.setText("已恢复未完成文本："+unfinishedReason+"；尚未归入聊天档案");}catch(Exception e){network.setText("待处理文本读取失败，请保留数据");}}
    private boolean saveUnfinished(){if(unfinishedAnswer.isEmpty())return false;try{store.append(config.character,unfinishedId,unfinishedQuestion,unfinishedAnswer,true,unfinishedReason);history=loadHistory();clearUnfinished();partial="";render();network.setText("已明确标记为未完成并保存在本机");return true;}catch(Exception e){network.setText("未完成文本保存失败，请勿离开："+e.getMessage());return false;}}
    private void render(){StringBuilder b=new StringBuilder();for(JSONObject m:history)b.append("user".equals(m.optString("role"))?"你：":config.character+(m.optBoolean("incomplete")?"（未完成）":"")+"：").append(m.optString("content")).append("\n\n");b.append(partial);chat.setText(b.toString());chatScroll.post(()->chatScroll.fullScroll(View.FOCUS_DOWN));if(older!=null){int count;try{count=store.count(config.character);}catch(Exception e){older.setText("本机档案暂不可用，请保留原资料");older.setEnabled(false);return;}older.setText("本机档案 "+count+" 条 · 显示 "+history.size()+" 条"+(count>history.size()?" · 查看更早":""));older.setEnabled(count>history.size());}}
    private void cancel(boolean visible){generation++;activeImageRequest=false;ApiClient old=request;request=null;if(old!=null)old.cancel();if(!activeQuestion.isEmpty()&&input!=null&&input.getText().toString().isEmpty())input.setText(activeQuestion);activeQuestion="";if(voice!=null)voice.stop();else if(runtime!=null)runtime.interrupt();if(send!=null)send.setEnabled(true);partial="";clearUnfinished();if(visible)try{store.discardPending(config.character);}catch(Exception e){network.setText("待处理文本删除失败");}if(chat!=null)render();if(visible)network.setText("已停止；未完成的回复不会自动写入对话历史，问题已保留");}
    private void submit(){submit(null);}
    private void submit(byte[] image){
        if(request!=null){if(image!=null)network.setText("当前回复尚未结束，请先停止或等待后重新取帧");return;}String question=input.getText().toString().trim();if(question.isEmpty())return;
        if(!historyReady){network.setText("档案未成功读取，暂不发送以免混入或覆盖原资料");return;}
        if(!unfinishedAnswer.isEmpty()){if(image!=null){network.setText("请先继续或保存截断回复，再重新取屏幕帧");return;}new AlertDialog.Builder(this).setMessage("有尚未保存的截断回复。放弃它并发送新问题？").setNegativeButton("返回",null).setPositiveButton("放弃并发送",(d,w)->{try{store.discardPending(config.character);clearUnfinished();submit();}catch(Exception e){network.setText("待处理文本清理失败");}}).show();return;}
        final ClientConfig snapshot;try{snapshot=ClientConfig.fromJson(config.json(true));snapshot.systemPrompt=store.persona(config.character);snapshot.imageJpeg=image;try(PersonalStore local=new PersonalStore(this)){snapshot.sharedContext=local.shared(snapshot.character);}PersonalPolicy policy=PersonalPolicy.load(this);snapshot.memoryToolsEnabled=image==null&&policy.memory&&policy.allowed(snapshot);snapshot.endpoint();ApiClient.payload(snapshot,history,question);}catch(Exception e){network.setText(e.getMessage());return;}
        activeImageRequest=image!=null;final String archivedQuestion=question+(image==null?"":"\n[本轮附屏幕截图，图像未保存在历史]");
        final String pairId=UUID.randomUUID().toString();
        final int token=++generation;final ArrayList<JSONObject> previous=new ArrayList<>(history);final ApiClient client=new ApiClient();request=client;activeQuestion=question;draft(question);send.setEnabled(false);input.setText("");partial="你："+question+"\n\n"+config.character+"：";render();network.setText("正在请求自有 API…");final StringBuilder answer=new StringBuilder();
        new Thread(()->client.execute(snapshot,previous,question,new ApiClient.Listener(){
            public void delta(String s){runOnUiThread(()->{if(token!=generation)return;answer.append(s);partial="你："+question+"\n\n"+snapshot.character+"："+answer;render();});}
            public void complete(String s){runOnUiThread(()->{if(token!=generation)return;request=null;activeImageRequest=false;activeQuestion="";send.setEnabled(true);try{PersonalPolicy policy=PersonalPolicy.load(SelfUseActivity.this);boolean requested=snapshot.memoryRequested&&policy.memory&&policy.allowed(snapshot);store.append(snapshot.character,pairId,archivedQuestion,s,false,"",requested);history=loadHistory();network.setText(requested?"文字回复完成；模型已申请本机记忆整理，尚未生成":"文字回复完成");if(requested)PersonalTasks.kick(SelfUseActivity.this);partial="";if(visible)voice.auto(s);else LocalNotifications.reply(SelfUseActivity.this,snapshot.character);}catch(Exception e){partial="你："+question+"\n\n"+snapshot.character+"（保存失败）："+s;network.setText("回复已收到，但保存失败，请勿退出");}render();});}
            public void incomplete(String s,String reason){runOnUiThread(()->{if(token!=generation)return;request=null;activeImageRequest=false;activeQuestion="";send.setEnabled(true);unfinishedId=pairId;unfinishedQuestion=archivedQuestion;unfinishedAnswer=s;unfinishedReason=reason;partial="你："+question+"\n\n"+snapshot.character+"（未完成）："+s;try{store.pending(snapshot.character,pairId,archivedQuestion,s,reason);network.setText("回复未完成："+reason+"；已暂存，可继续生成或标记保存");}catch(Exception e){network.setText("回复未完成且暂存失败，请勿退出");}render();unfinishedActions.setVisibility(View.VISIBLE);});}
            public void error(String message){runOnUiThread(()->{if(token!=generation)return;request=null;activeImageRequest=false;activeQuestion="";send.setEnabled(true);partial="";render();input.setText(question);network.setText(message);});}
        }),"selfuse-api").start();
    }
    private void voiceSettings(){VoiceSettingsDialog.show(this,new VoiceSettingsDialog.Listener(){public void saved(){voice.stop();voiceStatus.setText("语音API配置已加密保存；保存不会发起请求");}public void preview(VoiceConfig.Endpoint endpoint,String sample){voice.speak(endpoint,sample);}public void error(String message){voiceStatus.setText(message);}});}
    private void personal(){saveCurrentDraft();cancel(false);restoreUnfinished();PersonalDialogs.show(this,config.character,new PersonalDialogs.Listener(){public void changed(){}public void status(String message){network.setText(message);}});}
    private void speakLast(){for(int i=history.size()-1;i>=0;i--){JSONObject m=history.get(i);if(m.optString("role").equals("assistant")&&!m.optBoolean("incomplete")){voice.speak(m.optString("content"));return;}}voiceStatus.setText("当前角色还没有完整回复可朗读");}
    private void restartRole(){saveCurrentDraft();cancel(false);Intent recovery=new Intent(this,RecoveryActivity.class).putExtra("previous_process",android.os.Process.myPid()).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TASK);startActivity(recovery);finish();}
    private void wardrobe(){
        try{
            final String selectedRole=config.character;JSONObject saved=WardrobeCatalog.saved(this,selectedRole);LinearLayout form=column();form.setPadding(dp(12),dp(8),dp(12),dp(8));
            form.addView(text(selectedRole+" · 使用本地角色资源；收到角色回执后才保存",14));
            final Spinner cloth=outfitChoice(form,selectedRole,"cloth",saved.optString("cloth")),hair=outfitChoice(form,selectedRole,"hair",saved.optString("hair"));
            wardrobeInfo=text(appearanceStatus.getText().toString(),13);wardrobeInfo.setContentDescription("wardrobe-status");form.addView(wardrobeInfo);
            form.addView(button("恢复原场景默认外观","wardrobe-defaults",()->{if(selectedRole.equals(config.character))runtime.applyAppearance("","",true);}));
            form.addView(button("编辑此角色的自用人设","persona-open",()->persona()));
            ScrollView scroll=new ScrollView(this);scroll.addView(form);wardrobeDialog=new AlertDialog.Builder(this).setTitle("服装 / 发型").setView(scroll).setNegativeButton("关闭",null).setPositiveButton("应用并保存",null).create();
            wardrobeDialog.setOnShowListener(d->wardrobeDialog.getButton(-1).setOnClickListener(v->{if(!selectedRole.equals(config.character)){wardrobeDialog.dismiss();return;}WardrobeCatalog.Item ci=cloth==null?null:(WardrobeCatalog.Item)cloth.getSelectedItem(),hi=hair==null?null:(WardrobeCatalog.Item)hair.getSelectedItem();runtime.applyAppearance(ci==null?"":ci.id,hi==null?"":hi.id,false);}));wardrobeDialog.show();
        }catch(Exception e){network.setText("外观目录无法读取："+e.getMessage());}
    }
    private void persona(){
        final String selectedRole=config.character;LinearLayout form=column();form.setPadding(dp(12),dp(8),dp(12),dp(8));form.addView(text("自用提示词，非原厂人设。内容随本角色聊天请求发送到你配置的API；留空使用通用陪伴模板。",13));EditText prompt=new EditText(this);prompt.setTextColor(Color.WHITE);prompt.setMinLines(5);prompt.setGravity(Gravity.TOP);prompt.setContentDescription("persona-prompt");prompt.setText(store.persona(selectedRole));form.addView(prompt);
        new AlertDialog.Builder(this).setTitle(selectedRole+" · 自用人设").setView(form).setNegativeButton("取消",null).setPositiveButton("保存",(d,w)->{try{String value=prompt.getText().toString();if(value.getBytes(java.nio.charset.StandardCharsets.UTF_8).length>16000)throw new Exception("人设不能超过16000 UTF-8字节");store.persona(selectedRole,value);network.setText("此角色自用人设已保存，下一次发送使用");}catch(Exception e){network.setText("人设保存失败："+e.getMessage());}}).show();
    }
    private Spinner outfitChoice(LinearLayout form,String selectedRole,String kind,String selected)throws Exception {
        WardrobeCatalog.Item[] items=WardrobeCatalog.items(this,selectedRole,kind);form.addView(text(kind.equals("cloth")?"服装":"发型",14));if(items.length==0){form.addView(text("此角色没有独立发型项",13));return null;}
        Spinner s=new Spinner(this);s.setContentDescription("wardrobe-"+kind);s.setAdapter(new ArrayAdapter<WardrobeCatalog.Item>(this,android.R.layout.simple_spinner_dropdown_item,items){public boolean areAllItemsEnabled(){return false;}public boolean isEnabled(int position){return items[position].available;}});int pos=0;for(int i=0;i<items.length;i++)if(items[i].id.equals(selected))pos=i;s.setSelection(pos);form.addView(s);return s;
    }
    private EditText field(LinearLayout parent,String label,String value,boolean secret){parent.addView(text(label,14));EditText e=new EditText(this);e.setTextColor(Color.WHITE);e.setSingleLine(true);e.setText(value);e.setContentDescription("config-"+label);if(secret)e.setInputType(InputType.TYPE_CLASS_TEXT|InputType.TYPE_TEXT_VARIATION_PASSWORD);parent.addView(e);return e;}
    private Spinner choice(LinearLayout parent,String label,String value,String[] values){parent.addView(text(label,14));Spinner s=new Spinner(this);s.setAdapter(new ArrayAdapter<String>(this,android.R.layout.simple_spinner_dropdown_item,values));int i=Arrays.asList(values).indexOf(value);s.setSelection(Math.max(i,0));parent.addView(s);return s;}
    private void settings(){
        cancel(false);restoreUnfinished();ScrollView sc=new ScrollView(this);LinearLayout form=column();form.setPadding(dp(12),dp(8),dp(12),dp(8));form.setBackgroundColor(Color.rgb(30,31,40));sc.addView(form);
        EditText base=field(form,"API 基础地址",config.base,false),model=field(form,"模型",config.model,false),key=field(form,"API Key（仅本机加密保存）",config.key,true);
        Spinner protocol=choice(form,"思考协议",config.protocol,new String[]{"default","deepseek","openai"}),mode=choice(form,"思考模式",config.mode,new String[]{"default","on","off"}),effort=choice(form,"思考强度",config.effort,new String[]{"default","minimal","low","medium","high","xhigh"});
        EditText maximum=field(form,"最大输出 Token",String.valueOf(config.maxTokens),false),turns=field(form,"上下文轮数",String.valueOf(config.contextTurns),false),budget=field(form,"上下文文本预算（UTF-8 字节）",String.valueOf(config.budgetBytes),false),temperature=field(form,"温度（协议允许时发送）",String.valueOf(config.temperature),false);
        CheckBox stream=new CheckBox(this);stream.setTextColor(Color.WHITE);stream.setText("流式回复");stream.setChecked(config.stream);form.addView(stream);
        form.addView(button("读取此地址＋模型已保存配置","config-load-profile",()->{try{ClientConfig p=ConfigStore.profile(this,base.getText().toString(),model.getText().toString());key.setText(p.key);protocol.setSelection(Arrays.asList(new String[]{"default","deepseek","openai"}).indexOf(p.protocol));mode.setSelection(Arrays.asList(new String[]{"default","on","off"}).indexOf(p.mode));effort.setSelection(Math.max(0,Arrays.asList(new String[]{"default","minimal","low","medium","high","xhigh"}).indexOf(p.effort)));maximum.setText(String.valueOf(p.maxTokens));turns.setText(String.valueOf(p.contextTurns));budget.setText(String.valueOf(p.budgetBytes));temperature.setText(String.valueOf(p.temperature));stream.setChecked(p.stream);}catch(Exception e){Toast.makeText(this,"配置读取失败",Toast.LENGTH_SHORT).show();}}));
        AlertDialog dialog=new AlertDialog.Builder(this).setTitle("自有 API · 按地址＋模型保存").setView(sc).setNegativeButton("取消",null).setPositiveButton("保存",null).create();dialog.setOnShowListener(d->dialog.getButton(-1).setOnClickListener(v->{try{ClientConfig next=ClientConfig.fromJson(config.json(false));next.base=base.getText().toString().trim();next.model=model.getText().toString().trim();next.key=key.getText().toString();next.protocol=protocol.getSelectedItem().toString();next.mode=mode.getSelectedItem().toString();next.effort=effort.getSelectedItem().toString();next.maxTokens=Integer.parseInt(maximum.getText().toString());next.contextTurns=Integer.parseInt(turns.getText().toString());next.budgetBytes=Integer.parseInt(budget.getText().toString());next.temperature=Double.parseDouble(temperature.getText().toString());next.stream=stream.isChecked();ConfigStore.save(this,next);config=next;PersonalTasks.schedule(this,false);network.setText("自有 API 配置已保存；自动任务另按已确认策略处理");dialog.dismiss();}catch(Exception e){Toast.makeText(this,e.getMessage(),Toast.LENGTH_LONG).show();}}));dialog.show();
    }
    @Override protected void onStart(){super.onStart();if(runtime!=null)runtime.lifecycle("onStart");}
    @Override protected void onResume(){super.onResume();visible=true;if(runtime!=null)runtime.lifecycle("onResume");PersonalTasks.kick(this);}
    @Override protected void onPause(){if(voice!=null)voice.finishRecording(false);if(runtime!=null&&!isInPictureInPictureMode()&&!pipRequested)runtime.lifecycle("onPause");super.onPause();}
    @Override protected void onStop(){visible=false;saveCurrentDraft();if(voice!=null)voice.stop();if(runtime!=null){runtime.lifecycle("onPause");runtime.lifecycle("onStop");}super.onStop();}
    @Override protected void onDestroy(){cancel(false);if(voice!=null)voice.close();if(screen!=null)screen.close();if(pip!=null)pip.close();if(runtime!=null)runtime.detach();if(store!=null)store.close();super.onDestroy();}
    @Override public void onWindowFocusChanged(boolean focus){super.onWindowFocusChanged(focus);if(runtime!=null)runtime.windowFocus(focus||isInPictureInPictureMode()||pipRequested);}
    @Override public void onPictureInPictureModeChanged(boolean mode,Configuration c){super.onPictureInPictureModeChanged(mode,c);pipRequested=false;if(pip!=null)pip.changed(mode);if(mode&&runtime!=null){runtime.lifecycle("onResume");runtime.windowFocus(true);}}
    @Override protected void onActivityResult(int requestCode,int resultCode,Intent data){super.onActivityResult(requestCode,resultCode,data);if(requestCode==43&&screen!=null)screen.result(resultCode,data);}
    @Override public void onConfigurationChanged(Configuration c){super.onConfigurationChanged(c);if(runtime!=null)runtime.configuration(c);}
}
