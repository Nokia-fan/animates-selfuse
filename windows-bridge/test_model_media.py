"""Local mocks only: protocol contracts and opt-in media input."""
import asyncio
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import AsyncMock, patch
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer
from bridge_http import create_app, ENGINE
from bridge_protocol import encode_field, serialize_audio_frame, decode_client_frame
from bridge_settings import Settings, ConfigError
from model_protocol import completion_payload
from bridge_engine import normalize_quiet_audio
from array import array


class Profiles(unittest.TestCase):
    def test_quiet_gain_is_limited_and_silence_is_unchanged(self):
        quiet=array('h',[500,-500]*160).tobytes()
        out=array('h');out.frombytes(normalize_quiet_audio(quiet,16000,1))
        self.assertEqual(max(out),12000)
        self.assertEqual(normalize_quiet_audio(b'\0'*640,16000,1),b'\0'*640)
        normal=array('h',[16000,-16000]*160).tobytes()
        self.assertEqual(normalize_quiet_audio(normal,16000,1),normal)

    def test_model_switch_never_inherits_other_model_reasoning(self):
        with tempfile.TemporaryDirectory() as folder:
            s = Settings(Path(folder)/'config.json')
            key = s.values['llm_api_base']+'\n'+s.values['llm_model']
            s.update({'reasoning_profiles': {key: {'protocol':'deepseek','mode':'off','effort':'high'}}})
            p = completion_payload(s.values, [])
            self.assertEqual(p['thinking'], {'type':'disabled'})
            self.assertNotIn('reasoning_effort', p)
            s.update({'llm_model':'different'})
            self.assertNotIn('thinking', completion_payload(s.values, []))
            self.assertNotIn('reasoning_effort', completion_payload(s.values, []))

    def test_distinct_protocols_and_invalid_effort(self):
        with tempfile.TemporaryDirectory() as folder:
            s=Settings(Path(folder)/'config.json'); key=s.values['llm_api_base']+'\n'+s.values['llm_model']
            for protocol, effort in [('deepseek','max'),('openai','medium')]:
                s.update({'reasoning_profiles':{key:{'protocol':protocol,'mode':'on','effort':effort}}})
                p=completion_payload(s.values, [])
                self.assertEqual(p['reasoning_effort'],effort)
                self.assertNotIn('temperature',p)
                self.assertEqual('max_completion_tokens' in p, protocol=='openai')
            with self.assertRaises(ConfigError):
                s.update({'reasoning_profiles':{key:{'protocol':'deepseek','mode':'on','effort':'medium'}}})
            self.assertTrue(s.update({'vision_enabled':True})['vision_enabled'])
            for prefix in ['stt']:
                with self.assertRaises(ConfigError): s.update({prefix+'_enabled': True})

    def test_windows_recognition_requires_no_api_address_or_secret(self):
        with tempfile.TemporaryDirectory() as folder:
            s=Settings(Path(folder)/'config.json')
            saved=s.update({'stt_provider':'windows','stt_language':'zh-CN','stt_enabled':True})
            self.assertTrue(saved['stt_enabled'])
            self.assertEqual(saved['stt_api_base'],'')
            self.assertFalse(saved['stt_key_configured'])
            with self.assertRaises(ConfigError):s.update({'stt_language':'unsupported'})


