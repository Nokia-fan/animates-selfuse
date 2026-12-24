"""Local stream fixture -> real SAPI -> original binary wire; no provider request."""
import asyncio
import json
from pathlib import Path
import tempfile
from aiohttp import WSMsgType
from aiohttp.test_utils import TestClient,TestServer
from bridge_http import create_app,ENGINE
from bridge_settings import Settings


async def main():
    with tempfile.TemporaryDirectory(dir=Path(__file__).parent/'download_tmp') as d:
        settings=Settings(Path(d)/'config.json');settings.update({'tts_provider':'windows','first_segment_chars':8})
        app=create_app(settings);engine=app[ENGINE]
        async def fixture(cfg,messages):
            await asyncio.sleep(.2)
            yield '<emotion:love>你好，我在这里。'
        engine.model_chunks=fixture
        client=TestClient(TestServer(app));await client.start_server()
        records=[]
        try:
            async with client.ws_connect('/ws') as ws:
                for _ in range(2):
                    await ws.send_json({'type':'send-text','data':{'content':'fixed local benchmark'}})
                    while True:
                        message=await ws.receive(timeout=8)
                        if message.type==WSMsgType.TEXT and json.loads(message.data)['type']=='local.activity' and json.loads(message.data)['data']['state']=='idle':break
                    records.append(dict(engine.last_turn))
        finally:await client.close()
        output={'method':'200ms synthetic LLM, real Windows TTS, original binary audio, not real provider or speaker latency','turns':records}
        from datetime import datetime
        path=Path(__file__).parent.parent/'outputs/20261113/character-recovery'/('local-response-benchmark-'+datetime.now().strftime('%Y%m%d-%H%M%S')+'.json')
        path.write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps(output,ensure_ascii=False))


if __name__=='__main__':asyncio.run(main())
