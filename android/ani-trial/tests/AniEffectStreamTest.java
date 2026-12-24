import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import local.animates.selfuse.AniEffectStream;

public final class AniEffectStreamTest {
    private static void same(Object actual,Object expected){
        if(!actual.equals(expected))throw new AssertionError(actual+" != "+expected);
    }

    public static void main(String[] args){
        same(AniEffectStream.decorate("").startsWith(local.animates.selfuse.AniDefaults.PERSONA),true);
        same(AniEffectStream.decorate("  \n").startsWith(local.animates.selfuse.AniDefaults.PERSONA),true);
        same(AniEffectStream.decorate("用户自定义").startsWith("用户自定义"),true);
        String packet="<effect id=\"love\"/>你好。<effect id=\"spin\"/>";
        for(int split=0;split<=packet.length();split++){
            var fired=new ArrayList<String>();
            var stream=new AniEffectStream(fired::add);
            same(stream.accept(packet.substring(0,split))+stream.accept(packet.substring(split))+stream.tail(),"你好。");
            same(fired,List.of("love"));
        }
        var fired=new ArrayList<String>();
        var stream=new AniEffectStream(fired::add);
        same(stream.accept("<effect id=\"bogus\"/>无动作"),"无动作");
        same(fired,List.of());
        same(AniEffectStream.visibleText("原文，普通数学 x < 5 <effective>"),"原文，普通数学 x < 5 <effective>");
        same(AniEffectStream.visibleText("正文<effect id=\"frustration\""),"正文");
        var epoch=new AtomicInteger(1);
        var queued=new ArrayList<Runnable>();
        stream=new AniEffectStream(id->queued.add(()->{if(epoch.get()==1)fired.add(id);}));
        stream.accept("<effect id=\"spin\"/>结束");
        epoch.incrementAndGet();
        queued.forEach(Runnable::run);
        same(fired,List.of());
        System.out.println("AniEffectStream split / duplicate / unknown / literal / incomplete / cancel checks passed");
    }
}
