"""Fixed simulated LLM timing + real current TTS A/B, no user archive or microphone."""
import asyncio,datetime,json,time,wave
from pathlib import Path
from types import SimpleNamespace
import aiohttp
from bridge_engine import Engine,Session
from bridge_protocol import decode_client_frame
from bridge_settings import Settings
from speech_tail import stretch_tail
WORK=Path(__file__).resolve().parent
class Sink:
 closed=False
 def __init__(self,rate):self.rate=rate;self.pcm=bytearray();self.began=None
 async def send_str(self,value):pass
 async def send_bytes(self,value):
  pcm=decode_client_frame(value)['pcm'];now=time.perf_counter()
  if self.began is None:self.began=now
  gap=now-self.began-len(self.pcm)/(self.rate*2)
  if gap>.05:self.pcm.extend(b'\0\0'*round(gap*self.rate))
  self.pcm.extend(pcm)
async def main():
 cfg=dict(Settings(WORK/'bridge_config.json').values);cfg.update(telegram_enabled=False,qq_enabled=False,followup_enabled=False,llm_memory_enabled=False,include_local_context=False,auto_reflection=False,emotion_enabled=False,tts_fallback_windows=False)
 folder=WORK/('speech-naturalness-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));folder.mkdir();report={'scope':'fixed simulated 180ms LLM cadence + actual configured TTS; PCM sink, not original speaker or human listening','cases':[]}
 async def model(*args):yield '我今天吃饭的时候，想起一件很有意思的事情。';await asyncio.sleep(.18);yield '等会儿我们可以一起聊聊。'
 for name,prefetch,grace,tail in [('serial',1,0,0),('prefetch',2,0,120),('coalesce',2,200,120)]:
  values={**cfg,'tts_prefetch':prefetch,'tts_coalesce_wait_ms':grace,'tts_tail_stretch_ms':tail};e=Engine(SimpleNamespace(values=values,path=WORK/'download_tmp/naturalness/config.json'));e.http=aiohttp.ClientSession();e.model_chunks=model;sink=Sink(cfg['sample_rate']);s=Session(e,sink,'local_ani')
  try:
   await s.submit('固定语音连贯性测试');await asyncio.wait_for(s.queue.join(),95)
   keys=('stage','first_audio_ms','completed_ms','tts_segments','tts_compute_ms','audio_duration_ms','audio_gap_count','audio_gap_ms','audio_max_gap_ms','tail_stretch_ms','tail_stretch_events','playback_buffer_wait_ms','tts_first_provider_pcm_ms','tts_actual_provider')
   result={'name':name,'metrics':{k:v for k,v in e.last_turn.items() if k in keys},'passed':e.last_turn['stage']=='audio_sent','fallback_observed':any(x['type']=='tts_fallback' for x in e.events)}
   with wave.open(str(folder/(name+'.wav')),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(cfg['sample_rate']);w.writeframes(sink.pcm)
   report['cases'].append(result)
  finally:await e.close()
 # Render the guarded tail variant from the same fixed audio, without another API call.
 raw=bytes(sink.pcm);began=time.perf_counter();extended,added=stretch_tail(raw,cfg['sample_rate'],120);report['tail_variant']={'added_ms':added,'compute_ms':round((time.perf_counter()-began)*1000),'guarded_noop':not added}
 with wave.open(str(folder/'guarded-tail.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(cfg['sample_rate']);w.writeframes(extended)
 (folder/'results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');(WORK/'native_runtime/speech-naturalness-path.txt').write_text(str(folder),encoding='utf-8');print(json.dumps({'folder':str(folder),**report},ensure_ascii=False))
if __name__=='__main__':asyncio.run(main())
