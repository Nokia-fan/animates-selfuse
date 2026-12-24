"""Two real TTS calls through the new buffer, fixed local model, isolated DB."""
import asyncio
import datetime
import json
from pathlib import Path
from aiohttp import WSMsgType
from aiohttp.test_utils import TestClient,TestServer
from bridge_settings import Settings,validate
from bridge_http import create_app,ENGINE
from bridge_protocol import decode_client_frame

WORK=Path(__file__).resolve().parent


async def main():
    stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
    folder=WORK/('speech-flow-live-'+stamp);folder.mkdir()
    settings=Settings(folder/'config-not-written.json')
    settings.values=validate({**Settings(WORK/'bridge_config.json').values,'tts_phrase_policy':'hybrid','tts_audio_reserve_ms':1200,
        'tts_playback_buffer_ms':900,'tts_fallback_windows':False,'tts_enabled':True,'stt_enabled':False,'emotion_enabled':False,
        'llm_memory_enabled':False,'diary_daily_enabled':False,'followup_enabled':False,'qq_enabled':False,'telegram_enabled':False,
        'include_local_context':False,'summary_send_to_api':False})
    app=create_app(settings);engine=app[ENGINE]
    async def model(cfg,messages):
        yield '你好呀。今天的天气不错。';await asyncio.sleep(.3);yield '我们可以出去散步。'
    engine.model_chunks=model
    result={'scope':'fixed local model, two real Bailian TTS requests, isolated original audio websocket; no LLM or personal record upload',
        'frames':0,'bytes':0}
    try:
        async with TestClient(TestServer(app)) as client:
            async with client.ws_connect('/ws') as ws:
                await ws.send_json({'type':'send-text','data':{'content':'固定实验'}})
                async with asyncio.timeout(35):
                    while True:
                        msg=await ws.receive()
                        if msg.type==WSMsgType.TEXT and json.loads(msg.data)['type']=='response.done':break
                        if msg.type==WSMsgType.BINARY:
                            frame=decode_client_frame(msg.data)
                            if frame and frame['kind']=='audio':result['frames']+=1;result['bytes']+=len(frame['pcm'])
                result['turn']={k:v for k,v in engine.last_turn.items() if k in ('stage','tts_actual_provider','tts_segments','tts_first_request_duration_ms',
                    'first_audio_ms','playback_buffer_wait_ms','playback_initial_audio_ms','audio_gap_count','audio_gap_ms','coalesced_sentences','word_boundaries','completed_ms','error')}
                result['passed']=bool(result['frames']>0 and result['turn']['stage']=='audio_sent' and result['turn']['tts_actual_provider']=='bailian'
                    and result['turn']['tts_segments']==2 and result['turn']['coalesced_sentences']>=1)
    except Exception as exc:result['passed']=False;result['failure_type']=type(exc).__name__
    (folder/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (WORK/'native_runtime/speech-flow-live-path.txt').write_text(str(folder),encoding='utf-8')
    print(json.dumps({'folder':str(folder),**result},ensure_ascii=False))


if __name__=='__main__':asyncio.run(main())
