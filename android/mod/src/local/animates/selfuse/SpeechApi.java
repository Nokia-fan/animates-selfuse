package local.animates.selfuse;

import java.io.*;
import java.net.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.util.UUID;
import org.json.*;

/** Compatible /audio/speech and /audio/transcriptions, explicitly user configured. */
public final class SpeechApi {
    private volatile boolean cancelled;private volatile HttpURLConnection connection;
    public void cancel(){cancelled=true;HttpURLConnection c=connection;if(c!=null)c.disconnect();}
    private HttpURLConnection open(VoiceConfig.Endpoint cfg,String kind)throws Exception {
        if(cancelled)throw new InterruptedIOException("已取消");if(!cfg.enabled)throw new Exception(kind.equals("tts")?"请先在语音设置启用TTS API":"请先在语音设置启用STT API");
        HttpURLConnection c=(HttpURLConnection)new URL(cfg.url(kind)).openConnection();connection=c;c.setInstanceFollowRedirects(false);c.setConnectTimeout(15000);c.setReadTimeout(90000);c.setRequestMethod("POST");c.setDoOutput(true);if(!cfg.key.isEmpty())c.setRequestProperty("Authorization","Bearer "+cfg.key);return c;
    }
    private byte[] response(HttpURLConnection c,int limit)throws Exception {
        int code=c.getResponseCode();if(code<200||code>=300)throw new Exception("语音API请求失败（HTTP "+code+"）");
        try(InputStream in=c.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){byte[] b=new byte[8192];int n;while((n=in.read(b))!=-1){if(cancelled)throw new InterruptedIOException("已取消");if(out.size()+n>limit)throw new Exception("语音API响应超过大小限制");out.write(b,0,n);}return out.toByteArray();}
    }
    public Audio synthesize(VoiceConfig.Endpoint cfg,String text)throws Exception {
        try{
            if(text.trim().isEmpty()||text.length()>3000)throw new Exception("单次朗读文本须为1–3000字符");HttpURLConnection c=open(cfg,"tts");c.setRequestProperty("Content-Type","application/json; charset=utf-8");c.setRequestProperty("Accept","audio/wav,application/octet-stream");
            byte[] body=new JSONObject().put("model",cfg.model).put("input",text).put("voice",cfg.voice).put("response_format",cfg.format).put("speed",cfg.speed).toString().getBytes(StandardCharsets.UTF_8);c.setFixedLengthStreamingMode(body.length);try(OutputStream out=c.getOutputStream()){out.write(body);}byte[] audio=response(c,24*1024*1024);
            return cfg.format.equals("pcm")&&!isWav(audio)?new Audio(audio,cfg.sampleRate,1):parseWav(audio);
        }catch(Exception e){throw clean(e,cfg.key);}finally{HttpURLConnection c=connection;connection=null;if(c!=null)c.disconnect();}
    }
    public String transcribe(VoiceConfig.Endpoint cfg,File wav)throws Exception {
        try{
            if(!wav.isFile()||wav.length()<44||wav.length()>10*1024*1024)throw new Exception("录音文件不存在或大小超限");HttpURLConnection c=open(cfg,"stt");String boundary="Animates"+UUID.randomUUID().toString().replace("-","");c.setRequestProperty("Content-Type","multipart/form-data; boundary="+boundary);c.setRequestProperty("Accept","application/json");
            String fields="--"+boundary+"\r\nContent-Disposition: form-data; name=\"model\"\r\n\r\n"+cfg.model+"\r\n";
            if(!cfg.language.isEmpty())fields+="--"+boundary+"\r\nContent-Disposition: form-data; name=\"language\"\r\n\r\n"+cfg.language+"\r\n";
            fields+="--"+boundary+"\r\nContent-Disposition: form-data; name=\"response_format\"\r\n\r\njson\r\n--"+boundary+"\r\nContent-Disposition: form-data; name=\"file\"; filename=\"recording.wav\"\r\nContent-Type: audio/wav\r\n\r\n";
            byte[] head=fields.getBytes(StandardCharsets.UTF_8),tail=("\r\n--"+boundary+"--\r\n").getBytes(StandardCharsets.US_ASCII);c.setFixedLengthStreamingMode(head.length+wav.length()+tail.length);
            try(OutputStream out=c.getOutputStream();InputStream in=new FileInputStream(wav)){out.write(head);byte[] b=new byte[8192];int n;while((n=in.read(b))!=-1){if(cancelled)throw new InterruptedIOException("已取消");out.write(b,0,n);}out.write(tail);}
            JSONObject data=new JSONObject(new String(response(c,1048576),StandardCharsets.UTF_8));if(data.has("error"))throw new Exception("STT服务返回错误");String text=data.optString("text").trim();if(text.isEmpty()||text.length()>20000)throw new Exception("未识别到有效文字或结果过长");return text;
        }catch(Exception e){throw clean(e,cfg.key);}finally{HttpURLConnection c=connection;connection=null;if(c!=null)c.disconnect();}
    }
    private static Exception clean(Exception e,String key){String message=e.getMessage();if(message==null)message=e.getClass().getSimpleName();if(!key.isEmpty())message=message.replace(key,"[redacted]");return new Exception(message);}
    public static final class Audio {
        public final byte[] pcm16;public final int sampleRate,channels;
        public Audio(byte[] pcm,int rate,int count)throws Exception{if(rate<8000||rate>48000||count<1||count>2||pcm.length==0||pcm.length%(2*count)!=0)throw new Exception("音频PCM参数无效");pcm16=pcm;sampleRate=rate;channels=count;}
        public byte[] mono24kPcm16() {
            int frames=pcm16.length/(2*channels),output=(int)((long)frames*24000/sampleRate);ByteBuffer input=ByteBuffer.wrap(pcm16).order(ByteOrder.LITTLE_ENDIAN),result=ByteBuffer.allocate(output*2).order(ByteOrder.LITTLE_ENDIAN);
            for(int i=0;i<output;i++){double at=(double)i*sampleRate/24000;int a=Math.min(frames-1,(int)at),b=Math.min(frames-1,a+1);float first=0,last=0;for(int ch=0;ch<channels;ch++){first+=input.getShort((a*channels+ch)*2);last+=input.getShort((b*channels+ch)*2);}int value=Math.round((first+(last-first)*(float)(at-a))/channels);result.putShort((short)Math.max(-32768,Math.min(32767,value)));}return result.array();
        }
    }
    private static boolean isWav(byte[] b){return b.length>=12&&b[0]=='R'&&b[1]=='I'&&b[2]=='F'&&b[3]=='F'&&b[8]=='W'&&b[9]=='A'&&b[10]=='V'&&b[11]=='E';}
    public static Audio parseWav(byte[] data)throws Exception {
        if(!isWav(data))throw new Exception("TTS未返回支持的WAV/PCM16音频，请检查响应格式");ByteBuffer b=ByteBuffer.wrap(data).order(ByteOrder.LITTLE_ENDIAN);int rate=0,channels=0,bits=0,format=0;byte[] pcm=null;
        for(int at=12;at+8<=data.length;){long size=Integer.toUnsignedLong(b.getInt(at+4));if(size>data.length-at-8)throw new Exception("WAV数据不完整");int start=at+8;
            if(data[at]=='f'&&data[at+1]=='m'&&data[at+2]=='t'&&data[at+3]==' '){if(size<16)throw new Exception("WAV格式块过短");format=Short.toUnsignedInt(b.getShort(start));channels=Short.toUnsignedInt(b.getShort(start+2));rate=b.getInt(start+4);bits=Short.toUnsignedInt(b.getShort(start+14));}
            else if(data[at]=='d'&&data[at+1]=='a'&&data[at+2]=='t'&&data[at+3]=='a')pcm=java.util.Arrays.copyOfRange(data,start,start+(int)size);
            long next=start+size+(size&1);if(next>Integer.MAX_VALUE)throw new Exception("WAV区块溢出");at=(int)next;
        }
        if(format!=1||bits!=16||pcm==null)throw new Exception("当前TTS需返回16位PCM的WAV；不支持此压缩或采样格式");return new Audio(pcm,rate,channels);
    }
    public static byte[] wav16(byte[] pcm,int sampleRate){ByteBuffer b=ByteBuffer.allocate(44+pcm.length).order(ByteOrder.LITTLE_ENDIAN);b.put(new byte[]{'R','I','F','F'}).putInt(36+pcm.length).put(new byte[]{'W','A','V','E','f','m','t',' '}).putInt(16).putShort((short)1).putShort((short)1).putInt(sampleRate).putInt(sampleRate*2).putShort((short)2).putShort((short)16).put(new byte[]{'d','a','t','a'}).putInt(pcm.length).put(pcm);return b.array();}
}
