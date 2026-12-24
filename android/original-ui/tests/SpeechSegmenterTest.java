import local.animates.selfuse.SpeechSegmenter;
public final class SpeechSegmenterTest {
    static int checks;
    static void check(boolean b,String label){if(!b)throw new AssertionError(label);checks++;System.out.println("PASS "+label);}
    static byte[] frame(int level){byte[] b=new byte[640];for(int i=0;i<b.length;i+=2){b[i]=(byte)level;b[i+1]=(byte)(level>>8);}return b;}
    public static void main(String[] args){
        SpeechSegmenter s=new SpeechSegmenter();byte[] quiet=frame(0),talk=frame(2000);boolean silent=true;
        for(int i=0;i<1500;i++)silent&=s.feed(quiet)==null;check(silent&&!s.active(),"30 seconds silence never produces an upload");
        for(int i=0;i<9;i++)s.feed(talk);check(!s.active(),"short noise below 200ms is rejected");s.feed(quiet);check(!s.active(),"interrupted onset resets");
        for(int i=0;i<10;i++)s.feed(talk);check(s.active(),"200ms speech starts a segment");
        boolean premature=false;for(int i=0;i<39;i++)premature|=s.feed(quiet)!=null;check(!premature,"780ms silence does not finish");
        byte[] utterance=s.feed(quiet);check(utterance!=null&&utterance.length==55*640,"800ms end preserves 300ms preroll and all tail frames");
        boolean stopped=false;try{s.feed(talk);}catch(IllegalStateException expected){stopped=true;}check(stopped,"finished segment cannot append duplicate data");
        s=new SpeechSegmenter();int n=0;byte[] limit=null;while(limit==null&&n<1000){limit=s.feed(talk);n++;}check(n==759&&limit.length==759*640,"continuous speech has a bounded 15 second active segment");
        s=new SpeechSegmenter();boolean invalid=false;try{s.feed(new byte[639]);}catch(IllegalArgumentException expected){invalid=true;}check(invalid,"partial PCM frame is rejected");
        s=new SpeechSegmenter();boolean floor=true;for(int i=0;i<100;i++)floor&=s.feed(frame(100))==null;check(floor&&!s.active(),"low level input below mobile floor is not speech");
        System.out.println("checks="+checks+" real_microphone=false");
    }
}
