package local.animates.originalui;

import android.app.Activity;
import android.content.DialogInterface;
import android.graphics.Bitmap;
import android.graphics.drawable.BitmapDrawable;
import android.text.InputType;
import android.view.View;
import android.view.ViewGroup;
import android.widget.*;
import java.util.LinkedHashMap;
import java.util.Map;

/** Page state adapter. Legacy form controls are detached models; only shipped Compose is rendered. */
public final class SettingsPage implements DialogInterface {
    private static final java.util.concurrent.atomic.AtomicInteger pageIds=new java.util.concurrent.atomic.AtomicInteger();
    final int compositionKey=0x2e8a0000+pageIds.incrementAndGet();
    private final OriginalUiActivity activity;
    private final Map<Integer,Button> buttons=new LinkedHashMap<>();
    private final Builder model;
    private OnShowListener onShow;
    private OnDismissListener onDismiss;
    private boolean showing;
    private Object scrollState;

    private SettingsPage(Builder model) {
        this.model=model;
        activity=(OriginalUiActivity)model.activity;
    }

    public static final class Builder {
        private final Activity activity;
        private String title="",message;
        private View content;
        private CharSequence[] items;
        private OnClickListener selection;
        private boolean sheet;
        private final Map<Integer,String> labels=new LinkedHashMap<>();
        private final Map<Integer,OnClickListener> actions=new LinkedHashMap<>();
        public Builder(Activity activity){this.activity=activity;}
        public Builder setTitle(String value){title=value;return this;}
        public Builder setMessage(String value){message=value;return this;}
        public Builder setView(View value){content=value;return this;}
        public Builder setItems(CharSequence[] value,OnClickListener action){items=value;selection=action;return this;}
        public Builder setSheet(){sheet=true;return this;}
        private Builder action(int key,String label,OnClickListener listener){labels.put(key,label);actions.put(key,listener);return this;}
        public Builder setNegativeButton(String label,OnClickListener listener){return action(BUTTON_NEGATIVE,label,listener);}
        public Builder setPositiveButton(String label,OnClickListener listener){return action(BUTTON_POSITIVE,label,listener);}
        public Builder setNeutralButton(String label,OnClickListener listener){return action(BUTTON_NEUTRAL,label,listener);}
        public SettingsPage create(){return new SettingsPage(this);}
        public SettingsPage show(){SettingsPage form=create();form.show();return form;}
    }

    public static <T> Spinner choice(Activity activity,T[] options){
        Spinner spinner=new Spinner(activity);
        spinner.setAdapter(new ArrayAdapter<T>(activity,android.R.layout.simple_spinner_item,options));
        return spinner;
    }

    public void show(){
        if(showing)return;
        for(Map.Entry<Integer,String> entry:model.labels.entrySet()){
            int key=entry.getKey();
            Button button=new Button(activity);
            button.setText(entry.getValue());
            button.setOnClickListener(v->{
                dismiss();
                OnClickListener action=model.actions.get(key);
                if(action!=null)action.onClick(this,key);
            });
            buttons.put(key,button);
        }
        showing=true;
        activity.showSettingsPage(this);
        if(onShow!=null)onShow.onShow(this);
    }

    void compose(OriginalSettingFields fields,Object composer)throws Exception{
        String title=model.title.isEmpty()?"确认":model.title;
        OriginalSettingFields.Content content=body->{
            if(model.message!=null)fields.label(model.message,"",body);
            if(model.content!=null)render(model.content,"",fields,body);
            if(model.items!=null)for(int i=0;i<model.items.length;i++){
                int row=i;
                fields.button(model.items[row].toString(),"",true,()->{
                    dismiss();
                    model.selection.onClick(this,row);
                },body);
            }
            for(Map.Entry<Integer,Button> entry:buttons.entrySet()){
                Button button=entry.getValue();
                fields.action(button.getText().toString(),id(button),entry.getKey()==BUTTON_POSITIVE,
                    button.isEnabled(),()->{if(button.isEnabled())button.performClick();refresh();},body);
            }
        };
        if(scrollState==null)scrollState=fields.newScrollState();
        if(isSheet())fields.sheet(title,this::dismiss,content,scrollState,composer);
        else fields.page(title,this::dismiss,content,scrollState,composer);
    }
    boolean isSheet(){return model.sheet;}

