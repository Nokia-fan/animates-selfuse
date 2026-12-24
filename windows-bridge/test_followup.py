import asyncio
import json
from pathlib import Path
import tempfile
import time
import unittest
from aiohttp import WSMsgType,web
from aiohttp.test_utils import TestClient,TestServer
from bridge_http import create_app,ENGINE
from bridge_settings import Settings,ConfigError


class FollowupTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp=tempfile.TemporaryDirectory();self.s=Settings(Path(self.temp.name)/'c.json')
        self.s.update({'followup_enabled':True,'tts_playback_buffer_ms':0})
        self.app=create_app(self.s);self.engine=self.app[ENGINE];self.calls=[]
        self.engine.system_idle=lambda:10000
        async def model(cfg,messages):self.calls.append(messages);yield '<emotion:love>我在这里。'
        async def synth(text,cfg):return b'\0\0'*2400
        self.engine.model_chunks=model;self.engine.synthesize=synth
        self.client=TestClient(TestServer(self.app));await self.client.start_server()
        self.ws=await self.client.ws_connect('/ws?character=local_ani')
        self.session=next(iter(self.engine.sessions.values()))

    async def asyncTearDown(self):await self.client.close();self.temp.cleanup()

    async def receive_until(self,kind):
        items=[]
        while True:
            msg=await self.ws.receive(timeout=5)
            if msg.type==WSMsgType.TEXT:
                data=json.loads(msg.data);items.append(data)
                if data['type']==kind:return items
            elif msg.type==WSMsgType.BINARY:items.append({'type':'binary'})

    async def seed(self):
        await self.ws.send_json({'type':'send-text','data':{'content':'你好'}})
        await self.receive_until('response.done')
        for _ in range(50):
            if self.session.followup.armed:break
            await asyncio.sleep(.01)
        self.session.audio_play_until=0

    async def due(self):
        self.session.followup.last=time.monotonic()-4000
        await self.session.followup.tick()
        return self.session.followup.task

    async def test_wire_history_and_attempt_limit(self):
        await self.seed();task=await self.due();await asyncio.wait_for(task,3)
        events=await self.receive_until('response.done')
        self.assertIn('binary',[e['type'] for e in events])
        self.assertIn('effect.start',[e['type'] for e in events])
        self.assertIn('bot-tts-text',[e['type'] for e in events])
        self.assertEqual(self.engine.last_turn['origin'],'followup')
        self.assertEqual(sum(x['role']=='user' for x in self.session.history),1)
        self.assertEqual(self.engine.archive.status('local_ani')['saved_turns'],1)
        self.session.audio_play_until=0;await self.due()
        self.assertEqual(len(self.calls),2)

    async def test_typing_and_voice_block_and_rearm_wait(self):
        await self.seed()
        await self.session.note_activity('typing',True);await self.due()
        self.assertIsNone(self.session.followup.task)
        await self.session.note_activity('typing',False)
        self.assertFalse(self.session.followup.eligible())
        self.session.recording=True;await self.due();self.assertIsNone(self.session.followup.task)
        self.session.recording=False;self.session.continuous.active=True
        await self.due();self.assertIsNone(self.session.followup.task)
        self.session.continuous.active=False
        blocker=asyncio.create_task(asyncio.sleep(100));self.session.transcription_task=blocker
        await self.due();self.assertIsNone(self.session.followup.task)
        blocker.cancel();await asyncio.gather(blocker,return_exceptions=True);self.session.transcription_task=None
        await self.session.note_activity('vad');await self.due();self.assertIsNone(self.session.followup.task)

    async def test_typing_during_model_generation_cancels(self):
        await self.seed();entered=asyncio.Event()
        async def slow(cfg,messages):entered.set();await asyncio.sleep(100);yield 'late'
        self.engine.model_chunks=slow
        task=await self.due();await entered.wait()
        await self.ws.send_json({'type':'typing.start'})
        for _ in range(100):
            if task.done():break
            await asyncio.sleep(.01)
        self.assertTrue(task.done());self.assertEqual(self.engine.last_turn['stage'],'cancelled')
        self.assertNotIn('first_audio_ms',self.engine.last_turn)
        self.assertEqual(len(self.session.history),2)

    async def test_typing_during_synthesis_cancels(self):
        await self.seed();entered=asyncio.Event()
        async def slow(text,cfg):entered.set();await asyncio.sleep(100);return b''
        self.engine.synthesize=slow
        task=await self.due();await entered.wait()
        await self.session.note_activity('typing',True)
        self.assertTrue(task.done());self.assertNotIn('first_audio_ms',self.engine.last_turn)

    async def test_ptt_cancels_and_blocks_followup(self):
        await self.seed();entered=asyncio.Event()
        async def slow(cfg,messages):entered.set();await asyncio.sleep(100);yield 'late'
        self.engine.model_chunks=slow;task=await self.due();await entered.wait()
        await self.session.ptt(True)
        self.assertTrue(task.done());self.assertTrue(self.session.recording)
        await self.due();self.assertEqual(self.session.followup.attempts,1)

    async def test_new_user_input_preempts_and_new_round_resets_budget(self):
        await self.seed();entered=asyncio.Event()
        async def model(cfg,messages):
            if messages[-1]['role']=='assistant':entered.set();await asyncio.sleep(100)
            yield '用户回复。'
        self.engine.model_chunks=model;task=await self.due();await entered.wait()
        await self.session.submit('new user message')
        for _ in range(100):
            if self.session.completed_turns==2:break
            await asyncio.sleep(.01)
        self.assertTrue(task.done());self.assertEqual(self.session.completed_turns,2)
        self.assertEqual(self.session.followup.attempts,0)
        self.assertEqual(sum(x['role']=='user' for x in self.session.history),2)

    async def test_timer_runs_and_peer_typing_prevents_start(self):
        await self.seed()
        peer=await self.client.ws_connect('/ws?character=local_ani')
        other=[s for s in self.engine.connected_sessions().values() if s is not self.session][0]
        await other.note_activity('typing',True)
        self.session.followup.last=0
        await asyncio.sleep(.4);self.assertIsNone(self.session.followup.task)
        await other.note_activity('typing',False)
        self.session.followup.last=0
        for _ in range(60):
            if self.session.followup.task and self.session.followup.task.done():break
            await asyncio.sleep(.02)
        self.assertTrue(self.session.followup.task.done())
        self.assertIsNone(other.followup.task)
        await peer.close()

    async def test_playback_cancel_targets_only_followup_response(self):
        await self.seed()
        async def long(text,cfg):return b'\0\0'*48000
        self.engine.synthesize=long;task=await self.due()
        await self.receive_until('bot-tts-text')
        await self.session.note_activity('typing',True)
        events=await self.receive_until('local.followup.cancel')
        stop=events[-1];self.assertEqual(stop['data']['id'],self.session.followup.response_id)
        self.assertTrue(task.done());self.assertEqual(self.session.audio_play_until,0)

    async def test_skip_and_failure_do_not_retry_or_announce_error(self):
        await self.seed()
        async def skip(cfg,messages):
            for chunk in ['[[','SK','IP]]']:yield chunk
        self.engine.model_chunks=skip;await (await self.due())
        events=await self.receive_until('response.done')
        self.assertEqual(self.engine.last_turn['stage'],'skipped')
        self.assertFalse(any(e['type'] in ('binary','bot-tts-text','bot-transcription') for e in events))
        self.assertEqual(self.engine.archive.status('local_ani')['saved_turns'],1)
        self.session.followup.arm()
        async def failed(cfg,messages):raise TimeoutError();yield ''
        self.engine.model_chunks=failed;await (await self.due())
        events=await self.receive_until('response.done')
        self.assertFalse(any(e['type']=='bot-transcription' for e in events))
        self.assertEqual(self.engine.last_turn['stage'],'failed')
        self.assertFalse(self.session.followup.eligible())

    async def test_disable_and_reconnect_do_not_start(self):
        await self.seed();self.s.update({'followup_enabled':False});await self.due()
        self.assertIsNone(self.session.followup.task)
        self.s.update({'followup_enabled':True})
        await self.ws.close()
        ws=await self.client.ws_connect('/ws?character=local_ani')
        session=[s for s in self.engine.connected_sessions().values() if s.ws is not self.session.ws][0]
        session.followup.last=0;await session.followup.tick()
        self.assertIsNone(session.followup.task);self.assertFalse(session.followup.armed)
        await ws.close()

    async def test_real_local_http_followup_has_no_fake_user_or_tools(self):
        await self.seed();captured=[]
        async def endpoint(request):
            captured.append(await request.json())
            return web.json_response({'choices':[{'message':{'content':'还想聊聊吗？'}}]})
        p=web.Application();p.router.add_post('/v1/chat/completions',endpoint)
        async with TestServer(p) as upstream:
            self.s.update({'stream':False,'llm_api_base':str(upstream.make_url('/v1')),'llm_memory_enabled':True})
            from bridge_engine import Engine
            self.engine.model_chunks=Engine.model_chunks.__get__(self.engine,Engine)
            await (await self.due())
        self.assertEqual(len(captured),1)
        self.assertNotIn('tools',captured[0]);self.assertEqual(captured[0]['messages'][-1]['role'],'assistant')

    async def test_settings_validate_bounds(self):
        for values in [{'followup_delay_seconds':9},{'followup_max_attempts':4},{'followup_enabled':'yes'}]:
            with self.assertRaises(ConfigError):self.s.update(values)

    async def test_console_cancel_and_clear_stop_followup(self):
        original=self.engine.model_chunks
        for endpoint in ('cancel','clear'):
            self.engine.model_chunks=original
            await self.seed();entered=asyncio.Event()
            async def slow(cfg,messages):entered.set();await asyncio.sleep(100);yield 'late'
            self.engine.model_chunks=slow;task=await self.due();await entered.wait()
            response=await self.client.post('/console/'+endpoint,json={},headers={'X-Animates-Console':'1'})
            self.assertEqual(response.status,200)
            self.assertTrue(task.done(),endpoint+' returned success without stopping proactive work')
            self.assertFalse(self.session.followup.armed)
            if endpoint=='clear':self.assertEqual(self.session.history,[])

    async def test_followup_busy_status_and_manual_reflection_gate(self):
        await self.seed();entered=asyncio.Event()
        async def slow(cfg,messages):entered.set();await asyncio.sleep(100);yield 'late'
        self.engine.model_chunks=slow;await self.due();await entered.wait()
        response=await self.client.get('/health');state=await response.json()
        self.assertTrue(state['sessions'][0]['busy'])
        response=await self.client.post('/api/local/reflect',json={},headers={'X-Animates-Console':'1'})
        self.assertEqual(response.status,400)

    async def test_system_input_or_unavailable_idle_blocks_and_cancels(self):
        await self.seed()
        for value in (0,None):
            self.engine.system_idle=lambda:value
            await self.due();self.assertIsNone(self.session.followup.task)
        self.engine.system_idle=lambda:10000;entered=asyncio.Event()
        async def slow(cfg,messages):entered.set();await asyncio.sleep(100);yield 'late'
        self.engine.model_chunks=slow;task=await self.due();await entered.wait()
        self.engine.system_idle=lambda:0;await self.session.followup.tick()
        self.assertTrue(task.done());self.assertNotIn('first_audio_ms',self.engine.last_turn)


if __name__=='__main__':unittest.main()
