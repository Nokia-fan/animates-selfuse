import asyncio
import base64
import io
import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import AsyncMock
import wave
import aiohttp
from aiohttp import web
from aiohttp.test_utils import TestServer,TestClient
from bridge_engine import Engine,ProviderError
from bridge_settings import Settings,ConfigError
from bridge_http import create_app


class BailianTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp=tempfile.TemporaryDirectory();self.mode='ok';self.requests=[];self.events=[]
        self.started=asyncio.Event();self.closed=asyncio.Event();self.pcm=b'\x20\x01'*2400
        async def tts(request):
            self.assertEqual(request.headers['Authorization'],'Bearer private-test-key')
            self.assertEqual(request.query['model'],'qwen3-tts-flash-realtime')
            ws=web.WebSocketResponse();await ws.prepare(request)
            try:
                await ws.send_json({'type':'session.created'})
                config=await ws.receive_json();self.events.append(config['type'])
                self.assertEqual(config['session']['sample_rate'],24000)
                self.assertEqual(config['session']['mode'],'commit')
                await ws.send_json({'type':'session.updated'})
                for _ in range(2):self.events.append((await ws.receive_json())['type'])
                self.started.set()
                if self.mode=='hang':await ws.receive();return ws
                if self.mode=='error':
                    await ws.send_json({'type':'error','error':{'message':'private-test-key private transcript'}})
                    await ws.receive();return ws
                if self.mode!='empty':
                    for chunk in (self.pcm[:101],self.pcm[101:]):
                        await ws.send_json({'type':'response.audio.delta','delta':base64.b64encode(chunk).decode()})
                await ws.send_json({'type':'response.done','response':None if self.mode=='malformed' else {'status':'failed' if self.mode=='failed' else 'completed'}})
                if self.mode in ('empty','failed','malformed'):await ws.receive();return ws
                self.events.append((await ws.receive_json())['type'])
                await ws.send_json({'type':'session.finished'})
            finally:
                await ws.close();self.closed.set()
            return ws
        async def asr(request):
            self.assertEqual(request.headers['Authorization'],'Bearer private-test-key')
            payload=await request.json();self.requests.append(payload)
            if self.mode=='http503':return web.Response(status=503,text='private-test-key raw provider content')
            if self.mode=='invalid':return web.json_response({'choices':[{'message':{'content':'unfinished'},'finish_reason':'length'}]})
            data=json.dumps({'choices':[{'message':{'content':'你好，测试成功。'},'finish_reason':'stop'}]},ensure_ascii=False).encode()
            response=web.StreamResponse(headers={'Content-Type':'application/json'});await response.prepare(request)
            await response.write(data[:17]);await asyncio.sleep(.01);await response.write(data[17:]);await response.write_eof()
            return response
        app=web.Application();app.router.add_get('/api-ws/v1/realtime',tts);app.router.add_post('/compatible-mode/v1/chat/completions',asr)
        self.server=TestServer(app);await self.server.start_server()
        self.settings=Settings(Path(self.temp.name)/'config.json')
        self.settings.update({'tts_provider':'bailian','tts_api_base':str(self.server.make_url('/')).rstrip('/'),
            'tts_model':'qwen3-tts-flash-realtime','tts_voice':'Cherry','tts_api_key':'private-test-key','tts_rate':0,
            'tts_fallback_windows':False,'stt_provider':'bailian','stt_enabled':True,
            'stt_api_base':str(self.server.make_url('/compatible-mode/v1')),'stt_model':'qwen3-asr-flash','stt_api_key':'private-test-key'})
        self.engine=Engine(self.settings);self.engine.http=aiohttp.ClientSession()

    async def asyncTearDown(self):
        await self.engine.http.close();await self.server.close();self.temp.cleanup()

    async def test_pcm_lifecycle_and_fragmented_asr_json(self):
        result=await self.engine.synthesize('你好。',self.settings.values)
        self.assertEqual(result,self.pcm)
        self.assertEqual(self.events,['session.update','input_text_buffer.append','input_text_buffer.commit','session.finish'])
        await asyncio.wait_for(self.closed.wait(),1)
        text=await self.engine.transcribe(result,24000,1,self.settings.values)
        self.assertEqual(text,'你好，测试成功。')
        payload=self.requests[0];self.assertFalse(payload['stream'])
        self.assertNotIn('private-test-key',json.dumps(payload))
        self.assertEqual(payload['asr_options'],{'enable_itn':True,'language':'zh'})
        uri=payload['messages'][0]['content'][0]['input_audio']['data']
        with wave.open(io.BytesIO(base64.b64decode(uri.split(',',1)[1])),'rb') as wav:
            self.assertEqual((wav.getframerate(),wav.getnchannels(),wav.getsampwidth()),(24000,1,2))

    async def test_tts_errors_never_return_partial_audio_or_provider_text(self):
        for mode in ('error','empty','failed','malformed'):
            self.mode=mode
            with self.subTest(mode=mode),self.assertRaises(ProviderError) as caught:
                await self.engine.synthesize_online('你好。',self.settings.values)
            self.assertNotIn('private',str(caught.exception))

    async def test_cancel_closes_cloud_websocket(self):
        self.mode='hang'
        task=asyncio.create_task(self.engine.synthesize_online('你好。',self.settings.values))
        await asyncio.wait_for(self.started.wait(),1);task.cancel()
        with self.assertRaises(asyncio.CancelledError):await task
        await asyncio.wait_for(self.closed.wait(),1)

    async def test_asr_http_failure_and_truncation_are_not_submitted(self):
        self.mode='http503'
        with self.assertRaisesRegex(ProviderError,'HTTP 503') as caught:
            await self.engine.transcribe(self.pcm,24000,1,self.settings.values)
        self.assertNotIn('private',str(caught.exception))
        self.mode='invalid'
        with self.assertRaises(ProviderError):await self.engine.transcribe(self.pcm,24000,1,self.settings.values)

    async def test_model_change_clears_temporary_windows_fallback(self):
        cfg={**self.settings.values,'tts_fallback_windows':True}
        self.engine.synthesize_online=AsyncMock(side_effect=ProviderError('network'))
        self.engine.synthesize_local=AsyncMock(return_value=self.pcm)
        await self.engine.synthesize('Hello',cfg)
        self.engine.synthesize_online=AsyncMock(return_value=self.pcm)
        await self.engine.synthesize('Hello',cfg)
        self.engine.synthesize_online.assert_not_awaited()
        await self.engine.synthesize('Hello',{**cfg,'tts_model':'qwen3-tts-flash-realtime-next'})
        self.engine.synthesize_online.assert_awaited_once()

    async def test_config_public_redaction_and_invalid_provider_parameters(self):
        public=self.settings.public()
        self.assertTrue(public['tts_key_configured']);self.assertTrue(public['stt_key_configured'])
        self.assertNotIn('private-test-key',json.dumps(public))
        for changes in ({'tts_api_base':'http://example.com'}, {'tts_api_base':'https://example.com/api/v1'},
                        {'tts_model':'qwen3-tts-flash'},{'tts_rate':10},{'tts_api_base':'https://u:p@example.com'},
                        {'stt_api_base':'https://example.com/v1?key=secret'}):
            with self.subTest(changes=changes),self.assertRaises(ConfigError):self.settings.update(changes)
        async with TestClient(TestServer(create_app(self.settings))) as client:
            response=await client.get('/api/local/config');data=await response.json()
            self.assertEqual(data['tts_provider'],'bailian');self.assertNotIn('private-test-key',json.dumps(data))


if __name__=='__main__':unittest.main()
