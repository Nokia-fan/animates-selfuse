import asyncio
import json
from pathlib import Path
import tempfile
import unittest
from aiohttp import WSMsgType
from aiohttp.test_utils import TestClient,TestServer
from bridge_http import create_app,ENGINE
from bridge_settings import Settings
from speech_buffer import SpeechBuffer
from speech_words import safe_boundary


class BoundaryTests(unittest.TestCase):
    def test_partial_weather_suffix_is_retained(self):
        self.assertEqual(safe_boundary('今天的天',3,lookahead=1,minimum=1),2)
        text='补充说明'*19+'今天的天气不错我们可以去公园散步。'
        b=SpeechBuffer(14,50);parts=[]
        for char in text:parts+=b.feed(char)
        parts+=b.feed('',final=True)
        self.assertEqual(''.join(parts),text)
        self.assertFalse(any(p.endswith('天') for p in parts))

    def test_short_preamble_and_burst_sentences_share_context(self):
        b=SpeechBuffer(14,50)
        self.assertEqual(b.feed('我觉得，'),[])
        self.assertEqual(b.feed('',expired=True),[])
        self.assertEqual(b.feed('我们可以先看看今天的天气。'),['我觉得，我们可以先看看今天的天气。'])
        b=SpeechBuffer(14,50)
        self.assertEqual(b.feed('你好呀。今天的天气不错。'),['你好呀。今天的天气不错。'])

    def test_ascii_period_does_not_end_an_incomplete_identifier(self):
        b=SpeechBuffer(14,50)
        self.assertEqual(b.feed('response.audio.'),[])
        self.assertEqual(b.feed('',expired=True),[])
        self.assertEqual(b.feed('delta'),[])
        self.assertEqual(b.feed('',final=True),['response.audio.delta'])

    def test_digits_units_links_and_emphasis_not_cut(self):
        for text in ('补充说明'*18+'延迟为1200毫秒然后继续输出。',
                     '请先阅读[相关说明](https://example.com/weather)再讨论**今天的天气**。'):
            b=SpeechBuffer(14,50);parts=[]
            for c in text:parts+=b.feed(c)
            parts+=b.feed('',final=True)
            self.assertEqual(''.join(parts),text)
            self.assertFalse(any(p.endswith(('1200','毫','https://example.','**今天的天')) for p in parts))


class AdaptiveBufferTests(unittest.IsolatedAsyncioTestCase):
    async def run_case(self,wait,reserve,first_ms,stall,mode='legacy'):
        with tempfile.TemporaryDirectory() as d:
            settings=Settings(Path(d)/'config.json');settings.update({'tts_phrase_policy':mode,'tts_audio_reserve_ms':reserve,
                'tts_playback_buffer_ms':wait,'tts_text_wait_ms':100,'emotion_enabled':False})
            app=create_app(settings);engine=app[ENGINE]
            async def model(cfg,messages):
                yield '这是第一段完整的话。';await asyncio.sleep(stall);yield '这是第二段完整的话。'
            async def synth(text,cfg):
                await asyncio.sleep(.03)
                return b'\x20\x00'*(24*(first_ms if '第一' in text else 300))
            engine.model_chunks=model;engine.synthesize=synth
            async with TestClient(TestServer(app)) as client:
                async with client.ws_connect('/ws') as ws:
                    await ws.send_json({'type':'send-text','data':{'content':'固定缓冲测试'}})
                    while True:
                        msg=await ws.receive(timeout=4)
                        if msg.type==WSMsgType.TEXT and json.loads(msg.data)['type']=='response.done':break
                    await asyncio.sleep(.01)
                    return {k:v for k,v in engine.last_turn.items() if k in ('stage','playback_buffer_wait_ms','playback_initial_audio_ms','first_audio_ms','audio_gap_ms','audio_gap_count','tts_segments')}

    async def test_sufficient_first_audio_skips_fixed_wait(self):
        fixed=await self.run_case(900,0,1600,.20)
        adaptive=await self.run_case(900,1200,1600,.20)
        self.assertGreater(fixed['playback_buffer_wait_ms'],130)
        self.assertLess(adaptive['playback_buffer_wait_ms'],60)
        self.assertEqual(adaptive.get('audio_gap_count',0),0)

    async def test_short_initial_audio_waits_to_cover_next_segment(self):
        fixed=await self.run_case(100,0,200,.55)
        adaptive=await self.run_case(650,600,200,.55)
        self.assertGreater(fixed.get('audio_gap_ms',0),150)
        self.assertEqual(adaptive.get('audio_gap_count',0),0)
        self.assertLess(adaptive['playback_buffer_wait_ms'],650)
        self.assertEqual(adaptive['stage'],'audio_sent')


if __name__=='__main__':unittest.main()