    private static String id(View view){
        CharSequence value=view.getContentDescription();
        return value==null?"":value.toString();
    }
    private static boolean labelsInput(View view){
        return view.getClass()==TextView.class && id(view).isEmpty();
    }
    private void render(View view,String label,OriginalSettingFields fields,Object composer)throws Exception{
        if(view instanceof EditText){
            EditText editor=(EditText)view;
            int type=editor.getInputType();
            int variation=type&InputType.TYPE_MASK_VARIATION;
            boolean password=(type&InputType.TYPE_MASK_CLASS)==InputType.TYPE_CLASS_TEXT &&
                (variation==InputType.TYPE_TEXT_VARIATION_PASSWORD || variation==InputType.TYPE_TEXT_VARIATION_WEB_PASSWORD);
            boolean multi=(type&InputType.TYPE_TEXT_FLAG_MULTI_LINE)!=0 || editor.getMinLines()>1;
            fields.text(label,editor.getText().toString(),id(editor),password,multi,value->{
                if(!value.contentEquals(editor.getText())){editor.setText(value);refresh();}
            },composer);
            if(editor.getError()!=null)fields.label(editor.getError().toString(),"",composer);
        }else if(view instanceof CompoundButton){
            CompoundButton button=(CompoundButton)view;
            fields.toggle(button.getText().toString(),id(button),button.isChecked(),button.isEnabled(),checked->{
                button.setChecked(checked);
                refresh();
            },composer);
        }else if(view instanceof Button){
            Button button=(Button)view;
            fields.button(button.getText().toString(),id(button),button.isEnabled(),()->{
                if(button.isEnabled())button.performClick();
                refresh();
            },composer);
        }else if(view instanceof Spinner){
            Spinner spinner=(Spinner)view;
            Object selected=spinner.getSelectedItem();
            fields.select(label,selected==null?"":selected.toString(),id(spinner),spinner.isEnabled(),
                ()->choose(label,spinner),composer);
        }else if(view instanceof TextView){
            fields.label(((TextView)view).getText().toString(),id(view),composer);
        }else if(view instanceof ImageView){
            ImageView preview=(ImageView)view;
            if(preview.getDrawable() instanceof BitmapDrawable)image(preview,composer);
        }else if(view instanceof ViewGroup){
            ViewGroup group=(ViewGroup)view;
            for(int i=0;i<group.getChildCount();i++){
                View child=group.getChildAt(i);
                if(labelsInput(child)&&i+1<group.getChildCount()){
                    View next=group.getChildAt(i+1);
                    if(next instanceof EditText || next instanceof Spinner){
                        render(next,((TextView)child).getText().toString(),fields,composer);
                        i++;
                        continue;
                    }
                }
                render(child,"",fields,composer);
            }
        }
    }

    private void image(ImageView preview,Object composer)throws Exception{
        Bitmap bitmap=((BitmapDrawable)preview.getDrawable()).getBitmap();
        OriginalAbi abi=new OriginalAbi(activity.getClassLoader());
        Object src=abi.make("u3.e",bitmap);
        long size=((long)bitmap.getWidth()<<32)|(bitmap.getHeight()&0xffffffffL);
        Object painter=abi.make("androidx.compose.ui.graphics.painter.BitmapPainter",src,size);
        String layout="androidx.compose.foundation.layout.b";
        Object modifier=abi.call(layout,"c",new String[]{"n3.q","float"},abi.field("n3.n","b"),1f);
        float height=preview.getMaxHeight()/activity.getResources().getDisplayMetrics().density;
        modifier=abi.call(layout,"d",new String[]{"n3.q","float"},modifier,height);
        abi.call("s1.m","c",new String[]{"y3.a","java.lang.String","n3.q","n3.d","l4.i","float","u3.k","x2.g0","int","int"},
            painter,id(preview),modifier,abi.field("n3.b","e"),abi.field("l4.h","b"),1f,null,composer,0,0);
    }

    private void choose(String label,Spinner spinner){
        SpinnerAdapter adapter=spinner.getAdapter();
        String[] labels=new String[adapter.getCount()];
        for(int i=0;i<labels.length;i++)labels[i]=adapter.getItem(i).toString();
        new Builder(activity).setTitle(label).setItems(labels,(dialog,position)->{
            if(position!=spinner.getSelectedItemPosition()){
                spinner.setSelection(position);
                AdapterView.OnItemSelectedListener listener=spinner.getOnItemSelectedListener();
                if(listener!=null)listener.onItemSelected(spinner,null,position,adapter.getItemId(position));
                refresh();
            }
        }).show();
    }

    public void refresh(){if(showing)activity.refreshSettingsPage();}
    public Button getButton(int which){return buttons.get(which);}
    public void setOnShowListener(OnShowListener listener){onShow=listener;}
    public void setOnDismissListener(OnDismissListener listener){onDismiss=listener;}
    public boolean isShowing(){return showing;}
    @Override public void cancel(){dismiss();}
    @Override public void dismiss(){
        if(!showing)return;
        showing=false;
        activity.closeSettingsPage(this);
        if(onDismiss!=null)onDismiss.onDismiss(this);
    }
}
