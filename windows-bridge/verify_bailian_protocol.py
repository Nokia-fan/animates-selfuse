"""Real cloud STT/TTS through original PTT/continuous/audio wire; fixed model."""
import asyncio
import datetime
import json
from pathlib import Path
import wave
from aiohttp import WSMsgType
from aiohttp.test_utils import TestClient,TestServer
from bridge_settings import Settings,validate
from bridge_http import create_app,ENGINE
from bridge_protocol import serialize_audio_frame,decode_client_frame

WORK=Path(__file__).resolve().parent


async def main():
    source=Path((WORK/'native_runtime/bailian-live-path.txt').read_text(encoding='utf-8'))
    with wave.open(str(source/'fixed-test.wav'),'rb') as wav:rate=wav.getframerate();pcm=wav.readframes(wav.getnframes())
    stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
    folder=WORK/('bailian-protocol-'+stamp);folder.mkdir()
    result={'scope':'isolated synthetic utterance, real cloud STT/TTS, fixed local response, original wire; no real microphone/native rendering acceptance','modes':[]}
    for mode in ('ptt','continuous'):
        settings=Settings(folder/mode/'config-not-written.json')
        settings.values=validate({**Settings(WORK/'bridge_config.json').values,
            'tts_enabled':True,'tts_provider':'bailian','tts_api_base':'https://dashscope.aliyuncs.com',
            'tts_model':'qwen3-tts-flash-realtime','tts_voice':'Cherry','tts_rate':0,'tts_fallback_windows':False,
            'stt_provider':'bailian','stt_api_base':'https://dashscope.aliyuncs.com/compatible-mode/v1',
            'stt_model':'qwen3-asr-flash','stt_enabled':True,'stt_local_preview':False,
            'followup_enabled':False,'llm_memory_enabled':False,'diary_daily_enabled':False,
            'qq_enabled':False,'telegram_enabled':False,'emotion_enabled':False,'include_local_context':False,'summary_send_to_api':False})
        app=create_app(settings);engine=app[ENGINE]
        async def fixed_model(cfg,messages):yield '你好，语音测试成功。'
        engine.model_chunks=fixed_model
        record={'mode':mode,'received_audio_bytes':0,'received_audio_frames':0,'transcript_received':False}
        result['modes'].append(record)
        try:
            async with TestClient(TestServer(app)) as client:
                async with client.ws_connect('/ws?character=local_ani') as ws:
                    await ws.send_json({'type':'ptt.start' if mode=='ptt' else 'local.continuous.start'})
                    input_pcm=pcm if mode=='ptt' else b'\0\0'*(rate//4)+pcm+b'\0\0'*rate
                    size=rate*2//50
                    for offset in range(0,len(input_pcm),size):
                        await ws.send_bytes(serialize_audio_frame(input_pcm[offset:offset+size],rate,1))
                    if mode=='ptt':await ws.send_json({'type':'ptt.stop'})
                    async with asyncio.timeout(65):
                        while True:
                            msg=await ws.receive()
                            if msg.type==WSMsgType.TEXT:
                                event=json.loads(msg.data)
                                if event['type']=='user-transcription' and event.get('data',{}).get('final'):
                                    text=event['data']['text'];record['transcript_received']='语音接口测试' in text
                                if event['type']=='response.done':break
                            elif msg.type==WSMsgType.BINARY:
                                frame=decode_client_frame(msg.data)
                                if frame and frame['kind']=='audio':
                                    assert frame['sample_rate']==24000 and frame['channels']==1
                                    record['received_audio_bytes']+=len(frame['pcm']);record['received_audio_frames']+=1
                            else:raise RuntimeError('Bridge websocket closed')
                    await asyncio.sleep(.05)
                    record['turn']={k:v for k,v in engine.last_turn.items() if k in ('stage','tts_provider','tts_actual_provider','tts_first_request_duration_ms','first_audio_ms','audio_duration_ms','completed_ms','error')}
                    session=next(iter(engine.sessions.values()))
                    record['recognition_after_release_ms']=session.speech_status.get('recognition_after_release_ms')
                    record['passed']=bool(record['transcript_received'] and record['received_audio_bytes'] and record['turn']['stage']=='audio_sent' and record['turn']['tts_actual_provider']=='bailian')
        except Exception as exc:record['passed']=False;record['error_type']=type(exc).__name__
    result['passed']=all(r['passed'] for r in result['modes'])
    (folder/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (WORK/'native_runtime/bailian-protocol-path.txt').write_text(str(folder),encoding='utf-8')
    print(json.dumps({'evidence':str(folder/'verification.json'),**result},ensure_ascii=False))


if __name__=='__main__':asyncio.run(main())
