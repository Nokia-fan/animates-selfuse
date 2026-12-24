import asyncio
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from local_store import LocalStore
from local_reflection import reflect
from bridge_engine import ProviderError
from bridge_settings import DEFAULTS
from bridge_settings import Settings
from bridge_http import create_app,ENGINE,STORE
from aiohttp.test_utils import TestClient,TestServer


class ReflectionTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp=tempfile.TemporaryDirectory();self.store=LocalStore(Path(self.temp.name)/'store.db');self.captured=[]
        self.output={'diary':{'title':'today','body':'a conversation','mood':'love'},'memories':[{'title':'preference','body':'user likes tea'}]}
        async def model(cfg,messages):self.captured.append(messages);yield json.dumps(self.output)
        self.s=SimpleNamespace(character='ani',history=[{'role':'user','content':'I like tea'},{'role':'assistant','content':'noted'}],reflection_lock=asyncio.Lock(),engine=SimpleNamespace(store=self.store,settings=SimpleNamespace(values=dict(DEFAULTS)),model_chunks=model))
    async def asyncTearDown(self):self.temp.cleanup()
    async def test_generated_entries_local_only_and_role_isolated(self):
        result=await reflect(self.s);self.assertTrue(result['created'])
        self.assertEqual(self.store.entries('memory','yuki_01'),[])
        self.assertFalse(self.store.entries('memory','ani')[0]['send_to_api'])
        self.assertFalse(self.store.entries('diary','ani')[0]['send_to_api'])
    async def test_existing_private_entries_not_sent_even_if_context_enabled(self):
        self.s.engine.settings.values['include_local_context']=True
        self.store.save('memory','ani',{'body':'PRIVATE_SENTINEL','send_to_api':True})
        await reflect(self.s);self.assertNotIn('PRIVATE_SENTINEL',json.dumps(self.captured))
    async def test_same_history_not_generated_twice(self):
        await reflect(self.s);r=await reflect(self.s)
        self.assertFalse(r['created']);self.assertEqual(len(self.captured),1)
    async def test_invalid_result_saves_nothing(self):
        self.output['memories']=[{'title':'bad'}]
        with self.assertRaises(ProviderError):await reflect(self.s)
        self.assertEqual(self.store.entries('diary','ani'),[])
    async def test_task_prompt_does_not_leak_into_normal_chat(self):
        self.store.save_prompt('ani',{'name':'memory_summary','content':'SUMMARY_ONLY','enabled':True})
        await reflect(self.s)
        self.assertIn('SUMMARY_ONLY',json.dumps(self.captured));self.assertNotIn('SUMMARY_ONLY',self.store.prompt_context('ani'))
    async def test_read_state_is_persistent_scoped_and_has_summary(self):
        await reflect(self.s);rows,read,summary=self.store.diary_state('ani')
        self.assertEqual(summary['unread_count'],1);self.assertTrue(summary['current_thought'])
        self.store.diary_state('yuki_01',[rows[0]['id']])
        self.assertEqual(self.store.diary_state('ani')[2]['unread_count'],1)
        self.store.diary_state('ani',[rows[0]['id']])
        self.assertEqual(LocalStore(self.store.path).diary_state('ani')[2]['unread_count'],0)

    async def test_manual_generation_uses_native_endpoint_and_diary_route(self):
        settings=Settings(Path(self.temp.name)/'config.json');app=create_app(settings)
        app[ENGINE].model_chunks=self.s.engine.model_chunks
        async with TestClient(TestServer(app)) as client:
            async with client.ws_connect('/ws?character=ani'):
                session=next(iter(app[ENGINE].sessions.values()));session.history=list(self.s.history)
                r=await client.post('/api/local/reflect?character=ani',json={},headers={'X-Client-App':'animate-unity-v1'})
                self.assertEqual(r.status,200);self.assertTrue((await r.json())['created'])
                original=await(await client.get('/api/relay/ani/diary/v2')).json()
                self.assertEqual(len(original['entries']),1)

    async def test_automatic_generation_requires_opt_in_and_turn_interval(self):
        settings=Settings(Path(self.temp.name)/'config.json');settings.update({'tts_enabled':False})
        app=create_app(settings);calls=[]
        async def model(cfg,messages):
            calls.append(messages)
            yield json.dumps(self.output) if cfg['max_tokens']==2048 else 'reply'
        app[ENGINE].model_chunks=model
        async with TestClient(TestServer(app)) as client:
            async with client.ws_connect('/ws?character=ani') as ws:
                async def turn():
                    await ws.send_json({'type':'send-text','data':{'content':'a fact'}})
                    while (await ws.receive_json(timeout=3))['type']!='response.done':pass
                await turn();await turn()
                self.assertEqual(len(calls),2);self.assertEqual(app[STORE].entries('diary','ani'),[])
                settings.update({'auto_reflection':True,'reflection_every_turns':2})
                await turn();await turn()
                for _ in range(20):
                    if app[STORE].entries('diary','ani'):break
                    await asyncio.sleep(.05)
                self.assertEqual(len(calls),4);self.assertEqual(len(app[STORE].entries('diary','ani')),0)

if __name__=='__main__':unittest.main()
