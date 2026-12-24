import com.sun.net.httpserver.HttpServer;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.ServerSocket;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ScheduledThreadPoolExecutor;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import local.animates.selfuse.ApiClient;
import local.animates.selfuse.BailianRealtime;
import local.animates.selfuse.ClientConfig;
import local.animates.selfuse.SpeechStartBuffer;
import local.animates.selfuse.SpokenPhrases;
import local.animates.selfuse.VoiceConfig;
import org.java_websocket.WebSocket;
import org.java_websocket.handshake.ClientHandshake;
import org.java_websocket.server.WebSocketServer;
import org.json.JSONObject;

public final class VoiceRecoveryTest {
    private static final String EMPTY = "data: [DONE]\n\n";
    private static final String TEXT = "data: {\"choices\":[{\"delta\":{\"content\":\"你好。\"},\"finish_reason\":\"stop\"}]}\n\n";
    private static final String WHITE = "data: {\"choices\":[{\"delta\":{\"content\":\" \"}}]}\n\n";
    private static final String FILTERED = "data: {\"choices\":[{\"delta\":{},\"finish_reason\":\"content_filter\"}]}\n\n";
    private static final String REASONING_ONLY_LIMIT = "data: {\"choices\":[{\"delta\":{\"reasoning_content\":\"fixture\"},\"finish_reason\":\"length\"}]}\n\n";
    private static final String UNFINISHED_TEXT = "data: {\"choices\":[{\"delta\":{\"content\":\"开头。\"}}]}\n\n";
    private static final String EFFECT_TAG = "data: {\"choices\":[{\"delta\":{\"content\":\"<effect id='love'/>\"}}]}\n\n";

    public static void main(String[] args) throws Exception {
        chat(new String[]{WHITE+EMPTY,TEXT+EMPTY},true,2,"你好。",false);
        chat(new String[]{EMPTY,EMPTY},true,2,"",true);
        chat(new String[]{EMPTY,TEXT+EMPTY},false,1,"",true);
        chat(new String[]{FILTERED+EMPTY,TEXT+EMPTY},true,1,"",true);
        chat(new String[]{TEXT+EMPTY},true,1,"你好。",false);
        chat(new String[]{REASONING_ONLY_LIMIT+EMPTY,TEXT+EMPTY},true,2,"你好。",false);
        chat(new String[]{WHITE,TEXT+EMPTY},true,2,"你好。",false);
        chat(new String[]{UNFINISHED_TEXT,TEXT+EMPTY},true,1,"开头。",true);
        chat(new String[]{EFFECT_TAG+EMPTY,TEXT+EMPTY},true,2,"你好。",false);
        chat(new String[]{EFFECT_TAG+TEXT+EMPTY},true,1,"<effect id='love'/>你好。",false);
        chat(new String[]{EFFECT_TAG+FILTERED+EMPTY,TEXT+EMPTY},true,1,"",true);
        speech(120,true,false,false);
        speech(120,true,true,false);
        speech(-1,false,false,false);
        speech(120,false,false,true);
        speech(120,false,true,true,"stall");
        speech(120,false,true,true,"close");
        speech(120,false,true,true,"unfinishedTail");
        clauses();
        shortOpeningBuffer();
        transport(404,true);
        transport(503,false);
        preBodyFailure();
        stalledResponse(TEXT);
        stalledResponse("");
        stalledResponse(UNFINISHED_TEXT);
        System.out.println("Voice recovery: eleven SSE cases, seven ASR cases, clause and six transport checks passed");
    }

    private static void preBodyFailure()throws Exception {
        try(ServerSocket server=new ServerSocket(0,2,InetAddress.getByName("127.0.0.1"))){
            server.setSoTimeout(9500);
            var handshakes=new AtomicInteger();
            var failure=new java.util.concurrent.atomic.AtomicReference<Throwable>();
            var fixture=new Thread(()->{
                try{
                    for(int i=0;i<2;i++)try(var socket=server.accept()){
                        socket.setSoTimeout(1500);
                        need(socket.getInputStream().read()==22,"fixture expected TLS handshake before a request body");
                        handshakes.incrementAndGet();
                    }
                }catch(Throwable problem){failure.set(problem);}
            });
            fixture.setDaemon(true);fixture.start();
            ClientConfig config=new ClientConfig();
            config.base="https://127.0.0.1:"+server.getLocalPort();config.model="loopback";config.stream=true;
            assertIncomplete(config,"");
            fixture.join(9700);
            need(handshakes.get()==2&&failure.get()==null,"pre-body transport must retry once with no model request");
        }
    }

