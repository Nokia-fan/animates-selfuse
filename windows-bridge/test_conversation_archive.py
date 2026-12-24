import asyncio
import json
from pathlib import Path
import tempfile
import time
from types import SimpleNamespace
import unittest
from aiohttp.test_utils import TestClient,TestServer
from aiohttp import WSMsgType,web
from local_store import LocalStore
from conversation_archive import ConversationArchive
from bridge_settings import Settings,DEFAULTS
from bridge_http import create_app,ENGINE,STORE


class ArchiveTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp=tempfile.TemporaryDirectory();self.path=Path(self.temp.name)/'a.db'
        self.store=LocalStore(self.path);self.archive=ConversationArchive(self.store);self.calls=[]
        async def model(cfg,messages):
            self.calls.append(messages)
            yield json.dumps({'summary':'User likes tea; next time discuss coffee.','diary':{'title':'Talk','body':'We discussed tea.','mood':'love'},'memories':[{'title':'Preference','body':'User likes tea.'}]})
        self.engine=SimpleNamespace(settings=SimpleNamespace(values=dict(DEFAULTS)),model_chunks=model)

    async def asyncTearDown(self):self.temp.cleanup()

    async def test_restart_restore_isolated_history_and_commit(self):
        self.archive.append('ani','I like tea','Noted',time.time()-600)
        self.archive.schedule(300)
        restarted=ConversationArchive(LocalStore(self.path));restarted.recover()
        self.assertEqual(restarted.history('ani')[0]['content'],'I like tea')
        self.assertEqual(restarted.history('yuki'),[])
        await restarted.process_one(self.engine)
        self.assertTrue(restarted.summary('ani'))
        self.assertEqual(restarted.status('ani')['jobs'],{'done':1})
        self.assertFalse(self.store.entries('memory','ani')[0]['send_to_api'])
        self.assertFalse(await restarted.process_one(self.engine))

    async def test_day_merge_exact_dedupe_and_permission_revoked(self):
        for n in range(2):
            self.archive.append('ani','tea','noted',time.time()-600)
            self.archive.schedule(300);await self.archive.process_one(self.engine)
            if n==0:
                with self.store.connect() as db:db.execute("UPDATE entries SET send_to_api=1 WHERE kind='diary'")
                self.assertTrue(self.archive.approve('ani',self.archive.preview('ani')['digest']))
        self.assertEqual(len(self.store.entries('diary','ani')),1)
        diary=self.store.entries('diary','ani')[0]
        self.assertFalse(diary['send_to_api']);self.assertEqual(diary['revision'],2)
        self.assertEqual(len(self.store.entries('memory','ani')),1)
        self.assertEqual(self.archive.shared_summary('ani'),'')
        self.assertFalse(self.archive.approve('ani','stale-digest'))
        self.assertIn('previous_summary',self.calls[1][1]['content'])

    async def test_invalid_result_no_partial_save_bounded_retry(self):
        self.archive.append('ani','tea','ok',time.time()-600);self.archive.schedule(300)
        async def invalid(cfg,messages):yield '{bad JSON'
        self.engine.model_chunks=invalid
        for _ in range(3):
            with self.store.connect() as db:db.execute('UPDATE chat_jobs SET due=0')
            await self.archive.process_one(self.engine)
        self.assertEqual(self.archive.status('ani')['jobs'],{'failed':1})
        self.assertFalse(self.archive.summary('ani'));self.assertEqual(self.store.entries('diary','ani'),[])
        self.archive.retry('ani');self.assertEqual(self.archive.status('ani')['jobs'],{'pending':1})

    async def test_cancel_recovery_and_reset_prevents_resurrection(self):
        self.archive.append('ani','tea','ok',time.time()-600);self.archive.schedule(300)
        job=self.archive.claim();self.archive.recover()
        self.assertEqual(self.archive.status('ani')['jobs'],{'pending':1})
        started=asyncio.Event()
        async def waiting(cfg,messages):
            started.set();await asyncio.sleep(100);yield ''
        self.engine.model_chunks=waiting
        task=asyncio.create_task(self.archive.process_one(self.engine));await started.wait();task.cancel()
        await asyncio.gather(task,return_exceptions=True)
        self.assertEqual(self.archive.status('ani')['jobs'],{'pending':1})
        self.archive.clear('ani')
        self.archive.commit(job,{'summary':'stale','diary':{'title':'x','body':'x'},'memories':[]},'2026-11-14')
        self.assertEqual(self.archive.history('ani'),[]);self.assertFalse(self.archive.summary('ani'))

    async def test_idle_and_midnight_day_separation(self):
        # UTC+8: two sides of local midnight. Backlog stays in the original date.
        base=1794585590
        self.archive.append('ani','yesterday','ok',base)
        self.archive.append('ani','today','ok',base+20)
        self.archive.schedule(300,now=base+1000)
        with self.store.connect() as db:row=db.execute('SELECT payload FROM chat_jobs').fetchone()
        self.assertEqual(len(json.loads(row['payload'])),1)

    async def test_native_reconnect_and_summary_permission(self):
        settings=Settings(Path(self.temp.name)/'config.json');settings.update({'tts_enabled':False})
        app=create_app(settings);engine=app[ENGINE];captured=[]
        async def chat(cfg,messages):captured.append(messages);yield 'Noted.'
        engine.model_chunks=chat
        async with TestClient(TestServer(app)) as client:
            async def send():
                async with client.ws_connect('/ws?character=local_ani') as ws:
                    await ws.send_json({'type':'send-text','data':{'content':'tea'}})
                    while True:
                        msg=await ws.receive(timeout=3)
                        if msg.type==WSMsgType.TEXT and json.loads(msg.data)['type']=='response.done':break
            await send();await send()
            self.assertTrue(any(x['role']=='assistant' for x in captured[-1]))
            with app[STORE].connect() as db:db.execute('INSERT INTO chat_summary(character,upto,body) VALUES(?,?,?)',('local_ani',0,'SECRET_LOCAL_SUMMARY'))
            settings.update({'include_local_context':True});await send()
            self.assertNotIn('SECRET_LOCAL_SUMMARY',json.dumps(captured[-1]))
            settings.update({'summary_send_to_api':True});await send()
            self.assertNotIn('SECRET_LOCAL_SUMMARY',json.dumps(captured[-1]))
            self.assertTrue(engine.archive.approve('local_ani',engine.archive.preview('local_ani')['digest']))
            await send()
            self.assertIn('SECRET_LOCAL_SUMMARY',json.dumps(captured[-1]))
            settings.update({'include_local_context':False});await send()
            self.assertNotIn('SECRET_LOCAL_SUMMARY',json.dumps(captured[-1]))
            self.assertEqual(engine.archive.status('local_ani')['saved_turns'],6)

    async def test_engine_worker_processes_persisted_backlog_without_session(self):
        settings=Settings(Path(self.temp.name)/'worker/config.json')
        settings.update({'llm_memory_enabled':True,'tts_enabled':False})
        app=create_app(settings);engine=app[ENGINE]
        engine.archive.append('local_ani','I like tea','noted',time.time()-600)
        engine.archive.request_memory('local_ani')
        engine.model_chunks=self.engine.model_chunks
        async with TestClient(TestServer(app)):
            for _ in range(40):
                if engine.archive.summary('local_ani'):break
                await asyncio.sleep(.05)
            self.assertTrue(engine.archive.summary('local_ani'))
            self.assertEqual(len(self.calls),1)
            self.assertEqual(engine.archive.status('local_ani')['jobs'],{'done':1})
        restored=ConversationArchive(LocalStore(settings.path.parent/'local_data/animates.sqlite3'))
        self.assertTrue(restored.summary('local_ani'))

    async def test_real_http_boundary_with_local_fake_provider(self):
        calls=[]
        async def endpoint(request):
            calls.append(await request.json())
            output={'summary':'tea preference','diary':{'title':'talk','body':'tea','mood':'love'},'memories':[]}
            return web.json_response({'choices':[{'message':{'content':json.dumps(output)}}]})
        provider=web.Application();provider.router.add_post('/v1/chat/completions',endpoint)
        async with TestServer(provider) as upstream:
            settings=Settings(Path(self.temp.name)/'http/config.json')
            settings.update({'llm_memory_enabled':True,'tts_enabled':False,'llm_api_base':str(upstream.make_url('/v1'))})
            app=create_app(settings);engine=app[ENGINE]
            engine.archive.append('local_ani','tea','noted',time.time()-600)
            engine.archive.request_memory('local_ani')
            async with TestClient(TestServer(app)):
                for _ in range(60):
                    if engine.archive.summary('local_ani'):break
                    await asyncio.sleep(.05)
                self.assertEqual(engine.archive.summary('local_ani'),'tea preference')
                self.assertEqual(len(calls),1)
                self.assertFalse(calls[0]['stream']);self.assertEqual(calls[0]['max_tokens'],2048)


if __name__=='__main__':unittest.main()
