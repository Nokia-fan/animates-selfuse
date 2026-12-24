import asyncio
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import AsyncMock
import wave
from aiohttp.test_utils import TestClient, TestServer
from aiohttp import WSMsgType
from bridge_engine import Engine, SentenceBuffer, ProviderError
from bridge_http import create_app, ENGINE
from bridge_settings import Settings, ConfigError
from conversation_text import plain_text


class SpeechTextTests(unittest.TestCase):
    def test_markup_and_stage_directions_are_not_spoken(self):
        self.assertEqual(plain_text('# 回答\n**你好**，*轻轻挥手*（微笑）看看[这里](https://example.com)。😊',speech=True),'回答\n你好，看看这里。')
        self.assertEqual(plain_text('价格是 3*5，型号 foo_bar（含税）。',speech=True),'价格是 3乘5，型号 foo_bar（含税）。')
        self.assertEqual(plain_text('```python\nprint(1)\n```\n代码见文字。',speech=True),'代码见文字。')

    def test_streaming_links_and_actions_are_kept_whole_before_cleaning(self):
        split=SentenceBuffer(8,16)
        parts=split.feed('*轻轻挥手，微笑着')
        self.assertEqual(parts,[])
        parts+=split.feed('看着你*你好，欢迎回来。')+split.feed('',final=True)
        self.assertEqual(''.join(plain_text(p,speech=True) for p in parts),'你好，欢迎回来。')
        split=SentenceBuffer(8,16)
        self.assertEqual(split.feed('请看[这个说明](https://ex'),[])
        parts=split.feed('ample.com)。')+split.feed('',final=True)
        self.assertEqual(''.join(plain_text(p,speech=True) for p in parts),'请看这个说明。')


class QualityHTTPTests(unittest.IsolatedAsyncioTestCase):
    async def test_slow_tts_does_not_hide_model_completion_or_read_markdown(self):
        with tempfile.TemporaryDirectory() as d:
            app=create_app(Settings(Path(d)/'config.json'))
            engine=app[ENGINE];release=asyncio.Event()
            async def chunks(cfg,messages):
                for i in range(12):yield '**你好朋友**。'
            async def synth(text,cfg):
                await release.wait()
                return b'\x00\x00'*160
            engine.model_chunks=chunks;engine.synthesize=AsyncMock(side_effect=synth)
            client=TestClient(TestServer(app));await client.start_server()
            try:
                async with client.ws_connect('/ws') as ws:
                    await ws.send_json({'type':'send-text','data':{'content':'hi'}})
                    for _ in range(100):
                        if 'llm_done_ms' in engine.last_turn:break
                        await asyncio.sleep(.01)
                    self.assertIn('llm_done_ms',engine.last_turn)
                    self.assertNotIn('first_audio_ms',engine.last_turn)
                    release.set()
                    text_events=[]
                    while True:
                        message=await ws.receive(timeout=5)
                        if message.type==WSMsgType.TEXT:
                            payload=json.loads(message.data);text_events.append(payload)
                            if payload['type']=='response.done':break
                    self.assertTrue(all('*' not in c.args[0] for c in engine.synthesize.await_args_list))
                    self.assertIn('tts_first_request_duration_ms',engine.last_turn)
                    self.assertGreater(engine.last_turn['audio_duration_ms'],0)
                    self.assertTrue(all('*' not in e['data']['text'] for e in text_events if e['type'] in ('bot-transcription','bot-tts-text')))
            finally:
                release.set();await client.close()

    async def test_cloud_final_is_used_instead_of_local_preview(self):
        from bridge_engine import Session
        with tempfile.TemporaryDirectory() as d:
            settings=Settings(Path(d)/'c.json');settings.update({'stt_enabled':True,'stt_provider':'openai','stt_api_base':'http://127.0.0.1:19999/v1','stt_model':'test'})
            engine=Engine(settings);engine.transcribe=AsyncMock(return_value='cloud final')
            ws=AsyncMock();ws.closed=False
            session=Session(engine,ws)
            session.live_stt=AsyncMock();live=session.live_stt
            session.submit=AsyncMock()
            session.recording=True;session.audio=bytearray(b'\x20\x00'*3200);session.audio_format=(16000,1)
            try:
                await session.ptt(False);await session.transcription_task
                live.finish.assert_not_called()
                session.submit.assert_awaited_once_with('cloud final')
                self.assertIn('recognition_after_release_ms',session.speech_status)
            finally:await session.close()

    async def test_azure_body_headers_and_errors(self):
        with tempfile.TemporaryDirectory() as d:
            settings=Settings(Path(d)/'c.json')
            with self.assertRaises(ConfigError):settings.update({'stt_provider':'azure','stt_enabled':True})
            settings.update({'stt_provider':'azure','stt_enabled':True,'stt_api_base':'https://example.cognitiveservices.azure.com','stt_api_key':'dummy-azure'})
            response=AsyncMock();response.status=200
            response.json.return_value={'RecognitionStatus':'Success','DisplayText':'你好。'}
            context=AsyncMock();context.__aenter__.return_value=response
            engine=Engine(settings);engine.http=unittest.mock.Mock();engine.http.post.return_value=context
            text=await engine.transcribe(b'\x20\x00'*4800,24000,1,settings.values)
            self.assertEqual(text,'你好。')
            kw=engine.http.post.call_args.kwargs
            self.assertEqual(kw['headers']['Ocp-Apim-Subscription-Key'],'dummy-azure')
            with wave.open(io.BytesIO(kw['data'])) as wav:self.assertEqual((wav.getframerate(),wav.getnchannels()),(16000,1))
            response.status=429
            with self.assertRaisesRegex(ProviderError,'429'):await engine.transcribe(b'\x20\x00'*3200,16000,1,settings.values)


if __name__=='__main__':unittest.main()