    private static void stalledResponse(String event)throws Exception {
        var server=HttpServer.create(new InetSocketAddress("127.0.0.1",0),0);
        var posts=new AtomicInteger();
        var finished=new CountDownLatch(1);
        server.createContext("/chat/completions",exchange->{
            try{
                exchange.getRequestBody().readAllBytes();posts.incrementAndGet();
                if(!event.isEmpty()){
                    exchange.getResponseHeaders().set("Content-Type","text/event-stream");
                    exchange.sendResponseHeaders(200,0);
                    exchange.getResponseBody().write(event.getBytes(StandardCharsets.UTF_8));
                    exchange.getResponseBody().flush();
                }
                finished.await(9,TimeUnit.SECONDS);
            }catch(InterruptedException interrupted){Thread.currentThread().interrupt();}
            finally{exchange.close();}
        });
        server.start();
        try{
            ClientConfig config=new ClientConfig();
            config.base="http://127.0.0.1:"+server.getAddress().getPort();config.model="loopback";config.stream=true;
            long start=System.nanoTime();
            if(TEXT.equals(event)){
                List<String> completed=new ArrayList<>();
                new ApiClient().executeVoice(config,Collections.emptyList(),"测试。",new ApiClient.Listener(){
                    public void delta(String text){}
                    public void complete(String text){completed.add(text);}
                    public void error(String reason){throw new AssertionError("A stop event was lost waiting for DONE");}
                });
                need(completed.equals(List.of("你好。"))&&TimeUnit.NANOSECONDS.toMillis(System.nanoTime()-start)<1500,
                    "stop did not complete promptly");
            }else assertIncomplete(config,event.isEmpty()?"":"开头。");
            need(TimeUnit.NANOSECONDS.toMillis(System.nanoTime()-start)<7900&&posts.get()==1,"submitted POST hung or was sent twice");
        }finally{finished.countDown();server.stop(0);}
    }

    private static void assertIncomplete(ClientConfig config,String expected){
        List<String> incomplete=new ArrayList<>(),deltas=new ArrayList<>();
        new ApiClient().executeVoice(config,Collections.emptyList(),"测试。",new ApiClient.Listener(){
            public void delta(String text){deltas.add(text);}
            public void complete(String text){throw new AssertionError("incomplete stream marked complete");}
            public void error(String text){throw new AssertionError("transport failure lost the transcript receipt");}
            public void incomplete(String text,String reason){incomplete.add(text);}
        });
        need(incomplete.equals(List.of(expected))&&String.join("",deltas).equals(expected),"wrong partial reply or duplicate text");
    }

    private static void clauses(){
        String first="说到适合你的散步路线，";
        String rest="河边那条路，晚上挺安静的。";
        List<String> responsive=new ArrayList<>(), standard=new ArrayList<>();
        SpokenPhrases fast=new SpokenPhrases(responsive::add,true);
        SpokenPhrases normal=new SpokenPhrases(standard::add);
        fast.append(first);normal.append(first);
        need(responsive.equals(List.of(first))&&standard.isEmpty(),"opening comma was not handed off early");
        fast.append(rest);normal.append(rest);fast.finish();normal.finish();
        need(responsive.equals(List.of(first,rest))&&String.join("",standard).equals(first+rest),"subtitle and fixed-script audio text diverged");
        responsive.clear();
        new SpokenPhrases(responsive::add,true).append("[这里有一段比较长的链接，");
        new SpokenPhrases(responsive::add,true).append("好呀，");
        need(responsive.isEmpty(),"opening fragment or unfinished Markdown sent early");
        SpokenPhrases sentence=new SpokenPhrases(responsive::add,true);
        sentence.append("我听");sentence.append("着呢。");
        need(responsive.equals(List.of("我听着呢。")),"the complete short first sentence did not reach TTS");
        sentence.append("可以呀。");
        need(responsive.size()==1,"the short-sentence exception was applied to a later sentence");
        sentence.finish();
        need(String.join("",responsive).equals("我听着呢。可以呀。"),"short opening changed the spoken text");
        responsive.clear();
        new SpokenPhrases(responsive::add,true).append("嗯。");
        new SpokenPhrases(responsive::add,true).append("[这句！");
        new SpokenPhrases(responsive::add,true).append("😃😃!");
        new SpokenPhrases(responsive::add).append("我听着呢。");
        need(responsive.isEmpty(),"filler, markup, punctuation or an editor reply reached TTS early");
    }

