"""Isolated fixed utterance -> actual configured ASR/LLM/TTS, sink PCM. No user history or archive."""
import asyncio,datetime,json,time,wave
from pathlib import Path
from types import SimpleNamespace
import aiohttp
from bridge_engine import Engine,Session
from bridge_settings import Settings
from speech_words import warmup
WORK=Path(__file__).resolve().parent
class Sink:
 closed=False
 def __init__(self):self.bytes=0;self.events=[];self.first=None
 async def send_str(self,s):
  item=json.loads(s);self.events.append(item['type'])
 async def send_bytes(self,b):
  self.bytes+=len(b)
  if self.first is None:self.first=time.perf_counter()
async def main():
 cfg=dict(Settings(WORK/'bridge_config.json').values)
 cfg.update(telegram_enabled=False,qq_enabled=False,followup_enabled=False,llm_memory_enabled=False,auto_reflection=False,include_local_context=False,system_prompt='你是语音助手。请用自然的中文短句回答，不使用Markdown。')
 report={'scope':'fixed public synthetic WAV only; unchanged provider/model/reasoning/buffering, isolated Engine with no store or archive; received PCM is a sink, not actual speaker playback','model':cfg['llm_model'],'stt_provider':cfg['stt_provider'],'tts_provider':cfg['tts_provider'],'trials':[]}
 await asyncio.to_thread(warmup)
 for number in range(2):
  rows=[];trace=aiohttp.TraceConfig()
  async def request_start(session,ctx,p):
   kind='llm' if p.url.host==__import__('urllib.parse',fromlist=['urlsplit']).urlsplit(cfg['llm_api_base']).hostname else 'tts' if 'api-ws' in p.url.path else 'stt'
   ctx.row={'kind':kind};ctx.start=time.perf_counter();rows.append(ctx.row)
  async def connect_start(session,ctx,p):ctx.connect=time.perf_counter()
  async def connect_end(session,ctx,p):ctx.row['connect_total_ms']=round((time.perf_counter()-ctx.connect)*1000)
  async def dns_start(session,ctx,p):ctx.dns=time.perf_counter()
  async def dns_end(session,ctx,p):ctx.row['dns_ms']=round((time.perf_counter()-ctx.dns)*1000)
  async def request_end(session,ctx,p):ctx.row.update(status=p.response.status,headers_ms=round((time.perf_counter()-ctx.start)*1000))
  trace.on_request_start.append(request_start);trace.on_connection_create_start.append(connect_start);trace.on_connection_create_end.append(connect_end);trace.on_dns_resolvehost_start.append(dns_start);trace.on_dns_resolvehost_end.append(dns_end);trace.on_request_end.append(request_end)
  e=Engine(SimpleNamespace(values=cfg,path=WORK/'download_tmp/latency-isolated/config.json'));e.http=aiohttp.ClientSession(trace_configs=[trace]);sink=Sink();s=Session(e,sink,'local_ani')
  result={'trial':number+1};start=time.perf_counter()
  try:
   with wave.open(str(WORK/'native_runtime/windows-stt-synthetic.wav'),'rb') as w:rate=w.getframerate();pcm=w.readframes(w.getnframes())
   result['recording_ms']=round(len(pcm)*1000/(rate*2))
   at=time.perf_counter();text=await e.transcribe(pcm,rate,1,cfg);result['stt_ms']=round((time.perf_counter()-at)*1000);result['stt_nonempty']=bool(text.strip())
   await s.submit('这是固定接口延迟测试，无需记忆。请只回答：你好，今天也请保持好心情。')
   await asyncio.wait_for(s.queue.join(),90)
   keys=('stage','llm_first_token_ms','llm_first_content_ms','first_phrase_ready_ms','llm_done_ms','tts_first_request_ms','tts_first_chunk_ms','tts_first_request_duration_ms','tts_compute_ms','first_audio_ms','completed_ms','audio_duration_ms','audio_gap_ms','audio_gap_count','audio_max_gap_ms','playback_buffer_wait_ms','playback_initial_audio_ms','tts_segments','tts_actual_provider','reply_chars')
   result['turn']={k:v for k,v in e.last_turn.items() if k in keys};result['pcm_sent']=sink.bytes>0;result['recognition_to_audio_ms']=result['stt_ms']+e.last_turn.get('first_audio_ms',0);result['passed']=e.last_turn.get('stage')=='audio_sent'
  except Exception as ex:result['passed']=False;result['error_type']=type(ex).__name__
  finally:await e.close()
  result['requests']=rows;report['trials'].append(result)
 stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S');folder=WORK/('latency-check-'+stamp);folder.mkdir();(folder/'results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');(WORK/'native_runtime/latency-check-path.txt').write_text(str(folder),encoding='utf-8');print(json.dumps({'folder':str(folder),**report},ensure_ascii=False))
if __name__=='__main__':asyncio.run(main())

