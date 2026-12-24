package local.animates.selfuse;

import android.app.*;
import android.content.*;
import android.graphics.*;
import android.media.projection.MediaProjectionManager;
import android.os.*;
import android.widget.*;

/** Explicit system consent, local preview, then a separate user action to send one frame. */
public final class ScreenController {
    public interface Listener {void status(String text);void send(byte[] jpeg,String question);void stopped();}
    private final Activity activity;private final Listener listener;private final Handler ui=new Handler(Looper.getMainLooper());
    private ScreenCaptureService service;private boolean bound,closed;private int generation;private AlertDialog preview;
    public ScreenController(Activity a,Listener l){activity=a;listener=l;}
    private final ServiceConnection connection=new ServiceConnection(){
        @Override public void onServiceConnected(ComponentName name,IBinder binder){if(closed)return;service=((ScreenCaptureService.LocalBinder)binder).service();int token=generation;ready(token,SystemClock.elapsedRealtime()+5000);monitor(service,false);}
        @Override public void onServiceDisconnected(ComponentName name){service=null;generation++;if(preview!=null)preview.dismiss();listener.stopped();listener.status("屏幕服务已断开，请重新授权");}
    };
    private void monitor(ScreenCaptureService source,boolean previouslyActive){if(closed||source!=service)return;boolean running=source.active();if(!running&&(previouslyActive||source.status().contains("失败")||source.status().contains("已停止"))){stop();return;}ui.postDelayed(()->monitor(source,previouslyActive||running),400);}
    private void ready(int token,long end){if(closed||token!=generation)return;if(service!=null&&service.active()){listener.status(service.status());return;}if(SystemClock.elapsedRealtime()<end)ui.postDelayed(()->ready(token,end),100);else listener.status(service==null?"屏幕服务未连接":service.status());}
    public void show(){
        if(service!=null&&service.active()){new AlertDialog.Builder(activity).setTitle("屏幕授权会话").setMessage("可取一张新帧在本机预览；预览中再明确发送给当前聊天模型。小窗的相机按钮可在其他应用上取帧。不会持续上传画面。").setNeutralButton("停止共享",(d,w)->stop()).setNegativeButton("关闭",null).setPositiveButton("取新帧预览",(d,w)->take()).show();return;}
        new AlertDialog.Builder(activity).setTitle("让角色看一张屏幕截图").setMessage("下一步由系统选择允许共享的应用或屏幕。取帧先在本机预览，只有点发送才上传给你配置的聊天模型；模型需支持图片。可随时从系统状态或应用停止共享。").setNegativeButton("取消",null).setPositiveButton("请求系统授权",(d,w)->{stop();activity.startActivityForResult(activity.getSystemService(MediaProjectionManager.class).createScreenCaptureIntent(),43);}).show();
    }
    public void result(int code,Intent data){
        if(code!=Activity.RESULT_OK||data==null){listener.status("未获得屏幕授权，未取帧或上传");return;}generation++;
        try{Intent start=new Intent(activity,ScreenCaptureService.class).setAction(ScreenCaptureService.START).putExtra(ScreenCaptureService.RESULT,code).putExtra(ScreenCaptureService.CONSENT,data);activity.startForegroundService(start);bound=activity.bindService(new Intent(activity,ScreenCaptureService.class),connection,Context.BIND_AUTO_CREATE);if(!bound)throw new IllegalStateException("Bind failed");listener.status("正在启动屏幕授权会话；尚未上传画面");}
        catch(Exception e){stop();listener.status("屏幕会话无法启动，请重新获取系统授权");}
    }
    public void take(){
        ScreenCaptureService source=service;if(source==null||!source.active()){listener.status("请先在手机功能中获取屏幕授权");return;}final int token=++generation;final String session=source.session();listener.status("等待一张新的屏幕帧…");
        source.requestFrame(new ScreenCaptureService.FrameListener(){
            public void frame(String id,byte[] jpeg,int width,int height){if(closed||token!=generation||source!=service||!source.active()||!session.equals(id))return;
                if(activity.isInPictureInPictureMode())activity.startActivity(new Intent(activity,SelfUseActivity.class).addFlags(Intent.FLAG_ACTIVITY_REORDER_TO_FRONT|Intent.FLAG_ACTIVITY_SINGLE_TOP));
                ui.postDelayed(()->{if(!closed&&token==generation&&source==service&&source.active())preview(jpeg,source,session);},300);
            }
            public void error(String text){if(!closed&&token==generation)listener.status(text);}
        });
    }
    private void preview(byte[] jpeg,ScreenCaptureService source,String session){
        if(preview!=null)preview.dismiss();Bitmap bitmap=BitmapFactory.decodeByteArray(jpeg,0,jpeg.length);if(bitmap==null){listener.status("截图无法预览，未发送");return;}
        LinearLayout form=new LinearLayout(activity);form.setOrientation(LinearLayout.VERTICAL);TextView explanation=new TextView(activity);explanation.setText("这一帧仅在本机，点发送后交给当前聊天模型；图像不会存入聊天历史。停止共享后此帧不可再发送。");form.addView(explanation);
        ImageView image=new ImageView(activity);image.setContentDescription("screen-preview-image");image.setImageBitmap(bitmap);image.setAdjustViewBounds(true);image.setMaxHeight((int)(activity.getResources().getDisplayMetrics().heightPixels*.45));form.addView(image);
        EditText question=new EditText(activity);question.setText("请描述这张屏幕截图中可见的内容。");question.setContentDescription("screen-question");form.addView(question);ScrollView scroll=new ScrollView(activity);scroll.addView(form);
        preview=new AlertDialog.Builder(activity).setTitle("屏幕截图 · 本机预览").setView(scroll).setNegativeButton("丢弃",null).setPositiveButton("发送给当前模型",null).create();AlertDialog dialog=preview;
        dialog.setOnShowListener(d->dialog.getButton(-1).setOnClickListener(v->{if(closed||source!=service||!source.active()||!session.equals(source.session())){listener.status("屏幕会话已停止，此帧未发送，请重新授权");dialog.dismiss();return;}String text=question.getText().toString().trim();if(text.isEmpty()){question.setError("请填写问题");return;}listener.send(jpeg,text);dialog.dismiss();}));dialog.setOnDismissListener(d->{image.setImageDrawable(null);bitmap.recycle();if(preview==dialog)preview=null;});dialog.show();listener.status("截图已在本机预览，尚未发送模型");
    }
    public void stop(){generation++;if(preview!=null)preview.dismiss();if(service!=null)service.end();service=null;if(bound){try{activity.unbindService(connection);}catch(Exception ignored){}bound=false;}activity.stopService(new Intent(activity,ScreenCaptureService.class));listener.stopped();listener.status("屏幕共享已停止");}
    public void close(){closed=true;stop();}
}