    private static void shortOpeningBuffer(){
        AtomicBoolean continuation=new AtomicBoolean();
        List<Boolean> started=new ArrayList<>();
        SpeechStartBuffer buffer=new SpeechStartBuffer(700,450,(pcm,first)->started.add(first),continuation::get);
        buffer.offer(new byte[48*800],0);
        buffer.tick(2200);
        need(started.isEmpty()&&buffer.bufferedMs()==800,"a short opening was released by storage or deadline alone");
        continuation.set(true);
        buffer.tick(2210);
        buffer.offer(new byte[48*100],2220);
        need(started.equals(List.of(true,false)),"continuation duplicated or lost the held audio");
        started.clear();
        continuation.set(false);
        SpeechStartBuffer single=new SpeechStartBuffer(700,450,(pcm,first)->started.add(first),continuation::get);
        single.offer(new byte[48*320],0);
        single.finish();single.tick(2300);
        need(started.equals(List.of(true)),"a completed one-sentence reply did not play once");
    }

    private static void transport(int responseStatus,boolean expectedReady)throws Exception {
        var server=HttpServer.create(new InetSocketAddress("127.0.0.1",0),0);
        var heads=new AtomicInteger();
        var posts=new AtomicInteger();
        var port=new AtomicInteger();
        server.createContext("/chat/completions",exchange->{
            try{
                need("Bearer fixture-only".equals(exchange.getRequestHeaders().getFirst("Authorization")),"missing test authorization");
                if(exchange.getRequestMethod().equals("HEAD")){
                    need(exchange.getRequestBody().read()==-1,"model transport warm-up sent a body");
                    heads.incrementAndGet();port.set(exchange.getRemoteAddress().getPort());
                    exchange.sendResponseHeaders(responseStatus,-1);
                }else{
                    posts.incrementAndGet();
                    if(expectedReady)need(exchange.getRemoteAddress().getPort()==port.get(),"Java transport did not reuse warmed socket");
                    exchange.getRequestBody().readAllBytes();
                    byte[] data=(TEXT+EMPTY).getBytes(StandardCharsets.UTF_8);
                    exchange.getResponseHeaders().set("Content-Type","text/event-stream");
                    exchange.sendResponseHeaders(200,data.length);
                    exchange.getResponseBody().write(data);
                }
            }finally{exchange.close();}
        });
        server.start();
        try{
            ClientConfig config=new ClientConfig();
            config.base="http://127.0.0.1:"+server.getAddress().getPort();
            config.model="loopback";config.stream=true;config.key="fixture-only";
            need(new ApiClient().prepareVoiceTransport(config)==expectedReady,"incorrect HEAD readiness");
            need(heads.get()==1&&posts.get()==0,"warm-up invoked the model");
            List<String> completed=new ArrayList<>();
            new ApiClient().executeVoice(config,Collections.emptyList(),"fixture",new ApiClient.Listener(){
                public void delta(String text){}
                public void complete(String text){completed.add(text);}
                public void error(String message){}
            });
            need(posts.get()==1&&completed.equals(List.of("你好。")),"prepared transport broke the normal turn");
        }finally{server.stop(0);}
    }

    private static void chat(String[] responses,boolean voice,int requests,String expected,boolean failed)throws Exception {
        var server=HttpServer.create(new InetSocketAddress("127.0.0.1",0),0);
        var count=new AtomicInteger();
        server.createContext("/chat/completions",exchange -> {
            try{
                exchange.getRequestBody().readAllBytes();
                byte[] data=responses[count.getAndIncrement()].getBytes(StandardCharsets.UTF_8);
                exchange.getResponseHeaders().set("Content-Type","text/event-stream");
                exchange.sendResponseHeaders(200,data.length);
                exchange.getResponseBody().write(data);
            }finally{exchange.close();}
        });
        server.start();
        try {
            ClientConfig config=new ClientConfig();
            config.base="http://127.0.0.1:"+server.getAddress().getPort();
            config.model="loopback";config.stream=true;
            List<String> deltas=new ArrayList<>(), finals=new ArrayList<>(), errors=new ArrayList<>();
            ApiClient.Listener listener=new ApiClient.Listener() {
                public void delta(String text){deltas.add(text);}
                public void complete(String text){finals.add(text);}
                public void error(String text){errors.add(text);}
            };
            ApiClient client=new ApiClient();
            if(voice)client.executeVoice(config,Collections.emptyList(),"测试。",listener);
            else client.execute(config,Collections.emptyList(),"测试。",listener);
            need(count.get()==requests && errors.size()==(failed?1:0),"incorrect retry/error count");
            need(finals.size()==(failed?0:1)&&String.join("",deltas).equals(expected),"incorrect/doubled output");
        }finally{server.stop(0);}
    }

