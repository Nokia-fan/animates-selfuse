package local.animates.originalui;
import android.app.*;import android.widget.*;import local.animates.selfuse.*;import org.json.*;

/** Original Android outfits through the existing acknowledged native transaction. */
public final class OriginalAppearance {
    private final Activity activity;private final NativeRuntime runtime;private final String role;
    private SettingsPage dialog;private TextView status;
    public OriginalAppearance(Activity a,NativeRuntime r,String id){activity=a;runtime=r;role=id;}
    public void show()throws Exception{
        JSONObject saved=WardrobeCatalog.saved(activity,role);LinearLayout form=new LinearLayout(activity);form.setOrientation(LinearLayout.VERTICAL);int pad=(int)(16*activity.getResources().getDisplayMetrics().density);form.setPadding(pad,pad,pad,pad);
        TextView help=new TextView(activity);help.setText("使用本机 Android 角色资源；收到原生成功回执后才保存。缺少资源的项目不可选。");form.addView(help);
        Spinner cloth=choice(form,"cloth",saved.optString("cloth")),hair=choice(form,"hair",saved.optString("hair"));status=new TextView(activity);status.setContentDescription("wardrobe-status");status.setText("等待选择");form.addView(status);
        Button restore=new Button(activity);restore.setText("恢复原场景默认外观");restore.setOnClickListener(v->runtime.applyAppearance("","",true));form.addView(restore);
        ScrollView scroll=new ScrollView(activity);scroll.addView(form);dialog=new SettingsPage.Builder(activity).setTitle(OriginalCharacterData.name(activity,role)+" · 服装 / 发型").setView(scroll).setNegativeButton("关闭",null).setPositiveButton("应用并保存",null).create();
        dialog.setOnShowListener(d->dialog.getButton(-1).setOnClickListener(v->{WardrobeCatalog.Item c=cloth==null?null:(WardrobeCatalog.Item)cloth.getSelectedItem(),h=hair==null?null:(WardrobeCatalog.Item)hair.getSelectedItem();runtime.applyAppearance(c==null?"":c.id,h==null?"":h.id,false);}));dialog.show();
    }
    private Spinner choice(LinearLayout form,String kind,String saved)throws Exception{
        TextView title=new TextView(activity);title.setText(kind.equals("cloth")?"服装":"发型");form.addView(title);WardrobeCatalog.Item[] items=WardrobeCatalog.items(activity,role,kind);if(items.length==0){TextView empty=new TextView(activity);empty.setText("此角色没有独立发型项");form.addView(empty);return null;}
        Spinner spinner=new Spinner(activity);spinner.setContentDescription("wardrobe-"+kind);spinner.setAdapter(new ArrayAdapter<WardrobeCatalog.Item>(activity,android.R.layout.simple_spinner_dropdown_item,items){public boolean areAllItemsEnabled(){return false;}public boolean isEnabled(int index){return items[index].available;}});
        for(int i=0;i<items.length;i++)if(items[i].id.equals(saved))spinner.setSelection(i);form.addView(spinner);return spinner;
    }
    public void status(String text,boolean busy){
        if(status!=null)status.setText(text);
        if(dialog!=null&&dialog.isShowing()){
            dialog.getButton(-1).setEnabled(!busy);
            dialog.refresh();
        }
    }
    public void close(){if(dialog!=null)dialog.dismiss();}
}
