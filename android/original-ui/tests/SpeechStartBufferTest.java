import local.animates.selfuse.SpeechStartBuffer;
import java.util.*;import java.io.*;
public class SpeechStartBufferTest {
 static int checks;static void check(boolean v,String name){if(!v)throw new AssertionError(name);checks++;}
 static byte[] pcm(int ms){return new byte[ms*48];}
 public static void main(String[] args)throws Exception {
  List<Boolean> flags=new ArrayList<>();List<byte[]> frames=new ArrayList<>();SpeechStartBuffer.Sink sink=(p,f)->{frames.add(p);flags.add(f);};
  SpeechStartBuffer b=new SpeechStartBuffer(1200,900,sink);b.offer(pcm(1600),100);check(frames.size()==1&&flags.get(0),"long first audio starts immediately");
  frames.clear();flags.clear();b=new SpeechStartBuffer(1200,900,sink);b.offer(pcm(200),100);b.tick(999);check(frames.isEmpty(),"short initial audio waits");b.tick(1000);check(frames.size()==1,"900ms timer releases without next chunk");b.offer(pcm(200),1001);check(flags.equals(Arrays.asList(true,false)),"one native first marker");
  frames.clear();flags.clear();b=new SpeechStartBuffer(1200,900,sink);b.offer(pcm(200),0);b.offer(pcm(1000),100);check(frames.size()==2,"enough reserve releases before timeout");
  frames.clear();flags.clear();b=new SpeechStartBuffer(1200,900,sink);b.offer(pcm(100),0);b.finish();check(frames.size()==1,"completed short reply never waits");
  frames.clear();flags.clear();b=new SpeechStartBuffer(1200,900,sink);b.offer(pcm(100),0);b.cancel();b.tick(900);b.finish();b.offer(pcm(1000),1000);check(frames.isEmpty()&&b.bufferedMs()==0,"cancel discards queued and late audio");
  b=new SpeechStartBuffer(0,0,sink);b.offer(pcm(20),0);check(frames.size()==1,"original immediate playback fallback");
  boolean rejected=false;try{new SpeechStartBuffer(4000,900,sink);}catch(IllegalArgumentException e){rejected=true;}check(rejected,"invalid reserve rejected");
  Random random=new Random(459);
  for(int trial=0;trial<200;trial++){
   ByteArrayOutputStream expected=new ByteArrayOutputStream(),actual=new ByteArrayOutputStream();List<Boolean> marks=new ArrayList<>();
   SpeechStartBuffer q=new SpeechStartBuffer(1200,900,(p,f)->{actual.write(p,0,p.length);marks.add(f);});long now=0;
   for(int j=0;j<20;j++){byte[] data=new byte[(random.nextInt(300)+1)*48];random.nextBytes(data);expected.write(data);q.offer(data,now);now+=random.nextInt(150);q.tick(now);}
   q.finish();check(Arrays.equals(expected.toByteArray(),actual.toByteArray())&&Collections.frequency(marks,true)==1,"PCM order and content preserved "+trial);
  }
  System.out.println("PASS "+checks+" assertions; fixed PCM only, no hearing claim");
 }
}