    private static void speech(int detectionDelayMs,boolean recognized,boolean prepared,boolean previewOnly)throws Exception {
        speech(detectionDelayMs,recognized,prepared,previewOnly,"normal");
    }
    private static void speech(int detectionDelayMs,boolean recognized,boolean prepared,boolean previewOnly,String ending)throws Exception {
        var started=new CountDownLatch(1);
        var timer=new ScheduledThreadPoolExecutor(1);
        var frames=new AtomicInteger();
        var finish=new AtomicInteger();
        var sessions=new AtomicInteger();
        var speechDetected=new CountDownLatch(1);
        var server=new WebSocketServer(new InetSocketAddress("127.0.0.1",0)) {
            public void onStart(){started.countDown();}
            public void onOpen(WebSocket conn,ClientHandshake handshake){conn.send("{\"type\":\"session.created\"}");}
            public void onClose(WebSocket conn,int code,String reason,boolean remote){}
            public void onError(WebSocket conn,Exception error){}
            public void onMessage(WebSocket conn,String message){
                switch (new JSONObject(message).getString("type")) {
                    case "session.update":sessions.incrementAndGet();conn.send("{\"type\":\"session.updated\"}");break;
                    case "input_audio_buffer.append":
                        if(frames.incrementAndGet()==2&&detectionDelayMs>=0)timer.schedule(()->{
                            speechDetected.countDown();
                            conn.send("{\"type\":\"input_audio_buffer.speech_started\"}");
                        },detectionDelayMs,TimeUnit.MILLISECONDS);
                        break;
                    case "session.finish":
                        finish.incrementAndGet();
                        if(speechDetected.getCount()==0){
                            if(ending.equals("unfinishedTail"))conn.send("{\"type\":\"conversation.item.input_audio_transcription.completed\",\"item_id\":\"prefix\",\"transcript\":\"前半句\"}");
                            if(previewOnly)conn.send("{\"type\":\"conversation.item.input_audio_transcription.text\",\"item_id\":\"fixture\",\"text\":\"临时字幕\"}");
                            else conn.send("{\"type\":\"conversation.item.input_audio_transcription.completed\",\"item_id\":\"fixture\",\"transcript\":\"完整句子。\"}");
                        }
                        if(ending.equals("close"))conn.close();
                        else if(!ending.equals("stall"))conn.send("{\"type\":\"session.finished\"}");
                        break;
                }
            }
        };
        server.start();
        try {
            need(started.await(3,TimeUnit.SECONDS),"ASR fixture failed to open");
            VoiceConfig.Endpoint endpoint=new VoiceConfig.Endpoint();
            endpoint.base="ws://127.0.0.1:"+server.getPort();endpoint.model="loopback";
            endpoint.protocol="bailian-realtime";endpoint.enabled=true;endpoint.sampleRate=16000;endpoint.format="pcm";
            AtomicInteger read=new AtomicInteger();
            List<String> preview=new ArrayList<>();
            try(BailianRealtime client=new BailianRealtime()){
                java.util.concurrent.Callable<byte[]> pcm=()->read.getAndIncrement()<2?new byte[640]:null;
                if(prepared){
                    client.prepareLiveRecognition(endpoint);
                    need(client.liveRecognitionConnected()&&frames.get()==0,"ASR preparation uploaded audio");
                }
                String result=prepared?client.transcribePreparedLiveFrames(pcm,preview::add)
                    :client.transcribeLiveFrames(endpoint,pcm,preview::add);
                need(recognized&&result.equals("完整句子。")&&preview.equals(List.of(result)),"lost transcript after burst");
            }catch(java.io.IOException error){
                need(!recognized&&error.getMessage().startsWith("未识别到"),"unexpected ASR failure");
                need(previewOnly==error.getClass().getSimpleName().equals("MissingFinalTranscript"),"ASR recovery eligibility was incorrect");
            }
            need(sessions.get()==1&&frames.get()==2&&finish.get()==1,"ASR session, frames or finish were sent twice");
        }finally{timer.shutdownNow();server.stop(1000);}
    }

    private static void need(boolean condition,String message){if(!condition)throw new AssertionError(message);}
}
