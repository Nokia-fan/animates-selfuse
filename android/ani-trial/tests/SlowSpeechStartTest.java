package local.animates.selfuse;

public final class SlowSpeechStartTest {
    public static void main(String[] args){
        long[] delivered={0};
        SpeechStartBuffer.Sink sink=(pcm,first)->delivered[0]+=pcm.length;
        SpeechStartBuffer live=new SpeechStartBuffer(240,450,sink);
        if(live.guardSlowStart(1199)!=450)throw new AssertionError();
        live.offer(new byte[240*48],12);
        if(!live.started()||live.guardSlowStart(1800)!=450)throw new AssertionError();
        delivered[0]=0;
        SpeechStartBuffer slow=new SpeechStartBuffer(240,450,sink);
        if(slow.guardSlowStart(1200)!=900)throw new AssertionError();
        slow.offer(new byte[840*48],0);slow.offer(new byte[922*48],340);
        slow.tick(899);
        if(slow.started()||delivered[0]!=0)throw new AssertionError();
        slow.tick(900);
        if(delivered[0]!=1762*48)throw new AssertionError();
        slow.offer(new byte[900*48],2221);
        if(delivered[0]!=2662*48)throw new AssertionError();
        SpeechStartBuffer shortLine=new SpeechStartBuffer(240,450,sink);
        shortLine.guardSlowStart(2000);shortLine.offer(new byte[240*48],1);shortLine.finish();
        if(!shortLine.started())throw new AssertionError();
        SpeechStartBuffer disabled=new SpeechStartBuffer(0,450,sink);
        if(disabled.guardSlowStart(1400)!=450)throw new AssertionError();
        SpeechStartBuffer ready=new SpeechStartBuffer(240,450,sink);
        ready.guardSlowStart(1250);ready.offer(new byte[2400*48],15);
        if(!ready.started())throw new AssertionError();
        System.out.println("Slow-start, gap, short, ready, disabled and fast path passed");
    }
}
