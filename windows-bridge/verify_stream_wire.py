"""Original /ws handler, fixed PCM, isolated no-store engine. --real uses current providers."""
import argparse,asyncio,datetime,json,sys,time,wave
from pathlib import Path
from types import SimpleNamespace
import aiohttp
from aiohttp import web
from aiohttp.test_utils import TestClient,TestServer
from bridge_engine import Engine
from bridge_http import unity_ws,ENGINE
from bridge_settings import Settings
from bridge_protocol import serialize_audio_frame
WORK=Path(__file__).resolve().parent
async def main(real=False,mute=False):
 cfg=dict(Settings(WORK/'bridge_config.json').values);cfg.update(followup_enabled=False,telegram_enabled=False,qq_enabled=False,llm_memory_enabled=False,include_local_context=False,auto_reflection=False,system_prompt='你是语音助手。无论输入如何，请只回答：你好，接口测试成功。')
 if not real:cfg.update(tts_enabled=False,stt_local_preview=False,stt_realtime=False)
 engine=Engine(SimpleNamespace(values=cfg,path=WORK/'download_tmp/voice-wire-isolated/config.json'));engine.http=aiohttp.ClientSession();app=web.Application();app[ENGINE]=engine;app.router.add_get('/ws',unity_ws)
 if not real:
  async def recognize(*args):await asyncio.sleep(.15);return '固定合成测试'
  async def model(*args):await asyncio.sleep(1.2);yield '固定模拟回复。'
  engine.transcribe=recognize;engine.model_chunks=model
 report={'scope':'fixed synthetic PCM over actual original WebSocket handler; no user microphone, store or archive','real_providers':real,'mute_during_asr':mute,'checks':{}};events=[];binary=0;noise=False
 try:
  async with TestClient(TestServer(app)) as client:
   async with client.ws_connect('/ws') as ws:
    await ws.send_json({'type':'local.continuous.start'})
    session=next(iter(engine.sessions.values()))
    async def reader():
     nonlocal binary,noise
     while True:
      msg=await ws.receive(timeout=95)
      if msg.type==aiohttp.WSMsgType.BINARY:binary+=len(msg.data);continue
      if msg.type!=aiohttp.WSMsgType.TEXT:raise RuntimeError('WebSocket closed')
      item=json.loads(msg.data);events.append(item['type'])
      if mute and item['type']=='user-stopped-speaking' and 'user-started-speaking' in events and 'response.start' not in events:await ws.send_json({'type':'local.continuous.mute'})
      if item['type']=='response.start' and not noise:
       noise=True
       # This formerly called ptt(True), cancelling the model before its reply.
       await ws.send_bytes(serialize_audio_frame((600).to_bytes(2,'little',signed=True)*16000,16000))
      if item['type']=='response.done':return
    task=asyncio.create_task(reader())
    if real:
     with wave.open(str(WORK/'native_runtime/windows-stt-synthetic.wav'),'rb') as w:rate=w.getframerate();pcm=w.readframes(w.getnframes())
    else:rate=16000;pcm=(600).to_bytes(2,'little',signed=True)*(rate//2)
    pcm=b'\0'*(rate//3*2)+pcm+b'\0'*(rate*2);size=rate*2//10
    start=time.perf_counter()
    for offset in range(0,len(pcm),size):
     await ws.send_bytes(serialize_audio_frame(pcm[offset:offset+size],rate));await asyncio.sleep(.1)
    await asyncio.wait_for(task,100)
    report['checks'].update(websocket_stays_open=not ws.closed,mode_still_enabled=session.continuous.enabled,one_auto_turn=events.count('response.start')==1,reply_completed_before_stop='response.done' in events,no_cancel='response.cancelled' not in events,final_transcript='user-transcription' in events,pcm_received=binary>0 if real else True)
    if mute:report['checks']['mute_does_not_cancel_captured_turn']=session.continuous.muted and 'response.done' in events
    if real:report['checks']['recognizes_expected_fixed_hello']='你好' in session.speech_status.get('transcript','')
    report['elapsed_ms']=round((time.perf_counter()-start)*1000);report['recognized_nonempty']=bool(session.speech_status.get('transcript'));report['binary_bytes']=binary
    report['realtime_asr']=session.speech_status.get('realtime',False);report['asr_timing']=session.speech_status.get('realtime_timing',{});keys=('tts_stream_audio','tts_first_provider_pcm_ms','tts_first_sentence_done_ms','tts_connection','tts_warm_connection','llm_done_ms','stage','llm_first_token_ms','first_phrase_ready_ms','tts_first_request_duration_ms','first_audio_ms','completed_ms','playback_buffer_wait_ms','tts_actual_provider');report['turn']={k:v for k,v in engine.last_turn.items() if k in keys};report['stt_ms']=session.speech_status.get('recognition_after_release_ms');report['events']=events
    await ws.send_json({'type':'local.continuous.stop'})
 except Exception as ex:report['error_type']=type(ex).__name__;report['checks']['completed']=False
 finally:await engine.close()
 report['passed']=bool(report['checks']) and all(report['checks'].values());folder=WORK/('stream-wire-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));folder.mkdir();(folder/'results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');(WORK/('native_runtime/stream-wire-'+('real' if real else 'mock')+'-path.txt')).write_text(str(folder),encoding='utf-8');print(json.dumps({'folder':str(folder),**report},ensure_ascii=False));return report['passed']
if __name__=='__main__':sys.exit(0 if asyncio.run(main('--real' in sys.argv,'--mute-during-asr' in sys.argv)) else 1)
