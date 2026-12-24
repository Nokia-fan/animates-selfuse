import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.Collections;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicLong;
import java.util.function.LongSupplier;
import local.animates.selfuse.*;
import org.json.JSONObject;

/** Host-only benchmark using the trial's actual ASR, model and TTS clients. */
public final class VoiceLatencyBench {
    private static final int FRAME_BYTES = 640;

    public static void main(String[] args) throws Exception {
        JSONObject config = new JSONObject(new BufferedReader(new InputStreamReader(System.in, "UTF-8")).readLine());
        ClientConfig chat = ClientConfig.fromJson(config.getJSONObject("chat"));
        VoiceConfig.Endpoint recognition = endpoint(config, "stt");
        VoiceConfig.Endpoint synthesis = endpoint(config, "tts");
        int windows = Integer.parseInt(args[0]);
        int turns = Integer.parseInt(args[1]);
        int gapSeconds = Integer.parseInt(args[2]);
        int prepareMs = Integer.parseInt(args[7]);
        boolean paired=Boolean.parseBoolean(args[8]);
        boolean modelHeadAb=Boolean.parseBoolean(args[9]);
        byte[][] fixtures = {Files.readAllBytes(Path.of(args[3])), Files.readAllBytes(Path.of(args[5]))};
        int[] endOfSpeech = {Integer.parseInt(args[4]), Integer.parseInt(args[6])};
        ScheduledExecutorService timer = Executors.newSingleThreadScheduledExecutor(r -> daemon(r, "bench-pcm-timer"));
        ExecutorService workers = Executors.newCachedThreadPool(r -> daemon(r, "bench-worker"));
        try {
            for (int w = 1; w <= windows; w++) {
                for (int i = 1; i <= turns; i++) {
                    int clip = ((paired||modelHeadAb)?(i-1)/2:i-1) % fixtures.length;
                    boolean preconnect=prepareMs>0&&(!paired||((w+i+clip)&1)!=0);
                    boolean modelHead=modelHeadAb&&((w+i+clip)&1)!=0;
                    BailianRealtime prepared=null;
                    Future<?> readiness=null;
                    if(preconnect){
                        BailianRealtime service=new BailianRealtime();
                        prepared=service;
                        readiness=workers.submit(()->{service.prepareLiveRecognition(recognition);return null;});
                        Thread.sleep(prepareMs);
                    }
                    Trial trial = new Trial(timer, workers, recognition, synthesis, chat, fixtures[clip],endOfSpeech[clip],prepared,readiness,modelHead);
                    JSONObject result = trial.run().put("window", w).put("turn", i).put("fixture", clip + 1)
                        .put("asrPreparationRequested",preconnect);
                    System.out.println(result);
                    Thread.sleep(1100);
                }
                if (w < windows) Thread.sleep(gapSeconds * 1000L);
            }
        } finally {
            workers.shutdownNow();
            timer.shutdownNow();
        }
    }

    private static Thread daemon(Runnable r, String name) {
        Thread t = new Thread(r, name);
        t.setDaemon(true);
        return t;
    }

    private static VoiceConfig.Endpoint endpoint(JSONObject config, String type) {
        JSONObject in = config.getJSONObject(type);
        VoiceConfig.Endpoint o = new VoiceConfig.Endpoint();
        o.enabled = true;
        o.base = in.getString("base");
        o.model = in.getString("model");
        o.key = in.getString("key");
        o.voice = in.optString("voice", "");
        o.pitch = in.optDouble("pitch", 1);
        o.speed = in.optDouble("rate", 1);
        o.protocol = type.equals("tts") ? "cosyvoice" : "bailian-realtime";
        o.format = "pcm";
        o.sampleRate = type.equals("tts") ? 24000 : 16000;
        return o;
    }

    private static final class Trial {
        private final ScheduledExecutorService timer;
        private final ExecutorService workers;
        private final VoiceConfig.Endpoint asrEndpoint, ttsEndpoint;
        private final ClientConfig template;
        private final byte[] audio;
        private final int speechEndMs;
        private BailianRealtime asr;
        private final BailianRealtime tts = new BailianRealtime();
        private final Future<?> readiness;
        private final ApiClient model = new ApiClient();
        private final ApiClient warmModel;
        private final AtomicLong modelWarmFinished=new AtomicLong(-1);
        private final BlockingQueue<String> phrases = new LinkedBlockingQueue<>();
        private final AtomicLong caption = new AtomicLong(-1), modelFirst = new AtomicLong(-1), textToTts = new AtomicLong(-1);
        private final AtomicLong firstPcm = new AtomicLong(-1), audioReady = new AtomicLong(-1);
        private final SpeechStartBuffer buffer;
        private final long started = System.nanoTime();
        private Future<?> ttsTask;
        private long recognized = -1, modelStart = -1;
        private int offset;
        private boolean warmUsed;
        private volatile boolean modelDone;

