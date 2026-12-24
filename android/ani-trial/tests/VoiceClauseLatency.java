import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.security.MessageDigest;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicLong;
import local.animates.selfuse.BailianRealtime;
import local.animates.selfuse.SpokenPhrases;
import local.animates.selfuse.VoiceConfig;
import org.json.JSONObject;

/** Compares the same fixed text and pause with different first-clause dispatch. */
public final class VoiceClauseLatency {
    private static final String[][] FIXTURES={
        {"说到适合你的散步路线，","河边那条路，晚上挺安静的。"},
        {"如果今天只想做点简单的，","可以煮一碗汤面，再切一点水果。"},
    };
    private static final String[][] SHORT_FIXTURES={
        {"我听着呢。","你慢慢说，我先等你讲完。"},
        {"可以呀。","我觉得河边那条路很合适。"},
        {"先别急。","我们先把最重要的事理清楚。"},
        {"我记住了。","明天出门的时候，顺手带上伞。"},
    };

    public static void main(String[] args)throws Exception {
        JSONObject settings=new JSONObject(new BufferedReader(new InputStreamReader(System.in,"UTF-8")).readLine()).getJSONObject("tts");
        VoiceConfig.Endpoint endpoint=new VoiceConfig.Endpoint();
        endpoint.enabled=true;endpoint.base=settings.getString("base");endpoint.model=settings.getString("model");
        endpoint.key=settings.getString("key");endpoint.voice=settings.getString("voice");endpoint.pitch=settings.getDouble("pitch");
        endpoint.speed=settings.getDouble("rate");endpoint.protocol="cosyvoice";endpoint.format="pcm";endpoint.sampleRate=24000;
        int windows=Integer.parseInt(args[0]), turns=Integer.parseInt(args[1]), gap=Integer.parseInt(args[2]);
        boolean shortSentence=args.length>3&&"short-sentence".equals(args[3]);
        String[][] fixtures=shortSentence?SHORT_FIXTURES:FIXTURES;
        ExecutorService audio=Executors.newSingleThreadExecutor();
        try {
            for(int window=1;window<=windows;window++){
                for(int i=1;i<=turns;i++){
                    int clip=(i-1)/2%fixtures.length;
                    boolean early=((window+i+clip)&1)!=0;
                    System.out.println(run(audio,endpoint,fixtures[clip],early,shortSentence).put("window",window).put("turn",i)
                        .put("fixture",clip+1).put("earlyClause",early));
                    Thread.sleep(350);
                }
                if(window<windows)Thread.sleep(gap*1000L);
            }
        }finally{audio.shutdownNow();}
    }

    private static JSONObject run(ExecutorService audio,VoiceConfig.Endpoint endpoint,String[] parts,boolean early,boolean shortSentence)throws Exception {
        var input=new LinkedBlockingQueue<String>();
        AtomicLong start=new AtomicLong(), firstPacket=new AtomicLong(-1), firstPcm=new AtomicLong(-1), audible=new AtomicLong(-1), bytes=new AtomicLong();
        MessageDigest digest=MessageDigest.getInstance("SHA-256");
        java.util.function.Consumer<String> deliver=text->{firstPacket.compareAndSet(-1,elapsed(start));input.add(text);};
        SpokenPhrases phrases=new SpokenPhrases(deliver,shortSentence?!early:early);
        String failure=null;
        try(BailianRealtime provider=new BailianRealtime()){
            Future<?> task=audio.submit(()->{
                provider.speakDeltas(endpoint,input,(pcm,first)->{
                    if(first)firstPcm.set(elapsed(start));
                    if(audible.get()<0){
                        for(int i=0;i<pcm.length;i+=2){
                            int sample=(short)((pcm[i]&255)|(pcm[i+1]<<8));
                            if(Math.abs(sample)>500){audible.set(elapsed(start));break;}
                        }
                    }
                    digest.update(pcm);bytes.addAndGet(pcm.length);
                });
                return null;
            });
            Thread.sleep(1200);
            start.set(System.nanoTime());
            if(shortSentence&&early)deliver.accept(parts[0]);
            else phrases.append(parts[0]);
            Thread.sleep(shortSentence?450:1800);
            phrases.append(parts[1]);phrases.finish();input.add("");
            try{task.get(18,TimeUnit.SECONDS);}
            catch(ExecutionException error){failure="tts_error";}
            catch(TimeoutException error){failure="deadline";provider.cancel();task.cancel(true);}
        }
        if(failure==null&&audible.get()<0)failure="no_voice_samples";
        return new JSONObject().put("firstTextSentMs",observed(firstPacket)).put("firstPcmMs",observed(firstPcm))
            .put("audiblePcmMs",observed(audible)).put("bytes",bytes.get()).put("failure",failure==null?JSONObject.NULL:failure)
            .put("pcmSha256Base64",failure==null?java.util.Base64.getEncoder().encodeToString(digest.digest()):JSONObject.NULL);
    }

    private static long elapsed(AtomicLong start){return TimeUnit.NANOSECONDS.toMillis(System.nanoTime()-start.get());}
    private static Object observed(AtomicLong time){return time.get()<0?JSONObject.NULL:time.get();}
}
