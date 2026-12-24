import asyncio
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import AsyncMock
from aiohttp import WSMsgType
from aiohttp.test_utils import TestClient,TestServer
from bridge_engine import Engine,ProviderError
from bridge_settings import Settings
from bridge_http import create_app,ENGINE
from expression_stream import ExpressionStream,allowed_effects


class ExpressionTests(unittest.TestCase):
    def test_runtime_ani_id_accepts_her_catalog_effects(self):
        self.assertIn('excitement', allowed_effects('ani_01'))
        self.assertEqual(allowed_effects('local_ani_01'), allowed_effects('ani'))
        parser = ExpressionStream('ani_01')
        self.assertEqual(parser.feed('<emotion:excitement>真的呀！'),
                         [('effect', 'excitement'), ('text', '真的呀！')])

    def test_every_split_hides_metadata_and_rejects_other_role_effects(self):
        text='<emotion:love>你好。<emotion:confused>这是不支持的。<emotion:angry>请停下。'
        for split in range(len(text)+1):
            parser=ExpressionStream('yuki_01')
            events=parser.feed(text[:split])+parser.feed(text[split:])+parser.feed('',True)
            self.assertEqual(''.join(v for k,v in events if k=='text'),'你好。这是不支持的。请停下。')
            self.assertEqual([v for k,v in events if k=='effect'],['love','angry'])
        self.assertEqual(allowed_effects('local_raccoon'),[])

    def test_incomplete_metadata_never_becomes_speech(self):
        parser=ExpressionStream('local_ani')
        self.assertEqual(parser.feed('你好<emotion:lo')+parser.feed('',True),[('text','你好')])


class LatencyTests(unittest.IsolatedAsyncioTestCase):
    async def test_fallback_circuit_and_changed_provider_retry(self):
        with tempfile.TemporaryDirectory() as d:
            engine=Engine(Settings(Path(d)/'c.json'))
            engine.synthesize_online=AsyncMock(side_effect=ProviderError('offline'))
            engine.synthesize_local=AsyncMock(return_value=b'pcm')
            cfg=engine.settings.values
            self.assertEqual(await engine.synthesize('a',cfg),b'pcm')
            await engine.synthesize('b',cfg)
            self.assertEqual(engine.synthesize_online.await_count,1)
            await engine.synthesize('c',{**cfg,'tts_voice':'other'})
            self.assertEqual(engine.synthesize_online.await_count,2)
            with self.assertRaises(ProviderError):await engine.synthesize('d',{**cfg,'tts_fallback_windows':False})
            await engine.close()

    async def test_effects_follow_phrases_without_second_model_call(self):
        with tempfile.TemporaryDirectory() as d:
            app=create_app(Settings(Path(d)/'c.json'));engine=app[ENGINE];calls=[]
            async def chunks(cfg,messages):
                calls.append(messages)
                for token in ['<emo','tion:love>你好呀。','<emotion:angry>请不要这样。']:yield token
            engine.model_chunks=chunks;engine.synthesize=AsyncMock(return_value=b'\0\0'*240)
            client=TestClient(TestServer(app));await client.start_server()
            try:
                async with client.ws_connect('/ws') as ws:
                    await ws.send_json({'type':'send-text','data':{'content':'fixture'}})
                    events=[]
                    while True:
                        msg=await ws.receive(timeout=5)
                        if msg.type==WSMsgType.TEXT:
                            item=json.loads(msg.data);events.append(item)
                            if item['type']=='response.done':break
                    self.assertEqual(len(calls),1)
                    self.assertEqual([e['data']['id'] for e in events if e['type']=='effect.start'],['love','angry'])
                    self.assertTrue(all('<emotion:' not in c.args[0] for c in engine.synthesize.await_args_list))
                    self.assertEqual(engine.last_turn['emotion_effects'],2)
                    self.assertIn('llm_first_content_ms',engine.last_turn)
                    response=await client.post('/api/local/effect',json={'effect':'confused'},headers={'X-Animates-Console':'1'})
                    self.assertEqual(response.status,400)
            finally:await client.close()


if __name__=='__main__':unittest.main()