        Trial(ScheduledExecutorService timer, ExecutorService workers, VoiceConfig.Endpoint asrEndpoint,
                VoiceConfig.Endpoint ttsEndpoint, ClientConfig template, byte[] audio, int speechEndMs,
                BailianRealtime prepared, Future<?> readiness,boolean modelHead) {
            this.timer = timer; this.workers = workers;
            this.asrEndpoint = asrEndpoint; this.ttsEndpoint = ttsEndpoint; this.template = template;
            this.audio = audio; this.speechEndMs = speechEndMs;
            this.asr = prepared==null?new BailianRealtime():prepared;this.readiness=readiness;
            warmModel=modelHead?new ApiClient():null;
            this.buffer = new SpeechStartBuffer(700, 450, (pcm, first) -> {
                if (first) audioReady.compareAndSet(-1, now());
            });
        }

        private long now() { return TimeUnit.NANOSECONDS.toMillis(System.nanoTime()-started); }

        private byte[] frame() throws InterruptedException {
            long wait = (offset / FRAME_BYTES) * 20L - now();
            if (wait > 0) Thread.sleep(wait);
            if (offset >= audio.length) return null;
            byte[] next = Arrays.copyOfRange(audio, offset, offset + FRAME_BYTES);
            offset += FRAME_BYTES;
            return next;
        }

        private synchronized void startTts() {
            if (ttsTask != null) return;
            ttsTask = workers.submit(() -> {
                tts.speakDeltas(ttsEndpoint, phrases, (pcm, first) -> {
                    synchronized (buffer) {
                        if (firstPcm.compareAndSet(-1, now())) timer.schedule(() -> {
                            synchronized (buffer) { buffer.tick(now()); }
                        }, 450, TimeUnit.MILLISECONDS);
                        buffer.offer(pcm, now());
                    }
                });
                synchronized (buffer) { buffer.finish(); }
                return null;
            });
        }

        private void chain() throws Exception {
            java.util.function.Consumer<String> preview = text -> {
                if (caption.compareAndSet(-1, now())) startTts();
            };
            if(readiness!=null){
                try{readiness.get();warmUsed=asr.liveRecognitionConnected();}
                catch(ExecutionException failed){warmUsed=false;}
                if(!warmUsed){asr.close();asr=new BailianRealtime();}
            }
            String question = warmUsed ? asr.transcribePreparedLiveFrames(this::frame,preview)
                : asr.transcribeLiveFrames(asrEndpoint,this::frame,preview);
            recognized = now();
            startTts();
            ClientConfig chat = ClientConfig.fromJson(template.json(true));
            chat.systemPrompt = AniEffectStream.decorate(SpokenPhrases.prompt(AniDefaults.PERSONA));
            SpokenPhrases spoken = new SpokenPhrases(text -> {
                textToTts.compareAndSet(-1, now());
                phrases.offer(text);
            },true);
            AniEffectStream visible = new AniEffectStream(ignored -> {});
            modelStart = now();
            model.executeVoice(chat, Collections.emptyList(), question, new ApiClient.Listener() {
                public void delta(String text) {
                    String part = visible.accept(text);
                    if (!part.trim().isEmpty()) modelFirst.compareAndSet(-1, now());
                    spoken.append(part);
                }
                public void complete(String text) { modelDone = true; }
                public void error(String ignored) {}
            });
            spoken.append(visible.tail()); spoken.finish(); finishInput();
            if (!modelDone) throw new IllegalStateException("Model response did not complete");
            ttsTask.get();
        }

        private void finishInput() { phrases.offer(""); }

        private JSONObject run() throws Exception {
            String failure = null;
            if(warmModel!=null)workers.submit(()->{warmModel.prepareVoiceTransport(template);modelWarmFinished.set(now());});
            Future<?> job = workers.submit(() -> { chain(); return null; });
            try { job.get(speechEndMs + 20000L, TimeUnit.MILLISECONDS); }
            catch (TimeoutException e) { failure = "deadline"; }
            catch (ExecutionException e) {
                failure = recognized < 0 ? "asr" : !modelDone ? "model" : "tts";
            } finally {
                if (failure != null) { if(readiness!=null)readiness.cancel(true);asr.cancel();tts.cancel();model.cancel();finishInput();job.cancel(true); }
                if(warmModel!=null)warmModel.cancel();
            }
            if (audioReady.get() < 0 && failure == null) failure = "no_pcm";
            return new JSONObject().put("speechEndMs", speechEndMs).put("firstCaptionMs", value(caption.get()))
                .put("asrFinalMs", value(recognized)).put("modelRequestMs", value(modelStart)).put("modelFirstMs", value(modelFirst.get()))
                .put("firstTtsTextMs", value(textToTts.get())).put("firstPcmMs", value(firstPcm.get()))
                .put("playbackReadyMs", value(audioReady.get())).put("endToReadyMs", audioReady.get() < 0 ? JSONObject.NULL : audioReady.get()-speechEndMs)
                .put("asrPrepared",warmUsed)
                .put("modelHead",warmModel!=null).put("modelWarmFinishedMs",value(modelWarmFinished.get()))
                .put("failure", failure == null ? JSONObject.NULL : failure);
        }

        private static Object value(long ms) { return ms < 0 ? JSONObject.NULL : ms; }
    }
}
