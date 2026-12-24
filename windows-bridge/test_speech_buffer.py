import asyncio
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock
from aiohttp import WSMsgType
from aiohttp.test_utils import TestClient,TestServer
from bridge_http import create_app,ENGINE
from bridge_engine import Engine,ProviderError
from bridge_settings import Settings
from speech_buffer import SpeechBuffer,timed_chunks
from context_budget import fit_messages,ContextBudgetError


class BufferTests(unittest.TestCase):
    def test_sentence_not_split_at_eight_chars(self):
        b=SpeechBuffer(8,50,mode='legacy')
        self.assertEqual(b.feed('我们先把这句话完整地'),[])
        self.assertEqual(b.feed('说完。下一句'),['我们先把这句话完整地说完。'])
        self.assertEqual(b.feed('',final=True),['下一句'])

    def test_pause_uses_clause_and_protects_markup(self):
        b=SpeechBuffer(8,50,mode='legacy')
        self.assertEqual(b.feed('我们先等一等，然后再继续'),[])
        self.assertEqual(b.feed('',expired=True),['我们先等一等，'])
        self.assertEqual(b.feed('',final=True),['然后再继续'])
        b=SpeechBuffer(8,50,mode='legacy')
        self.assertEqual(b.feed('你好朋友，这是**重要，'),[])
        self.assertEqual(b.feed('',expired=True),['你好朋友，'])
        self.assertEqual(b.feed('',expired=True),[])

    def test_budget_keeps_pairs_and_current_input(self):
        messages=[{'role':'system','content':'规则'},
                  {'role':'user','content':'旧'*1000},{'role':'assistant','content':'回答'},
                  {'role':'user','content':'最近'},{'role':'assistant','content':'最近回答'},
                  {'role':'user','content':'现在'}]
        result,meta=fit_messages({'context_budget_bytes':100},messages)
        self.assertEqual(result,[messages[0],*messages[3:]])
        self.assertEqual(meta['history_dropped_messages'],2)
        self.assertEqual(len(messages),6)

    def test_mandatory_overflow_and_multimodal(self):
        with self.assertRaises(ContextBudgetError):fit_messages({'context_budget_bytes':4},[{'role':'system','content':'规则'},{'role':'user','content':'你好'}])
        _,m=fit_messages({'context_budget_bytes':10},[{'role':'user','content':[{'type':'text','text':'你好'},{'type':'image_url','image_url':{'url':'x'*10000}}]}])
        self.assertEqual(m['input_text_bytes'],6)


class AsyncTests(unittest.IsolatedAsyncioTestCase):
    async def test_budget_rejects_before_http(self):
        with tempfile.TemporaryDirectory() as d:
            engine=Engine(Settings(Path(d)/'c.json'))
            engine.http=AsyncMock()
            with self.assertRaises(ProviderError):
                async for _ in engine.model_chunks(engine.settings.values,[{'role':'user','content':'长'*10000}]):pass
            engine.http.post.assert_not_called()
            engine.http=None
            await engine.close()

    async def test_transport_and_application_pong(self):
        with tempfile.TemporaryDirectory() as d:
            app=create_app(Settings(Path(d)/'c.json'))
            client=TestClient(TestServer(app));await client.start_server()
            try:
                async with client.ws_connect('/ws',autoping=False) as ws:
                    await ws.ping(b'probe')
                    while True:
                        msg=await ws.receive(timeout=3)
                        if msg.type==WSMsgType.PONG:
                            self.assertEqual(msg.data,b'probe');break
                    await ws.send_json({'type':'ping'})
                    while True:
                        msg=await ws.receive(timeout=3)
                        if msg.type==WSMsgType.TEXT and json.loads(msg.data)['type']=='pong':break
            finally:await client.close()

    async def test_timeout_does_not_cancel_upstream_and_close_does(self):
        closed=asyncio.Event()
        async def source():
            try:
                await asyncio.sleep(.09)
                yield 'first'
                await asyncio.sleep(20)
            finally:closed.set()
        stream=timed_chunks(source(),20)
        self.assertIsNone(await anext(stream))
        values=[]
        while 'first' not in values:values.append(await anext(stream))
        self.assertFalse(closed.is_set())
        self.assertIsNone(await anext(stream))
        await stream.aclose()
        self.assertTrue(closed.is_set())

    async def run_stream(self,buffer_ms,stall):
        with tempfile.TemporaryDirectory() as d:
            s=Settings(Path(d)/'c.json');s.update({'tts_playback_buffer_ms':buffer_ms,'tts_text_wait_ms':100,'tts_phrase_policy':'legacy'})
            app=create_app(s);engine=app[ENGINE]
            async def model(cfg,messages):
                yield '这是第一句。'
                await asyncio.sleep(stall)
                yield '这是第二句。'
            async def synth(text,cfg):return b'\0\0'*4800 # 200ms PCM
            engine.model_chunks=model;engine.synthesize=synth
            client=TestClient(TestServer(app));await client.start_server()
            try:
                async with client.ws_connect('/ws') as ws:
                    # A transport ping/pong followed by normal application traffic.
                    await ws.ping(b'fixture')
                    await ws.send_json({'type':'send-text','data':{'content':'synthetic'}})
                    size=0
                    while True:
                        msg=await ws.receive(timeout=5)
                        if msg.type==WSMsgType.BINARY:size+=1
                        if msg.type==WSMsgType.TEXT:
                            data=json.loads(msg.data)
                            if data['type']=='local.activity' and data['data']['state']=='idle':break
                    self.assertGreater(size,0)
                    status=await (await client.get('/health')).json()
                    self.assertIsNotNone(status['sessions'][0]['last_received_at'])
                    self.assertEqual(status['sessions'][0]['heartbeat_seconds'],30)
                    return dict(engine.last_turn)
            finally:await client.close()

    async def test_lookahead_absorbs_short_model_stall(self):
        direct=await self.run_stream(0,.34)
        buffered=await self.run_stream(450,.34)
        self.assertGreater(direct.get('audio_gap_ms',0),80)
        self.assertEqual(buffered.get('audio_gap_count',0),0)
        self.assertLess(buffered['playback_buffer_wait_ms'],450)
        self.assertEqual(buffered['tts_segments'],2)

    async def test_long_stall_is_reported_not_hidden(self):
        result=await self.run_stream(100,.6)
        self.assertGreater(result.get('audio_gap_ms',0),150)
        self.assertEqual(result['stage'],'audio_sent')
