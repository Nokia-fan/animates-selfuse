import local.animates.selfuse.LiveSpeechGate;
import local.animates.selfuse.PlaybackEchoReference;
import local.animates.selfuse.PlaybackSpeechText;
import java.util.ArrayList;
import java.util.Arrays;

public final class LiveSpeechGateTest {
    private static class Capture implements LiveSpeechGate.Sink {
        int onsets, speechFrames;
        final ArrayList<byte[]> sent = new ArrayList<>();
        public void onset() { onsets++; if (!sent.isEmpty()) throw new AssertionError(); }
        public void audio(byte[] frame) { sent.add(frame); }
        public void speechFrame() { speechFrames++; }
    }
    private static void need(boolean condition, String problem) {
        if (!condition) throw new AssertionError(problem);
    }
    private static byte[] pcm(int sample) {
        byte[] frame = new byte[640];
        for (int i = 0; i < frame.length; i += 2) {
            frame[i]=(byte)sample;
            frame[i+1]=(byte)(sample >> 8);
        }
        return frame;
    }
    public static void main(String[] args) throws Exception {
        var sink = new Capture();
        var gate = new LiveSpeechGate();
        var voice = pcm(1000);
        var quiet = pcm(0);
        for (int i = 0; i < 60; i++) gate.feed(voice, true, sink);
        need(!gate.active() && sink.sent.isEmpty(), "playback without AEC caused upload");
        for (int i = 0; i < 9; i++) gate.feed(quiet, false, sink);
        byte[] softVoice = pcm(95);
        for (int i = 0; i < 5; i++) gate.feed(softVoice, false, sink);
        need(!gate.active() && sink.onsets == 0 && sink.sent.isEmpty(), "speech onset fired early");
        gate.feed(softVoice, false, sink);
        need(gate.active() && sink.onsets == 1 && sink.sent.size() == 15, "quiet speech / 120 ms onset / 300 ms preroll");
        need(Arrays.equals(sink.sent.get(0), quiet), "incorrect preroll contents");
        gate.feed(voice, false, sink);
        need(sink.sent.size() == 16, "post-onset frame should reach network before the turn ends");
        for (int i = 0; i < 39; i++) need(!gate.feed(quiet, false, sink), "endpoint fired early");
        need(gate.feed(quiet, false, sink), "endpoint missing after 800 ms silence");
        need(sink.onsets == 1 && sink.sent.size() == 56, "duplicate onset or lost frame");
        need(sink.speechFrames == 2, "tail timing included silent or suppressed frames");
        var echo=new PlaybackEchoReference();
        byte[] output=new byte[4800];
        for(int i=0;i<output.length/2;i++){
            int sample=(int)(1400*Math.sin(2*Math.PI*450*i/24000));
            output[i*2]=(byte)sample;output[i*2+1]=(byte)(sample>>8);
        }
        echo.append24k(output,0,output.length);
        byte[] leaked=new byte[640];
        byte[] local=new byte[640];
        for(int i=0;i<320;i++){
            int frame=(i*3+1)/2;
            int sample=(int)(400*Math.sin(2*Math.PI*450*frame/24000));
            int speech=(int)(1600*Math.sin(2*Math.PI*745*i/16000));
            leaked[i*2]=(byte)sample;leaked[i*2+1]=(byte)(sample>>8);
            sample+=speech;local[i*2]=(byte)sample;local[i*2+1]=(byte)(sample>>8);
        }
        need(echo.matchesMic(leaked),"speaker reference not detected");
        need(!echo.matchesMic(local),"dominant local speech suppressed");
        byte[] weakEcho=new byte[640];
        for(int i=0;i<320;i++){
            int sample=(int)(95*Math.sin(2*Math.PI*450*i/16000));
            weakEcho[i*2]=(byte)sample;weakEcho[i*2+1]=(byte)(sample>>8);
        }
        need(echo.matchesMic(weakEcho),"echo above the quiet speech threshold escaped the reference detector");
        String reply=PlaybackSpeechText.normalized("好呀！我们下次一起练一练这首曲子。");
        need(PlaybackSpeechText.matches(PlaybackSpeechText.normalized("我们下次一起练一练这首曲子"),reply),"identical assistant audio was not rejected");
        need(PlaybackSpeechText.matches(PlaybackSpeechText.normalized("我们下次一起练一练这手曲子"),reply),"single ASR substitution slipped through");
        need(!PlaybackSpeechText.matches(PlaybackSpeechText.normalized("等一下，明天记得带伞"),reply),"real interruption was suppressed");
        need(!PlaybackSpeechText.matches("我们下次不要一起练这首曲子",reply),"negated interruption was suppressed");
        need(!PlaybackSpeechText.matches("等一下明天记得带伞","我会提醒你明天记得带伞还有外套"),"same-topic interruption was suppressed");
        need(PlaybackSpeechText.matches("我们下次一起练练这首曲子",reply),"single missing ASR character slipped through");
        System.out.println("LiveSpeechGate and PlaybackEchoReference: checks passed");
    }
}
