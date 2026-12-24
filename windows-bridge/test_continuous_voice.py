import time
import unittest
import asyncio
from types import SimpleNamespace
from continuous_voice import ContinuousVoice
from bridge_settings import DEFAULTS


class FakeSession:
    def __init__(self):
        self.engine=SimpleNamespace(settings=SimpleNamespace(values={**DEFAULTS,'stt_enabled':True}))
        self.audio_play_until=0;self.speech_status={};self.transcription_task=None;self.live_stt=None
        self.recording=False;self.audio=bytearray();self.calls=[];self.events=[]
    async def ptt(self,active):self.calls.append(active);self.recording=active
    async def send(self,name,data):self.events.append(name)
    def media(self,frame):self.audio.extend(frame['pcm'])


class ContinuousTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.s=FakeSession();self.v=ContinuousVoice(self.s);await self.v.configure('start')
    async def feed(self,value,ms):
        pcm=int(value).to_bytes(2,'little',signed=True)*(16000*ms//1000)
        await self.v.feed({'kind':'audio','pcm':pcm,'sample_rate':16000,'channels':1})
    async def test_silence_never_starts_recognition(self):
        await self.feed(0,5000);self.assertEqual(self.s.calls,[])
    async def test_speech_and_pause_start_and_finish_once(self):
        await self.feed(0,300);await self.feed(60,700);await self.feed(0,1000)
        self.assertEqual(self.s.calls,[True,False]);self.assertFalse(self.v.active)
        self.assertIn('user-started-speaking',self.s.events);self.assertIn('user-stopped-speaking',self.s.events)
    async def test_short_noise_burst_does_not_submit(self):
        await self.feed(100,80);await self.feed(0,1500);self.assertEqual(self.s.calls,[])
    async def test_mute_discards_current_segment(self):
        await self.feed(60,700);await self.v.configure('mute');await self.feed(60,1000)
        self.assertEqual(self.s.calls,[True]);self.assertFalse(self.s.recording);self.assertEqual(self.s.audio,b'')
        self.assertEqual(self.s.speech_status['stage'],'muted')
    async def test_character_playback_not_recognized(self):
        self.s.audio_play_until=time.monotonic()+10
        await self.feed(2000,2000);self.assertEqual(self.s.calls,[])
    async def test_disabled_source_does_not_record(self):
        self.s.engine.settings.values['stt_enabled']=False
        await self.feed(600,2000);self.assertEqual(self.s.calls,[])
    async def test_background_speech_cannot_cancel_pending_model_reply(self):
        self.s.turn_task=asyncio.create_task(asyncio.sleep(30))
        try:
            await self.feed(600,2000)
            self.assertEqual(self.s.calls,[]);self.assertFalse(self.s.turn_task.done())
        finally:
            self.s.turn_task.cancel();await asyncio.gather(self.s.turn_task,return_exceptions=True)
    async def test_queued_reply_is_protected_before_worker_starts(self):
        self.s.queue=asyncio.Queue();self.s.queue.put_nowait('pending')
        await self.feed(600,2000);self.assertEqual(self.s.calls,[])
    async def test_finished_reply_resumes_continuous_without_stop(self):
        self.s.turn_task=asyncio.create_task(asyncio.sleep(0));await self.s.turn_task
        await self.feed(600,700);await self.feed(0,1000)
        self.assertEqual(self.s.calls,[True,False]);self.assertTrue(self.v.enabled)
    async def test_mute_keeps_already_captured_recognition(self):
        task=asyncio.create_task(asyncio.sleep(30));self.s.transcription_task=task
        self.s.speech_status={'stage':'recognizing','transcript':''}
        try:
            await self.v.configure('mute');self.assertFalse(task.cancelled());self.assertFalse(task.done())
            self.assertEqual(self.s.speech_status['stage'],'recognizing');self.assertTrue(self.s.speech_status['muted'])
            await self.v.configure('start');self.assertFalse(task.done())
            await self.v.configure('stop');self.assertTrue(task.cancelled())
        finally:
            task.cancel();await asyncio.gather(task,return_exceptions=True)

if __name__=='__main__':unittest.main()
