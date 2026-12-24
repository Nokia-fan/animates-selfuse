"""Local data privacy, original API compatibility, and own-TTS regressions."""
import io
import json
from pathlib import Path
import tempfile
import unittest
import wave
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer
from bridge_settings import Settings
from bridge_http import create_app, ENGINE, STORE
from local_store import LocalStore, StoreError

NATIVE = {'X-Client-App': 'animate-unity-v1'}


class StoreTests(unittest.TestCase):
    def test_edit_keeps_revision_and_rejects_stale_or_foreign_writes(self):
        with tempfile.TemporaryDirectory() as folder:
            store = LocalStore(Path(folder) / 'data.db')
            row = store.save('memory', 'yuki_01', {'title': 'first', 'body': 'private'})
            self.assertEqual(row['send_to_api'], 0)
            edited = store.save('memory', 'yuki_01', {**row, 'send_to_api': False, 'body': 'new'})
            self.assertEqual(edited['revision'], 2)
            with self.assertRaises(StoreError):
                store.save('memory', 'yuki_01', {**row, 'send_to_api': False})
            with self.assertRaises(StoreError):
                store.save('memory', 'other', {**edited, 'send_to_api': False})
            with store.connect() as db:
                snapshot = json.loads(db.execute('SELECT snapshot FROM revisions').fetchone()[0])
            self.assertEqual(snapshot['body'], 'private')

    def test_soft_delete_retains_snapshot(self):
        with tempfile.TemporaryDirectory() as folder:
            store = LocalStore(Path(folder) / 'data.db')
            row = store.save('diary', 'local', {'body': 'keep previous version'})
            store.delete('diary', 'local', row)
            self.assertEqual(store.entries('diary', 'local'), [])
            with store.connect() as db:
                self.assertEqual(db.execute('SELECT count(*) FROM revisions').fetchone()[0], 1)

    def test_records_require_both_global_and_per_record_permission(self):
        with tempfile.TemporaryDirectory() as folder:
            store = LocalStore(Path(folder) / 'data.db')
            store.save('memory', 'local', {'body': 'private'})
            store.save('memory', 'local', {'body': 'allowed', 'send_to_api': True})
            store.save('memory', 'other', {'body': 'other-persona', 'send_to_api': True})
            self.assertEqual(store.prompt_context('local', False), '')
            context = store.prompt_context('local', True)
            self.assertIn('allowed', context)
            self.assertNotIn('private', context)
            self.assertNotIn('other-persona', context)


class NativeHTTPTests(unittest.IsolatedAsyncioTestCase):
    async def test_actual_model_payload_only_receives_explicitly_shared_records(self):
        with tempfile.TemporaryDirectory() as folder:
            settings = Settings(Path(folder) / 'bridge_config.json')
            settings.update({'tts_enabled': False})
            app = create_app(settings)
            store = app[STORE]
            store.save('memory', 'yuki_01', {'body': 'PRIVATE_MARKER'})
            store.save('memory', 'yuki_01', {'body': 'ALLOWED_MARKER', 'send_to_api': True})
            captured = []
            async def chunks(cfg, messages):
                captured.append(messages)
                yield 'reply'
            app[ENGINE].model_chunks = chunks
            client = TestClient(TestServer(app)); await client.start_server()
            try:
                async with client.ws_connect('/ws') as ws:
                    for enabled in (False, True):
                        settings.update({'include_local_context': enabled})
                        await ws.send_json({'type': 'text.submit', 'data': {'text': 'hello'}})
                        while True:
                            item = await ws.receive_json(timeout=5)
                            if item['type'] == 'response.done':
                                break
                    self.assertNotIn('ALLOWED_MARKER', json.dumps(captured[0]))
                    self.assertIn('ALLOWED_MARKER', json.dumps(captured[1]))
                    self.assertNotIn('PRIVATE_MARKER', json.dumps(captured))
            finally:
                await client.close()

    async def test_native_host_edits_and_original_diary_window_reads_same_record(self):
        with tempfile.TemporaryDirectory() as folder:
            settings = Settings(Path(folder) / 'bridge_config.json')
            client = TestClient(TestServer(create_app(settings)))
            await client.start_server()
            try:
                url = '/api/local/entries/diary?character=yuki_01'
                response = await client.post(url, json={'title': 'local diary', 'body': 'private body'}, headers=NATIVE)
                self.assertEqual(response.status, 200)
                original = await (await client.get('/api/relay/yuki_01/diary/v2')).json()
                self.assertEqual(original['entries'][0]['title'], 'local diary')
                row_id=original['entries'][0]['id']
                self.assertFalse(original['entries'][0]['read'])
                summary=await(await client.get('/api/relay/yuki_01/diary/summary')).json()
                self.assertEqual(summary['unread_count'],1)
                await client.post('/api/relay/yuki_01/diary/read',json={'ids':[row_id]})
                summary=await(await client.get('/api/relay/yuki_01/diary/summary')).json()
                self.assertEqual(summary['unread_count'],0)
                self.assertEqual(original['entries'][0]['body'], 'private body')
                self.assertFalse(settings.values['include_local_context'])
                response = await client.post('/api/local/prompts?character=yuki_01', json={'name': 'style', 'content': 'short', 'enabled': True}, headers=NATIVE)
                self.assertEqual(response.status, 200)
                self.assertIn('short', client.server.app[STORE].prompt_context('yuki_01'))
            finally:
                await client.close()

    async def test_own_tts_uses_configured_endpoint_and_hides_both_secrets(self):
        captured = []
        output = io.BytesIO()
        with wave.open(output, 'wb') as wav:
            wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(24000)
            wav.writeframes(b'\x00\x00' * 2400)
        async def speech(request):
            captured.append(await request.json())
            return web.Response(body=output.getvalue(), content_type='audio/wav')
        upstream = web.Application(); upstream.router.add_post('/v1/audio/speech', speech)
        server = TestServer(upstream); await server.start_server()
        with tempfile.TemporaryDirectory() as folder:
            settings = Settings(Path(folder) / 'bridge_config.json')
            public = settings.update({'tts_provider': 'openai', 'tts_api_base': str(server.make_url('/v1')),
                                      'tts_api_key': 'dummy-tts-secret', 'llm_api_key': 'dummy-llm-secret',
                                      'tts_voice': 'own-voice'})
            self.assertNotIn('dummy-tts-secret', json.dumps(public))
            self.assertNotIn('dummy-llm-secret', json.dumps(public))
            from bridge_engine import Engine
            engine = Engine(settings); await engine.start()
            try:
                pcm = await engine.synthesize('hello', settings.values)
                self.assertEqual(len(pcm), 4800)
                self.assertEqual(captured[0]['voice'], 'own-voice')
                settings.update({'clear_tts_api_key': True})
                self.assertEqual(settings.values['tts_api_key'], '')
            finally:
                await engine.close(); await server.close()


if __name__ == '__main__':
    unittest.main(verbosity=2)
