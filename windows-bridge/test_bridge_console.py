"""Local-only config, wire, HTTP, and streaming lifecycle regressions."""
import asyncio
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import AsyncMock
import wave
from aiohttp import web, WSMsgType
from aiohttp.test_utils import TestClient, TestServer
from bridge_http import create_app, ENGINE
from bridge_settings import Settings, ConfigError
from bridge_engine import SentenceBuffer

HEADERS = {'X-Animates-Console': '1'}


def frame(text):
    content = json.dumps({'type': 'send-text', 'data': {'content': text}}, separators=(',', ':')).encode()
    inner = b'\x0a' + bytes([len(content)]) + content
    return b'\x22' + bytes([len(inner)]) + inner


class SettingsTests(unittest.TestCase):
    def test_secret_is_preserved_but_never_read_back(self):
        with tempfile.TemporaryDirectory() as directory:
            settings = Settings(Path(directory) / 'bridge_config.json')
            public = settings.update({'llm_api_key': 'dummy-local-test-secret', 'llm_model': 'toy'})
            self.assertNotIn('dummy-local-test-secret', json.dumps(public))
            settings.update({'llm_api_key': '', 'temperature': 0.4})
            self.assertEqual(Settings(settings.path).values['llm_api_key'], 'dummy-local-test-secret')
            self.assertTrue(settings.public()['api_key_configured'])
            settings.update({'clear_api_key': True})
            self.assertFalse(settings.public()['api_key_configured'])

    def test_invalid_config_never_changes_saved_file(self):
        with tempfile.TemporaryDirectory() as directory:
            settings = Settings(Path(directory) / 'bridge_config.json')
            settings.update({'llm_model': 'toy'})
            original = settings.path.read_bytes()
            for update in ({'temperature': float('nan')}, {'stream': 'true'}, {'max_tokens': 3},
                           {'llm_api_base': 'https://user:secret@example.com/v1'}, {'port': 19999}):
                with self.assertRaises(ConfigError):
                    settings.update(update)
                self.assertEqual(settings.path.read_bytes(), original)

    def test_sentence_split_preserves_all_text_in_order(self):
        splitter = SentenceBuffer(8, 20)
        parts = splitter.feed('第一句话。后面是一个') + splitter.feed('较长但还没有标点的句子') + splitter.feed('', final=True)
        self.assertEqual(''.join(parts), '第一句话。后面是一个较长但还没有标点的句子')
        self.assertGreaterEqual(len(parts), 2)


class ConsoleTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.settings = Settings(Path(self.temp.name) / 'bridge_config.json')
        self.app = create_app(self.settings)
        self.client = TestClient(TestServer(self.app))
        await self.client.start_server()
        self.engine = self.app[ENGINE]
        self.calls = []
        async def chunks(cfg, messages):
            self.calls.append((cfg, messages))
            yield '回复。'
        self.engine.model_chunks = chunks
        self.engine.synthesize = AsyncMock(return_value=b'\x00\x00' * 160)

    async def asyncTearDown(self):
        await self.client.close()
        self.temp.cleanup()

    async def until_done(self, ws):
        events = []
        while True:
            event = await ws.receive(timeout=5)
            events.append(event)
            if event.type == WSMsgType.TEXT and json.loads(event.data).get('type') == 'response.done':
                return events

    async def test_configuration_saves_live_and_excludes_key(self):
        response = await self.client.post('/console/config', json={'llm_api_key': 'dummy-secret', 'temperature': 0.3}, headers=HEADERS)
        self.assertEqual(response.status, 200)
        self.assertNotIn('dummy-secret', await response.text())
        response = await self.client.get('/console/config')
        self.assertTrue((await response.json())['api_key_configured'])
        self.assertEqual(Settings(self.settings.path).values['temperature'], 0.3)

    async def test_config_rejects_cross_origin_and_missing_header(self):
        response = await self.client.post('/console/config', json={'llm_model': 'bad'})
        self.assertEqual(response.status, 403)
        response = await self.client.post('/console/config', json={'llm_model': 'bad'}, headers={**HEADERS, 'Origin': 'https://elsewhere.invalid'})
        self.assertEqual(response.status, 403)

    async def test_two_native_text_turns_use_updated_config_and_system_prompt(self):
        async with self.client.ws_connect('/ws') as ws:
            await ws.send_bytes(frame('hello'))
            events = await self.until_done(ws)
            self.assertTrue(any(item.type == WSMsgType.BINARY for item in events))
            await self.client.post('/console/config', json={'llm_model': 'changed', 'context_turns': 0, 'system_prompt': 'new system'}, headers=HEADERS)
            await ws.send_bytes(frame('again'))
            await self.until_done(ws)
            self.assertEqual(self.calls[1][0]['llm_model'], 'changed')
        from expression_stream import expression_prompt
        self.assertEqual(self.calls[1][1], [{'role': 'system', 'content': 'new system'+expression_prompt('yuki_01')}, {'role': 'user', 'content': 'again'}])

    async def test_first_audio_precedes_model_completion(self):
        release = asyncio.Event()
        async def chunks(cfg, messages):
            yield '第一句话。'
            await release.wait()
            yield '第二句话。'
        self.engine.model_chunks = chunks
        async with self.client.ws_connect('/ws') as ws:
            await ws.send_bytes(frame('hello'))
            starts = []
            while True:
                event = await ws.receive(timeout=5)
                if event.type == WSMsgType.BINARY:
                    break
                if event.type == WSMsgType.TEXT:
                    payload = json.loads(event.data)
                    if payload['type'] == 'response.start':
                        starts.append(payload['data']['id'])
            self.assertNotIn('llm_done_ms', self.engine.last_turn)
            self.assertIn('first_audio_ms', self.engine.last_turn)
            release.set()
            remaining = await self.until_done(ws)
            self.assertEqual(len(starts), 1)
            self.assertEqual(json.loads(remaining[-1].data)['data']['id'], starts[0])
            self.assertEqual([call.args[0] for call in self.engine.synthesize.await_args_list], ['第一句话。', '第二句话。'])

    async def test_microphone_and_truncated_frames_do_not_call_model(self):
        async with self.client.ws_connect('/ws') as ws:
            await ws.send_bytes(b'\x12\x04\x1a\x02\x00\x00')
            await ws.send_bytes(b'\x22\x7f\x0a')
            await ws.send_json({'type': 'ping'})
            notice = await ws.receive_json(timeout=5)
            self.assertEqual(notice['type'], 'bot-transcription')
            self.assertIn('语音', notice['data']['text'])
            self.assertEqual((await ws.receive_json(timeout=5))['data']['state'],'idle')
            self.assertEqual(await ws.receive_json(timeout=5), {'type': 'pong'})
            self.assertEqual(self.calls, [])
            self.assertEqual(self.engine.input_stats['invalid_frames'], 1)

    async def test_tts_failure_terminates_response_and_records_error(self):
        self.engine.synthesize.side_effect = TimeoutError()
        async with self.client.ws_connect('/ws') as ws:
            await ws.send_bytes(frame('hello'))
            await self.until_done(ws)
            self.assertEqual(self.engine.last_turn['stage'], 'failed')
            self.assertTrue(any(event['type'] == 'error' for event in self.engine.events))

    async def test_console_chat_targets_connected_native_session(self):
        async with self.client.ws_connect('/ws') as ws:
            response = await self.client.post('/console/chat', json={'text': 'hello'}, headers=HEADERS)
            self.assertEqual(response.status, 202)
            await self.until_done(ws)
            self.assertEqual(self.calls[0][1][-1]['content'], 'hello')
        response = await self.client.post('/console/chat', json={'text': 'hello'}, headers=HEADERS)
        self.assertEqual(response.status, 400)

    async def test_preview_returns_wav_without_saving_voice_or_calling_model(self):
        response = await self.client.post('/console/tts-preview', json={'text': 'test', 'voice': 'test-voice', 'rate': 10}, headers=HEADERS)
        self.assertEqual(response.status, 200)
        with wave.open(io.BytesIO(await response.read()), 'rb') as wav:
            self.assertEqual((wav.getnchannels(), wav.getsampwidth(), wav.getframerate()), (1, 2, 24000))
        self.assertEqual(self.engine.synthesize.await_args.args[1]['tts_voice'], 'test-voice')
        self.assertNotEqual(self.settings.values['tts_voice'], 'test-voice')
        self.assertEqual(self.calls, [])

    async def test_manual_cancel_cleans_pipeline_without_committing_unplayed_history(self):
        waiting = asyncio.Event()
        closed = asyncio.Event()
        async def chunks(cfg, messages):
            try:
                waiting.set()
                await asyncio.Event().wait()
                yield 'never'
            finally:
                closed.set()
        self.engine.model_chunks = chunks
        async with self.client.ws_connect('/ws') as ws:
            await ws.send_bytes(frame('hello'))
            await asyncio.wait_for(waiting.wait(), 5)
            response = await self.client.post('/console/cancel', json={}, headers=HEADERS)
            self.assertEqual(response.status, 200)
            await self.until_done(ws)
            self.assertTrue(closed.is_set())
            self.assertEqual(self.engine.last_turn['stage'], 'cancelled')
            self.assertEqual(next(iter(self.engine.sessions.values())).history, [])


class ProviderHTTPTests(unittest.IsolatedAsyncioTestCase):
    async def test_openai_stream_nonstream_and_models_use_real_local_http(self):
        received = []
        async def completion(request):
            data = await request.json()
            received.append(data)
            if not data['stream']:
                return web.json_response({'choices': [{'message': {'content': 'whole'}}]})
            response = web.StreamResponse(headers={'Content-Type': 'text/event-stream'})
            await response.prepare(request)
            for text in ('first', 'second'):
                await response.write(('data: ' + json.dumps({'choices': [{'delta': {'content': text}}]}) + '\n\n').encode())
            await response.write(b'data: [DONE]\n\n')
            return response
        upstream = web.Application()
        upstream.router.add_post('/v1/chat/completions', completion)
        async def models(request):
            return web.json_response({'data': [{'id': 'toy'}]})
        upstream.router.add_get('/v1/models', models)
        server = TestServer(upstream)
        await server.start_server()
        with tempfile.TemporaryDirectory() as directory:
            settings = Settings(Path(directory) / 'bridge_config.json')
            settings.update({'llm_api_base': str(server.make_url('/v1'))})
            from bridge_engine import Engine
            engine = Engine(settings)
            await engine.start()
            try:
                self.assertEqual([text async for text in engine.model_chunks(settings.values, [])], ['first', 'second'])
                settings.update({'stream': False, 'max_tokens': 32})
                self.assertEqual([text async for text in engine.model_chunks(settings.values, [])], ['whole'])
                self.assertEqual(received[-1]['max_tokens'], 32)
                self.assertEqual(await engine.models(), ['toy'])
            finally:
                await engine.close()
                await server.close()


if __name__ == '__main__':
    unittest.main(verbosity=2)
