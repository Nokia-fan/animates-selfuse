import asyncio
from datetime import datetime,timezone
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import AsyncMock
from aiohttp import web
from aiohttp.test_utils import TestServer
from aiohttp.test_utils import TestClient
from bridge_http import create_app,STORE,ENGINE
from bridge_engine import Engine
from bridge_settings import Settings,ConfigError
from native_control import NativeControl
from telegram_connector import TelegramConnector,TelegramError


class ConnectorTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.folder=tempfile.TemporaryDirectory();self.settings=Settings(Path(self.folder.name)/'c.json');self.engine=Engine(self.settings)

    async def asyncTearDown(self):
        await self.engine.close();self.folder.cleanup()

    async def test_secrets_opt_in_and_private_chat_validation(self):
        with self.assertRaises(ConfigError):self.settings.update({'telegram_enabled':True})
        result=self.settings.update({'telegram_api_key':'123:dummy_token','telegram_allowed_chats':['10'],'telegram_enabled':True})
        self.assertNotIn('dummy_token',json.dumps(result));self.assertTrue(result['telegram_key_configured'])
        self.settings.update({'telegram_api_key':''});self.assertEqual(self.settings.values['telegram_api_key'],'123:dummy_token')
        with self.assertRaises(ConfigError):self.settings.update({'telegram_allowed_chats':['-10']})
        self.settings.update({'telegram_enabled':False,'clear_telegram_api_key':True})
        self.assertFalse(self.settings.public()['telegram_key_configured'])

    async def test_private_allowlist_histories_and_no_desktop_context(self):
        connector=self.engine.telegram;connector.call=AsyncMock(return_value={});calls=[]
        async def chunks(cfg,messages):calls.append(messages);yield '**你好**。'
        self.engine.model_chunks=chunks
        cfg={**self.settings.values,'telegram_allowed_chats':['10','11']}
        def update(chat,kind='private'):return {'message':{'chat':{'id':chat,'type':kind},'text':'fixture','from':{'is_bot':False}}}
        await connector.handle(update(20),cfg);await connector.handle(update(10,'group'),cfg)
        self.assertEqual(calls,[])
        await connector.handle(update(10),cfg);await connector.handle(update(10),cfg);await connector.handle(update(11),cfg)
        self.assertEqual([len(x) for x in calls],[2,4,2])
        self.assertTrue(all('*' not in call.args[1]['text'] for call in connector.call.await_args_list))

    async def test_real_local_http_poll_skip_backlog_and_no_replay(self):
        cfg=self.settings
        cfg.update({'telegram_api_key':'123:fixture','telegram_allowed_chats':['10'],'telegram_enabled':True})
        sent=[];polls=[];done=asyncio.Event()
        async def route(request):
            method=request.match_info['method'];body=await request.json()
            if method=='getMe':result={'id':123,'username':'fixture_bot'}
            elif method=='sendMessage':sent.append(body);done.set();result={'message_id':1}
            else:
                polls.append(body['offset'])
                def item(i):return {'update_id':i,'message':{'chat':{'id':10,'type':'private'},'text':'fixture'}}
                result=[item(40)] if body['offset']==-1 else [item(41)] if body['offset']==41 else []
            return web.json_response({'ok':True,'result':result})
        app=web.Application();app.router.add_post('/bot123:fixture/{method}',route);server=TestServer(app);await server.start_server()
        connector=TelegramConnector(self.engine,str(server.make_url('/')).rstrip('/'));self.engine.telegram=connector
        async def chunks(*args):yield 'reply'
        self.engine.model_chunks=chunks
        try:
            await self.engine.start();await asyncio.wait_for(done.wait(),4);await connector.close()
            self.assertEqual(len(sent),1);self.assertIn(-1,polls)
            self.assertEqual(json.loads(connector.offset_path.read_text())['offset'],42)
            polls.clear();await connector.restart();await asyncio.sleep(.2);await connector.close()
            self.assertNotIn(-1,polls);self.assertEqual(len(sent),1)
        finally:await server.close()

    async def test_ambiguous_send_is_not_retried(self):
        async def chunks(*args):yield 'reply'
        self.engine.model_chunks=chunks;self.engine.telegram.call=AsyncMock(side_effect=TelegramError('failed'))
        cfg={**self.settings.values,'telegram_allowed_chats':['10']}
        with self.assertRaises(TelegramError):await self.engine.telegram.handle({'message':{'chat':{'id':10,'type':'private'},'text':'fixture'}},cfg)
        self.assertEqual(self.engine.telegram.call.await_count,1)


class NativeTests(unittest.IsolatedAsyncioTestCase):
    async def test_original_memory_count_reset_preserves_diary_and_other_role(self):
        with tempfile.TemporaryDirectory() as d:
            app=create_app(Settings(Path(d)/'c.json'));store=app[STORE]
            for kind,role in [('memory','local_ani'),('diary','local_ani'),('memory','yuki_01')]:
                store.save(kind,role,{'title':'fixture','body':'body','mood':'love','send_to_api':False})
            client=TestClient(TestServer(app));await client.start_server()
            try:
                count=await(await client.get('/api/relay/local_ani/memory-count')).json();self.assertEqual(count['total'],1)
                response=await client.delete('/api/relay/local_ani');self.assertEqual(response.status,200)
                self.assertEqual(store.entries('memory','local_ani'),[])
                self.assertEqual(len(store.entries('diary','local_ani')),1)
                self.assertEqual(len(store.entries('memory','yuki_01')),1)
                with store.connect() as db:self.assertEqual(db.execute('SELECT COUNT(*) FROM revisions').fetchone()[0],1)
                self.assertEqual((await client.get('/api/not-implemented')).status,501)
                self.assertEqual((await client.get('/api/agentic-chats/telegram/managed-bots/status')).status,200)
            finally:await client.close()

    async def test_requires_fresh_actual_state_and_rejects_arbitrary_actions(self):
        with tempfile.TemporaryDirectory() as d:
            native=NativeControl(d);path=Path(d)
            with self.assertRaises(ValueError):await native.execute('shell','anything')
            async def runtime():
                while not (path/'native-command.json').exists():await asyncio.sleep(.01)
                cmd=json.loads((path/'native-command.json').read_text())
                (path/'native-command-result.json').write_text(json.dumps({'id':cmd['id'],'dispatched':True}))
                (path/'native-state.json').write_text(json.dumps({'scene':'Ani','view_mode':'Compact','scene_initialized':True,'view_phase':'Steady','applied_view':'Compact','at':'2000-01-01T00:00:00Z'}))
                await asyncio.sleep(.5)
                (path/'native-state.json').write_text(json.dumps({'scene':'Ani','view_mode':'Compact','scene_initialized':True,'view_phase':'Steady','applied_view':'Compact','at':datetime.now(timezone.utc).isoformat()}))
            task=asyncio.create_task(runtime())
            result=await native.execute('view','transparent',timeout=2);await task
            self.assertTrue(result['completed'])
            with self.assertRaises(TimeoutError):await native.execute('view','pip',timeout=.2)
            self.assertFalse((path/'native-command.json').exists())


if __name__=='__main__':unittest.main()
