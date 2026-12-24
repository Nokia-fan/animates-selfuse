"""Synthetic PCM -> original wire -> local VAD -> real Windows STT -> mock reply."""
import asyncio
import json
import datetime
from pathlib import Path
import tempfile
import wave
from aiohttp.test_utils import TestClient,TestServer
from bridge_http import create_app,ENGINE
from bridge_settings import Settings
from bridge_protocol import serialize_audio_frame

async def main():
    root=Path(__file__).parent
    with wave.open(str(root/'native_runtime/windows-stt-synthetic.wav'),'rb') as w:
        rate=w.getframerate();pcm=w.readframes(w.getnframes())
    with tempfile.TemporaryDirectory(dir=root/'download_tmp',prefix='continuous-smoke-') as folder:
        settings=Settings(Path(folder)/'config.json');settings.update({'tts_enabled':False,'stt_enabled':True,'stt_provider':'windows'})
        app=create_app(settings);calls=[];events=[]
        async def mock(cfg,messages):calls.append(messages);yield 'mock response'
        app[ENGINE].model_chunks=mock
        async with TestClient(TestServer(app)) as client:
            async with client.ws_connect('/ws') as ws:
                async def read():
                    while True:
                        item=await ws.receive_json(timeout=20);events.append(item)
                        if item['type']=='response.done':return
                reader=asyncio.create_task(read())
                await ws.send_json({'type':'local.continuous.start'})
                content=b'\0'*(rate//3*2)+pcm+b'\0'*(rate*2)
                size=rate*2//10
                for offset in range(0,len(content),size):
                    await ws.send_bytes(serialize_audio_frame(content[offset:offset+size],rate))
                    await asyncio.sleep(.1)
                try:await asyncio.wait_for(reader,20)
                except TimeoutError:
                    session=next(iter(app[ENGINE].sessions.values()))
                    print(json.dumps({'events':events,'speech':session.speech_status,'active':session.continuous.active,'noise':session.continuous.noise,'hot':session.continuous.hot,'quiet':session.continuous.quiet},ensure_ascii=True))
                    raise
                assert len(calls)==1
                assert any(x['type']=='user-started-speaking' for x in events)
                assert any(x['type']=='user-stopped-speaking' for x in events)
                partials=[x for x in events if x['type']=='user-transcription' and not x['data']['final']]
                finals=[x for x in events if x['type']=='user-transcription' and x['data']['final']]
                assert finals and '你好' in finals[0]['data']['text']
                report={'synthetic_only':True,'network_provider_called':False,'original_binary_frames':True,'continuous_switch_event':True,'vad_auto_segment':True,'partial_count':len(partials),'final_text':finals[0]['data']['text'],'mock_reply_count':len(calls),'passed':True}
                (root/'native_runtime'/('continuous-smoke-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
                print(json.dumps(report,ensure_ascii=True))

if __name__=='__main__':asyncio.run(main())
