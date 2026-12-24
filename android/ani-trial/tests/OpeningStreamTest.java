package local.animates.selfuse;

import java.util.ArrayList;

public final class OpeningStreamTest {
    public static void main(String[] args){
        String[] replies={"你好呀，我在听。你继续说。","先别急！可以慢慢讲。","嗯。","**好啊**，明天来。","我想看[示例](https://example.org)。","这道题是 1+2=3。","我想说……🙂","甲".repeat(65)+"，你好。","嗯！好！可以啊。","你好"};
        int count=0;
        for(String s:replies)for(int chunk=1;chunk<=s.length();chunk++){
            ArrayList<String> out=new ArrayList<>();
            SpokenPhrases fast=new SpokenPhrases(out::add,true,true);
            for(int i=0;i<s.length();i+=chunk)fast.append(s.substring(i,Math.min(s.length(),i+chunk)));
            fast.finish();
            if(out.contains("")||!String.join("",out).equals(SpokenPhrases.readable(s)))throw new AssertionError(s);
            count++;
        }
        ArrayList<String> partial=new ArrayList<>();
        SpokenPhrases f=new SpokenPhrases(partial::add,true,true);
        f.append("你");f.append("好");
        if(!partial.equals(java.util.List.of("你好"))||!f.waitingForContinuation())throw new AssertionError();
        f.append("呀。");if(!f.waitingForContinuation())throw new AssertionError();
        f.append("我在这里听你说。");if(f.waitingForContinuation())throw new AssertionError();
        System.out.println(count+" chunk layouts and continuation hold passed");
    }
}
