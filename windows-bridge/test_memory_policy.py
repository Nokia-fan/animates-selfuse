import asyncio
import datetime
import json
import time
from types import SimpleNamespace
from pathlib import Path
import tempfile
import unittest
from aiohttp import web,WSMsgType
from aiohttp.test_utils import TestClient,TestServer
from bridge_http import create_app,ENGINE,STORE
from bridge_settings import Settings
from bridge_protocol import encode_field
from conversation_archive import ConversationArchive
from local_store import LocalStore


class PolicyTests(unittest.IsolatedAsyncioTestCase):
    async def test_http_failure_is_diagnosed_without_private_response_and_can_retry(self):
        with tempfile.TemporaryDirectory() as folder:
            async def endpoint(request):return web.Response(status=503,text='PRIVATE_RESPONSE_DO_NOT_LOG')
            provider=web.Application();provider.router.add_post('/v1/chat/completions',endpoint)
            async with TestServer(provider) as upstream:
                s=Settings(Path(folder)/'c.json');s.update({'llm_api_base':str(upstream.make_url('/v1'))})
                app=create_app(s);engine=app[ENGINE];a=engine.archive
                a.append('local_ani','Tea','Noted',time.time()-600);a.schedule(300)
                async with TestClient(TestServer(app)):
                    await a.process_one(engine)
                    with app[STORE].connect() as db:
                        row=db.execute('SELECT error,state,attempts FROM chat_jobs').fetchone()
                        self.assertIn('HTTP 503',row['error']);self.assertNotIn('PRIVATE',row['error'])
                        self.assertEqual((row['state'],row['attempts']),('pending',1))
                        db.execute('UPDATE chat_jobs SET due=0')
                    self.assertEqual(app[STORE].entries('diary','local_ani'),[])
                    async def recovered(cfg,messages):yield json.dumps({'summary':'Tea','diary':{'title':'Tea','body':'Tea'},'memories':[]})
                    engine.model_chunks=recovered
                    await a.process_one(engine)
                    self.assertEqual(a.status('local_ani')['jobs'],{'done':1})

    async def test_fenced_memory_and_diary_outputs_commit(self):
        for kind in ('memory','diary'):
            with self.subTest(kind=kind),tempfile.TemporaryDirectory() as folder:
                s=Settings(Path(folder)/'c.json');s.update({'llm_memory_enabled':True,'diary_daily_enabled':True})
                app=create_app(s);engine=app[ENGINE];a=engine.archive
                a.append('local_ani','I like tea','Noted',time.time()-86400)
                a.request_memory('local_ani')
                cfg={**s.values,'diary_hour':0,'diary_minute':0}
                a.schedule_policy(cfg)
                output={'summary':'tea preference','memories':[{'title':'Tea','body':'I like tea'}]} if kind=='memory' else {'diary':{'title':'Tea','body':'We discussed tea','mood':'love'}}
                async def model(cfg,messages):yield '```json\n'+json.dumps(output)+'\n```'
                engine.model_chunks=model
                self.assertTrue(await a.process_one(engine,[kind]))
                self.assertEqual(len(app[STORE].entries(kind,'local_ani')),1)
                with app[STORE].connect() as db:
                    self.assertEqual(db.execute('SELECT state FROM chat_jobs WHERE kind=?',(kind,)).fetchone()[0],'done')

    async def test_empty_allowed_list_never_claims_legacy_job(self):
        with tempfile.TemporaryDirectory() as folder:
            s=Settings(Path(folder)/'c.json');app=create_app(s);a=app[ENGINE].archive
            a.append('local_ani','Tea','OK',time.time()-600);a.schedule(300)
            self.assertIsNone(a.claim([]))
            self.assertFalse(await a.process_one(app[ENGINE],[]))
            self.assertEqual(a.status('local_ani')['jobs'],{'pending':1})
            self.assertIsNotNone(a.claim())

    async def test_background_waits_for_all_foreground_input_and_audio(self):
        with tempfile.TemporaryDirectory() as folder:
            s=Settings(Path(folder)/'c.json');s.update({'llm_memory_enabled':True})
            app=create_app(s);engine=app[ENGINE];a=engine.archive
            a.append('local_ani','Tea','OK');a.request_memory('local_ani')
            calls=[]
            async def model(cfg,messages):
                calls.append(1);yield json.dumps({'summary':'Tea','memories':[]})
            engine.model_chunks=model
            f=SimpleNamespace(typing=False,task=None,voice_until=0)
            session=SimpleNamespace(closed=False,ws=SimpleNamespace(closed=False),turn_task=None,
                queue=asyncio.Queue(),recording=False,continuous=SimpleNamespace(active=False),
                followup=f,transcription_task=None,audio_play_until=0)
            engine.sessions={'test':session}
            future=asyncio.get_running_loop().create_future()
            cases=[(session,'recording',True),(session.continuous,'active',True),(f,'typing',True),
                   (f,'voice_until',time.monotonic()+60),(session,'audio_play_until',time.monotonic()+60),
                   (session,'transcription_task',future),(f,'task',future),(session,'turn_task',future)]
            for obj,key,value in cases:
                previous=getattr(obj,key);setattr(obj,key,value)
                self.assertFalse(await engine.memory_tick(),key)
                setattr(obj,key,previous)
            session.queue.put_nowait('pending')
            self.assertFalse(await engine.memory_tick());session.queue.get_nowait()
            self.assertEqual(calls,[])
            self.assertTrue(await engine.memory_tick());self.assertEqual(calls,[1])
            # Explicitly disabling both mechanisms must not process queued jobs.
            s.values['llm_memory_enabled']=False
            self.assertFalse(await engine.memory_tick())
            future.cancel()

    async def test_policy_status_reports_switches_request_and_timer_without_text(self):
        with tempfile.TemporaryDirectory() as folder:
            s=Settings(Path(folder)/'c.json');s.update({'llm_memory_enabled':True,'diary_daily_enabled':True})
            app=create_app(s);a=app[ENGINE].archive
            a.append('local_ani','PRIVATE_USER_TEXT','PRIVATE_REPLY');a.request_memory('local_ani')
            tz=datetime.timezone(datetime.timedelta(hours=8))
            status=a.status('local_ani',s.values,datetime.datetime(2026,11,15,1,59,tzinfo=tz).timestamp())
            self.assertTrue(status['policy']['memory_requested'])
            self.assertEqual(status['policy']['next_diary_time'],'2026-11-15T02:00:00+08:00')
            self.assertNotIn('PRIVATE',json.dumps(status))
            async def model(cfg,messages):yield json.dumps({'summary':'Test','memories':[]})
            app[ENGINE].model_chunks=model
            async with TestClient(TestServer(app)) as client:
                response=await client.get('/api/local/memory-pipeline?character=local_ani')
                payload=await response.json()
                self.assertTrue(payload['policy']['memory_enabled'])
                self.assertIn('foreground_busy',payload)

    async def test_plain_prose_does_not_request_memory(self):
        with tempfile.TemporaryDirectory() as folder:
            async def endpoint(request):return web.json_response({'choices':[{'message':{'content':'I will remember this.'}}]})
            provider=web.Application();provider.router.add_post('/v1/chat/completions',endpoint)
            async with TestServer(provider) as upstream:
                s=Settings(Path(folder)/'c.json');s.update({'llm_memory_enabled':True,'stream':False,'tts_enabled':False,'llm_api_base':str(upstream.make_url('/v1'))})
                app=create_app(s)
                async with TestClient(TestServer(app)) as client:
                    async with client.ws_connect('/ws') as ws:
                        await ws.send_json({'type':'send-text','data':{'content':'tea'}})
                        while True:
                            m=await ws.receive(timeout=3)
                            if m.type==WSMsgType.TEXT and json.loads(m.data)['type']=='response.done':break
                        self.assertNotIn('memory_requested',app[ENGINE].last_turn)
                        with app[STORE].connect() as db:self.assertEqual(db.execute('SELECT count(*) FROM memory_requests').fetchone()[0],0)

    def test_unknown_tool_and_arguments_rejected(self):
        from memory_tool import collect,checked
        for name,args in [('other_tool','{}'),('request_memory_summary','{"anything":1}')]:
            cfg={};collect(cfg,[{'id':'c','function':{'name':name,'arguments':args}}])
            with self.assertRaises(ValueError):checked(cfg)

    async def test_llm_tool_roundtrip_stream_and_nonstream(self):
        for stream in (False,True):
            with tempfile.TemporaryDirectory() as folder:
                requests=[]
                async def endpoint(request):
                    data=await request.json();requests.append(data)
                    if data['max_tokens']==2048:
                        content=json.dumps({'summary':'User likes tea.','memories':[{'title':'tea','body':'User likes tea.'}]})
                        return web.json_response({'choices':[{'message':{'content':content}}]})
                    tool={'id':'call_memory','type':'function','function':{'name':'request_memory_summary','arguments':'{}'}}
                    if not data['stream']:
                        return web.json_response({'choices':[{'message':{'tool_calls':[tool],'content':None} if 'tools' in data else {'content':'Noted.'}}]})
                    chunks=[{'tool_calls':[{'index':0,'id':'call_memory','function':{'name':'request_memory_','arguments':'{'}}]}, {'tool_calls':[{'index':0,'function':{'name':'summary','arguments':'}'}}]}] if 'tools' in data else [{'content':'Noted.'}]
                    body=''.join('data: '+json.dumps({'choices':[{'delta':d}]})+'\n\n' for d in chunks)+'data: [DONE]\n\n'
                    return web.Response(text=body,content_type='text/event-stream')
                provider=web.Application();provider.router.add_post('/v1/chat/completions',endpoint)
                async with TestServer(provider) as upstream:
                    s=Settings(Path(folder)/'config.json');s.update({'tts_enabled':False,'stream':stream,'llm_memory_enabled':True,'llm_api_base':str(upstream.make_url('/v1'))})
                    app=create_app(s);engine=app[ENGINE]
                    async with TestClient(TestServer(app)) as client:
                        async with client.ws_connect('/ws?character=local_ani') as ws:
                            await ws.send_json({'type':'send-text','data':{'content':'I like tea.'}})
                            while True:
                                msg=await ws.receive(timeout=5)
                                if msg.type==WSMsgType.TEXT and json.loads(msg.data)['type']=='response.done':break
                            self.assertTrue(engine.last_turn['memory_requested'])
                            self.assertEqual(len(requests),2)
                            self.assertEqual(requests[1]['messages'][-1]['role'],'tool')
                            engine.archive.schedule_policy(s.values)
                            await engine.archive.process_one(engine,['memory'])
                            self.assertEqual(len(app[STORE].entries('memory','local_ani')),1)
                            self.assertEqual(app[STORE].entries('diary','local_ani'),[])
                            self.assertNotIn('tools',requests[-1])

    async def test_daily_time_and_no_unsolicited_memory(self):
        with tempfile.TemporaryDirectory() as folder:
            s=Settings(Path(folder)/'c.json');s.update({'diary_daily_enabled':True,'tts_enabled':False})
            app=create_app(s);a=app[ENGINE].archive
            tz=datetime.timezone(datetime.timedelta(hours=8))
            previous=datetime.datetime(2026,11,13,18,tzinfo=tz).timestamp()
            a.append('local_ani','today tea','noted',previous)
            before=datetime.datetime(2026,11,14,1,59,tzinfo=tz).timestamp()
            a.schedule_policy(s.values,before);self.assertEqual(a.status('local_ani')['jobs'],{})
            a.schedule_policy(s.values,before+60)
            async def model(cfg,messages):yield json.dumps({'diary':{'title':'Yesterday','body':'We discussed tea.','mood':'love'}})
            app[ENGINE].model_chunks=model
            await a.process_one(app[ENGINE],['diary'])
            self.assertEqual(len(app[STORE].entries('diary','local_ani')),1)
            self.assertEqual(app[STORE].entries('memory','local_ani'),[])
            self.assertFalse(a.summary('local_ani'))
            a.schedule_policy(s.values,before+120)
            self.assertEqual(a.status('local_ani')['jobs'],{'done':1})

    async def test_image_default_chat_and_explicit_override(self):
        with tempfile.TemporaryDirectory() as folder:
            s=Settings(Path(folder)/'c.json');s.update({'vision_enabled':True,'tts_enabled':False})
            app=create_app(s);captured=[]
            async def model(cfg,messages):captured.append((cfg,messages));yield 'image received'
            app[ENGINE].model_chunks=model
            packet=encode_field(6,2,encode_field(3,2,b'fixture')+encode_field(4,2,b'image/jpeg'))
            async with TestClient(TestServer(app)) as client:
                async with client.ws_connect('/ws') as ws:
                    async def turn():
                        await ws.send_bytes(packet);await ws.send_json({'type':'send-text','data':{'content':'look'}})
                        while True:
                            m=await ws.receive(timeout=3)
                            if m.type==WSMsgType.TEXT and json.loads(m.data)['type']=='response.done':return
                    await turn();self.assertEqual(captured[-1][0]['llm_model'],s.values['llm_model'])
                    self.assertEqual(captured[-1][1][-1]['content'][1]['type'],'image_url')
                    s.update({'vision_api_base':'http://localhost:9999/v1','vision_model':'dedicated'})
                    await turn();self.assertEqual(captured[-1][0]['llm_model'],'dedicated')


if __name__=='__main__':unittest.main()
