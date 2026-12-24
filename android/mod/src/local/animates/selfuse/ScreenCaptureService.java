package local.animates.selfuse;

import android.app.*;
import android.content.*;
import android.content.pm.ServiceInfo;
import android.graphics.*;
import android.hardware.display.*;
import android.media.*;
import android.media.projection.*;
import android.os.*;
import android.view.WindowManager;
import java.io.ByteArrayOutputStream;
import java.util.UUID;

/** Staged private, user-started projection. Captures one fresh JPEG on request, never uploads. */
public final class ScreenCaptureService extends Service {
    public static final String START="local.animates.selfuse.SCREEN_START",STOP="local.animates.selfuse.SCREEN_STOP";
    public static final String RESULT="projection_result",CONSENT="projection_consent";
    private static final String CHANNEL="selfuse_screen";private static final int NOTICE=4201;
    public interface FrameListener {void frame(String session,byte[] jpeg,int width,int height);void error(String message);}
    public final class LocalBinder extends Binder {public ScreenCaptureService service(){return ScreenCaptureService.this;}}
    private final LocalBinder binder=new LocalBinder();private final Handler main=new Handler(Looper.getMainLooper());
    private HandlerThread thread;private Handler worker;private MediaProjection projection;private VirtualDisplay display;private ImageReader reader;
    private volatile boolean closed,active,starting;private volatile String status="等待系统屏幕授权";private final String session=UUID.randomUUID().toString();
    private FrameListener pending;private long afterTimestamp;private int width,height,density;private boolean visible=true;
    @Override public void onCreate(){super.onCreate();thread=new HandlerThread("selfuse-screen");thread.start();worker=new Handler(thread.getLooper());}
    @Override public IBinder onBind(Intent intent){return binder;}
    public boolean active(){return active&&!closed;}public String session(){return session;}public String status(){return status;}
    private void foreground(){
        NotificationManager manager=getSystemService(NotificationManager.class);manager.createNotificationChannel(new NotificationChannel(CHANNEL,"屏幕共享状态",NotificationManager.IMPORTANCE_LOW));
        PendingIntent stop=PendingIntent.getService(this,NOTICE,new Intent(this,ScreenCaptureService.class).setAction(STOP),PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT);
        Notification n=new Notification.Builder(this,CHANNEL).setSmallIcon(android.R.drawable.ic_menu_view).setContentTitle("Animates 屏幕授权会话").setContentText("仅在你请求时取一帧；点击停止结束共享").setOngoing(true).setVisibility(Notification.VISIBILITY_PRIVATE).addAction(new Notification.Action.Builder(android.R.drawable.ic_menu_close_clear_cancel,"停止共享",stop).build()).build();
        startForeground(NOTICE,n,ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION);
    }
    @Override public int onStartCommand(Intent intent,int flags,int startId){
        if(intent==null||STOP.equals(intent.getAction())){end();return START_NOT_STICKY;}
        if(!START.equals(intent.getAction())){status="未识别的屏幕会话操作";stopSelf();return START_NOT_STICKY;}
        if(active||starting||projection!=null){status="屏幕会话已存在，请先停止再重新授权";return START_NOT_STICKY;}
        int result=intent.getIntExtra(RESULT,Activity.RESULT_CANCELED);Intent consent=intent.getParcelableExtra(CONSENT);
        if(result!=Activity.RESULT_OK||consent==null){status="没有获得系统屏幕授权";stopSelf();return START_NOT_STICKY;}
        try{starting=true;foreground();worker.post(()->startProjection(result,consent));}catch(Exception e){starting=false;status="屏幕前台服务启动失败";stopSelf();}return START_NOT_STICKY;
    }
    private void startProjection(int result,Intent consent){
        if(closed)return;
        try{
            projection=getSystemService(MediaProjectionManager.class).getMediaProjection(result,consent);
            if(projection==null)throw new IllegalStateException("No projection");
            projection.registerCallback(new MediaProjection.Callback(){
                @Override public void onStop(){active=false;status="系统已结束屏幕共享";failPending(status);main.post(()->end());}
                @Override public void onCapturedContentResize(int w,int h){if(active&&!closed)resize(w,h);}
                @Override public void onCapturedContentVisibilityChanged(boolean value){visible=value;if(!value)failPending("共享窗口当前不可见，请显示该窗口后重试");}
            },worker);
            Rect bounds=getSystemService(WindowManager.class).getMaximumWindowMetrics().getBounds();density=getResources().getConfiguration().densityDpi;dimensions(bounds.width(),bounds.height());
            reader=createReader();display=projection.createVirtualDisplay("Animates authorized screen",width,height,density,DisplayManager.VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR,reader.getSurface(),null,worker);
            active=true;starting=false;status="屏幕会话已启动；尚未取帧或发送到模型";
        }catch(Exception e){starting=false;active=false;status="屏幕会话启动失败，请重新获取系统授权";failPending(status);main.post(()->stopSelf());}
    }
    private void dimensions(int w,int h){if(w<=0||h<=0)throw new IllegalArgumentException("Invalid dimensions");double scale=Math.min(1.0,1280.0/Math.max(w,h));width=Math.max(1,(int)Math.round(w*scale));height=Math.max(1,(int)Math.round(h*scale));}
    private ImageReader createReader(){ImageReader next=ImageReader.newInstance(width,height,PixelFormat.RGBA_8888,2);next.setOnImageAvailableListener(this::available,worker);return next;}
    private void resize(int w,int h){
        try{int oldW=width,oldH=height;dimensions(w,h);if(oldW==width&&oldH==height)return;failPending("屏幕尺寸变化，请重新取帧");ImageReader old=reader;reader=createReader();display.resize(width,height,density);display.setSurface(reader.getSurface());if(old!=null)old.close();}
        catch(Exception e){status="共享窗口尺寸更新失败，请重新授权";active=false;main.post(()->stopSelf());}
    }
    /** Drains the previous image, then waits for a strictly newer source timestamp. */
    public void requestFrame(FrameListener listener){if(closed){main.post(()->listener.error("屏幕共享已停止"));return;}boolean posted=worker.post(()->{
        if(closed||!active||reader==null){main.post(()->listener.error(status));return;}if(!visible){main.post(()->listener.error("共享窗口当前不可见"));return;}
        failPending("新的取帧请求替代了上一次请求");
        try(Image latest=reader.acquireLatestImage()){if(latest!=null)afterTimestamp=Math.max(afterTimestamp,latest.getTimestamp());}
        catch(Exception e){main.post(()->listener.error("读取屏幕帧失败，请重新授权"));return;}
        pending=listener;worker.postDelayed(()->{if(pending==listener)failPending("没有收到新的屏幕帧，请显示共享窗口后重试");},10000);
    });if(!posted)main.post(()->listener.error("屏幕共享已停止"));}
    private void failPending(String message){FrameListener listener=pending;pending=null;if(listener!=null)main.post(()->listener.error(message));}
    private void available(ImageReader source){
        if(source!=reader)return;
        try(Image image=source.acquireLatestImage()){
            if(image==null)return;long timestamp=image.getTimestamp();
            if(closed||!active||source!=reader||!visible||pending==null||timestamp<=afterTimestamp){afterTimestamp=Math.max(afterTimestamp,timestamp);return;}
            afterTimestamp=timestamp;Image.Plane plane=image.getPlanes()[0];int stride=plane.getPixelStride();if(stride!=4||plane.getRowStride()%4!=0)throw new IllegalStateException("Unsupported image layout");
            byte[] bytes;int w=image.getWidth(),h=image.getHeight();Bitmap bitmap=Bitmap.createBitmap(w,h,Bitmap.Config.ARGB_8888);
            try{java.nio.ByteBuffer data=plane.getBuffer().duplicate(),compact=java.nio.ByteBuffer.allocateDirect(w*h*4);int origin=data.position(),limit=data.limit();for(int row=0;row<h;row++){int offset=origin+row*plane.getRowStride();if(offset+w*4>limit)throw new IllegalStateException("Incomplete image row");data.limit(limit);data.position(offset);data.limit(offset+w*4);compact.put(data);}compact.flip();bitmap.copyPixelsFromBuffer(compact);ByteArrayOutputStream out=new ByteArrayOutputStream();if(!bitmap.compress(Bitmap.CompressFormat.JPEG,80,out))throw new IllegalStateException("Encode failed");bytes=out.toByteArray();if(bytes.length>2*1024*1024)throw new IllegalStateException("Frame too large");}finally{bitmap.recycle();}
            FrameListener listener=pending;pending=null;main.post(()->{if(!closed&&active)listener.frame(session,bytes,w,h);else listener.error("屏幕共享已结束，此帧已丢弃");});
        }catch(IllegalStateException ignored){failPending("屏幕帧不可用，请重新取帧或授权");}catch(Exception e){failPending("屏幕帧转换失败");}
    }
    private void release(){failPending("屏幕共享已停止");if(display!=null){try{display.release();}catch(Exception ignored){}display=null;}if(reader!=null){try{reader.close();}catch(Exception ignored){}reader=null;}if(projection!=null){try{projection.stop();}catch(Exception ignored){}projection=null;}}
    public void end(){if(closed)return;closed=true;active=false;status="屏幕共享已停止";stopForeground(STOP_FOREGROUND_REMOVE);worker.post(this::release);stopSelf();}
    @Override public void onDestroy(){end();worker.post(()->{release();thread.quitSafely();});super.onDestroy();}
}