class Media(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.folder=tempfile.TemporaryDirectory(); self.settings=Settings(Path(self.folder.name)/'config.json')
        self.settings.update({'tts_enabled':False})
        self.app=create_app(self.settings); self.engine=self.app[ENGINE]
        self.captured=[]
        async def chunks(cfg,messages):
            self.captured.append((cfg,messages)); yield 'answer'
        self.engine.model_chunks=chunks
        self.client=TestClient(TestServer(self.app)); await self.client.start_server()

    async def asyncTearDown(self):
        await self.client.close(); self.folder.cleanup()

    async def done(self,ws):
        while True:
            message=json.loads((await ws.receive(timeout=3)).data)
            if message['type']=='response.done': return

    async def test_unconfigured_ptt_explains_without_calling_model(self):
        self.engine.transcribe=AsyncMock()
        async with self.client.ws_connect('/ws') as ws:
            await ws.send_json({'type':'ptt.start'})
            notice=json.loads((await ws.receive(timeout=2)).data)
            self.assertIn('语音识别尚未配置',notice['data']['text'])
            await ws.send_bytes(serialize_audio_frame(b'\0\0'*100,16000))
            await ws.send_json({'type':'ptt.stop'})
            await asyncio.sleep(.02)
            self.engine.transcribe.assert_not_awaited(); self.assertEqual(self.captured,[])

    async def test_typing_reaction_uses_no_model_request(self):
        async with self.client.ws_connect('/ws') as ws:
            for event,active in [('typing.start',True),('typing.stop',False)]:
                await ws.send_json({'type':event})
                message=json.loads((await ws.receive(timeout=2)).data)
                self.assertEqual(message,{'type':'local.typing','data':{'active':active}})
            self.assertEqual(self.captured,[])

    async def test_text_reply_finishes_and_clears_waiting_reaction(self):
        async with self.client.ws_connect('/ws') as ws:
            await ws.send_json({'type':'send-text','data':{'content':'hello'}})
            states=[]
            while True:
                message=json.loads((await ws.receive(timeout=2)).data)
                if message['type']=='local.activity':
                    states.append(message['data']['state'])
                    if states[-1]=='idle':break
            self.assertEqual(states,['thinking','idle'])

    async def test_typing_stop_during_model_wait_does_not_emit_idle(self):
        entered=asyncio.Event();release=asyncio.Event()
        original=self.engine.model_chunks
        async def delayed(*args,**kwargs):
            entered.set();await release.wait()
            async for token in original(*args,**kwargs):yield token
        self.engine.model_chunks=delayed
        async with self.client.ws_connect('/ws') as ws:
            await ws.send_json({'type':'send-text','data':{'content':'hello'}})
            await asyncio.wait_for(entered.wait(),2)
            await ws.send_json({'type':'typing.stop'})
            while True:
                message=json.loads((await ws.receive(timeout=2)).data)
                if message['type']=='local.activity':self.assertEqual(message['data']['state'],'thinking')
                if message['type']=='local.typing':break
            self.assertFalse(message['data']['active'])
            release.set();await self.done(ws)

    async def test_camera_default_off_and_explicit_one_turn_only(self):
        packet=encode_field(6,2,encode_field(3,2,b'fake-image')+encode_field(4,2,b'image/jpeg'))
        self.assertEqual(decode_client_frame(packet)['source'],'camera')
        async with self.client.ws_connect('/ws') as ws:
            await ws.send_bytes(packet)
            await ws.send_json({'type':'send-text','data':{'content':'first'}}); await self.done(ws)
            self.assertEqual(self.captured[-1][1][-1]['content'],'first')
            self.settings.update({'vision_enabled':True,'vision_api_base':'http://localhost:9999/v1','vision_model':'vision'})
            await ws.send_bytes(packet)
            await ws.send_json({'type':'send-text','data':{'content':'second'}}); await self.done(ws)
            cfg,messages=self.captured[-1]
            self.assertEqual(cfg['llm_model'],'vision')
            self.assertTrue(messages[-1]['content'][1]['image_url']['url'].startswith('data:image/jpeg;base64,'))
            await ws.send_json({'type':'send-text','data':{'content':'third'}}); await self.done(ws)
            cfg,messages=self.captured[-1]
            self.assertEqual(cfg['llm_model'],self.settings.values['llm_model'])
            self.assertNotIn('data:image/',json.dumps(messages))

    async def test_transcription_real_multipart_contract(self):
        async def transcribe(request):
            form=await request.post()
            self.assertEqual(form['model'],'mock-stt')
            self.assertTrue(form['file'].file.read().startswith(b'RIFF'))
            return web.json_response({'text':' recognized '})
        provider=web.Application(); provider.router.add_post('/audio/transcriptions',transcribe)
        server=TestServer(provider); await server.start_server()
        try:
            self.settings.update({'stt_enabled':True,'stt_api_base':str(server.make_url('/')).rstrip('/'),'stt_model':'mock-stt'})
            async with self.client.ws_connect('/ws') as ws:
                await ws.send_json({'type':'ptt.start'})
                await ws.send_bytes(serialize_audio_frame(b'\xe8\x03'*160,16000))
                await ws.send_json({'type':'ptt.stop'}); await self.done(ws)
                self.assertEqual(self.captured[-1][1][-1]['content'],'recognized')
        finally: await server.close()

    async def test_silent_microphone_has_visible_diagnostic_and_no_model_call(self):
        self.settings.update({'stt_provider':'windows','stt_enabled':True})
        self.engine.transcribe=AsyncMock()
        async with self.client.ws_connect('/ws') as ws:
            await ws.send_json({'type':'ptt.start'})
            await ws.send_bytes(serialize_audio_frame(b'\0\0'*1600,16000))
            await ws.send_json({'type':'ptt.stop'})
            while True:
                message=json.loads((await ws.receive(timeout=2)).data)
                if message['type']=='bot-transcription' and '静音' in message['data']['text']:break
            result=await(await self.client.get('/api/local/speech')).json()
            self.assertEqual(result['stage'],'failed')
            self.assertEqual(result['rms'],0)
            self.assertEqual(result['duration_ms'],100)
            self.engine.transcribe.assert_not_awaited()
            self.assertEqual(self.captured,[])

    async def test_live_preview_is_not_submitted_until_final_release(self):
        self.settings.update({'stt_provider':'windows','stt_enabled':True})
        instances=[]
        class FakeLive:
            def __init__(inner,rate,channels,language,preview):
                inner.preview=preview;inner.task=asyncio.get_running_loop().create_future();inner.closed=False;instances.append(inner)
            def feed(inner,pcm):asyncio.create_task(inner.preview('draft'))
            async def finish(inner,timeout):return 'final sentence'
            async def close(inner):inner.closed=True;inner.task.cancel()
        with patch('bridge_engine.WindowsLiveSTT',FakeLive):
            async with self.client.ws_connect('/ws') as ws:
                await ws.send_json({'type':'ptt.start'})
                await ws.send_bytes(serialize_audio_frame(b'\xe8\x03'*1600,16000))
                while True:
                    event=json.loads((await ws.receive(timeout=2)).data)
                    if event['type']=='user-transcription' and event['data']['text']=='draft':break
                self.assertFalse(event['data']['final']);self.assertEqual(self.captured,[])
                await ws.send_json({'type':'ptt.stop'});await self.done(ws)
                self.assertEqual(len(self.captured),1)
                self.assertEqual(self.captured[0][1][-1]['content'],'final sentence')
                self.assertTrue(instances[0].closed)

    async def test_reasoning_only_and_length_errors_are_visible(self):
        async def complete(request):
            return web.json_response({'choices':[{'message':{'content':None,'reasoning_content':'not for speech'},'finish_reason':'length'}]})
        provider=web.Application();provider.router.add_post('/chat/completions',complete)
        server=TestServer(provider); await server.start_server()
        try:
            self.settings.update({'llm_api_base':str(server.make_url('/')).rstrip('/'),'stream':False})
            from bridge_engine import Engine
            self.engine.model_chunks=Engine.model_chunks.__get__(self.engine)
            async with self.client.ws_connect('/ws') as ws:
                await ws.send_json({'type':'send-text','data':{'content':'hello'}});await self.done(ws)
                self.assertEqual(self.engine.last_turn['stage'],'failed')
                self.assertIn('Token',self.engine.last_turn['error'])
                self.assertEqual(self.engine.sessions[next(iter(self.engine.sessions))].history,[])
        finally:await server.close()


if __name__=='__main__':unittest.main()
