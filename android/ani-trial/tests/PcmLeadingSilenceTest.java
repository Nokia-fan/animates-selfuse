package local.animates.selfuse;

import java.io.ByteArrayOutputStream;
import java.util.Arrays;

public final class PcmLeadingSilenceTest {
    private static final int BYTES_PER_MS=48;
    public static void main(String[] args){
        for(int zeros:new int[]{0,1,19,20,59,60,80,108,109,146,275,308,309,443,590,619,620,621,760}){
            byte[] source=new byte[zeros*BYTES_PER_MS+12096];
            for(int k=zeros*BYTES_PER_MS;k<source.length;k+=2){
                source[k]=(byte)((k%350<150)?(k/2&0xff):0);
                source[k+1]=(byte)(k%23==0?1:0);
            }
            source[zeros*BYTES_PER_MS]=1;
            int expected= Math.min(600,Math.max(0,zeros-20));
            if(expected<40)expected=0;
            for(int chunk:new int[]{2,480,960,1440,4800,9600,19200,51738}){
                check(source,chunk,expected);
                check(source,chunk,expected<=288?Math.min(88,expected):expected,true);
            }
        }
        for(int zeros:new int[]{2,47,333,619})check(new byte[zeros*BYTES_PER_MS],480,0);
        for(int zeros:new int[]{620,840})check(new byte[zeros*BYTES_PER_MS],480,600);
        PcmLeadingSilence pcm=new PcmLeadingSilence();
        try{pcm.offer(new byte[1]);throw new AssertionError("Odd PCM was accepted");}
        catch(IllegalArgumentException expected){}
        System.out.println("311 exact PCM cases passed");
    }

    private static void check(byte[] source,int chunk,int trimmedMs){
        check(source,chunk,trimmedMs,false);
    }
    private static void check(byte[] source,int chunk,int trimmedMs,boolean sceneBurst){
        int expected=trimmedMs*BYTES_PER_MS;
        PcmLeadingSilence pcm=new PcmLeadingSilence(sceneBurst);
        ByteArrayOutputStream out=new ByteArrayOutputStream();
        for(int offset=0;offset<source.length;offset+=chunk){
            byte[] retained=pcm.offer(Arrays.copyOfRange(source,offset,Math.min(source.length,offset+chunk)));
            if(retained!=null)out.write(retained,0,retained.length);
        }
        byte[] tail=pcm.finish();
        if(tail!=null)out.write(tail,0,tail.length);
        if(pcm.finish()!=null||pcm.trimmedFrames()*2!=expected
            ||!Arrays.equals(out.toByteArray(),Arrays.copyOfRange(source,expected,source.length)))
            throw new AssertionError("Leading PCM differs, chunk="+chunk+" expected="+expected);
    }
}
