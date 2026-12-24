import asyncio
from array import array
import math
import random
import time
import unittest
from types import SimpleNamespace
from pathlib import Path
from speech_prefetch import ordered_phrases
from speech_tail import stretch_tail


class PrefetchTests(unittest.IsolatedAsyncioTestCase):
    async def test_two_requests_prepare_concurrently_but_deliver_in_order(self):
        queue=asyncio.Queue();await queue.put(('第一句。','neutral'));await queue.put(('第二句。','happy'));await queue.put(None)
        active=0;peak=0;finished=[]
        async def synth(text,mood):
            nonlocal active,peak
            active+=1;peak=max(peak,active)
            await asyncio.sleep(.06 if text.startswith('第一') else .01)
            active-=1;finished.append(text);return text
        got=[x async for x in ordered_phrases(queue,synth,2,0)]
        self.assertEqual(peak,2);self.assertEqual(finished,['第二句。','第一句。']);self.assertEqual([x[0] for x in got],['第一句。','第二句。'])
    async def test_merge_only_available_same_mood_and_preserve_exact_text(self):
        queue=asyncio.Queue()
        for item in [('我今天','neutral'),('吃饭。','neutral'),('然后呢？','happy'),None]:await queue.put(item)
        async def synth(text,mood):return text
        got=[x async for x in ordered_phrases(queue,synth,2,200)]
        self.assertEqual([(x[0],x[1]) for x in got],[('我今天吃饭。','neutral'),('然后呢？','happy')])
    async def test_cancellation_closes_all_inflight_jobs(self):
        queue=asyncio.Queue()
        for item in [('一','neutral'),('二','happy'),None]:await queue.put(item)
        closed=[];begun=asyncio.Event()
        async def synth(text,mood):
            try:begun.set();await asyncio.sleep(10)
            finally:closed.append(text)
        async def consume():return [x async for x in ordered_phrases(queue,synth,2,0)]
        task=asyncio.create_task(consume());await begun.wait();await asyncio.sleep(.01);task.cancel()
        with self.assertRaises(asyncio.CancelledError):await task
        self.assertEqual(set(closed),{'一','二'})
    async def test_grace_is_bounded_on_stalled_model(self):
        queue=asyncio.Queue();await queue.put(('第一段','neutral'))
        async def synth(text,mood):return text
        stream=ordered_phrases(queue,synth,2,30);began=time.perf_counter();first=await anext(stream)
        self.assertEqual(first[0],'第一段');self.assertLess(time.perf_counter()-began,.5);await stream.aclose()
    async def test_long_reply_not_merged_into_full_response_wait(self):
        queue=asyncio.Queue()
        for item in [('甲'*24,'neutral'),('乙'*12,'neutral'),None]:await queue.put(item)
        async def synth(text,mood):return text
        got=[x async for x in ordered_phrases(queue,synth,2,80)]
        self.assertEqual([x[0] for x in got],['甲'*24,'乙'*12])


class TailTests(unittest.TestCase):
    def tone(self,rate=24000,f=220):return array('h',(round(8000*math.sin(2*math.pi*f*i/rate)) for i in range(rate//2))).tobytes()
    def test_stable_tail_extended_without_changing_prefix_peak_or_pitch(self):
        pcm=self.tone();out,added=stretch_tail(pcm,24000,120)
        self.assertEqual(added,120);self.assertEqual(len(out)-len(pcm),5760);self.assertEqual(out[:1000],pcm[:1000]);self.assertEqual(out[-300:],pcm[-300:])
        samples=array('h');samples.frombytes(out);self.assertLessEqual(max(abs(x) for x in samples),8000)
        tail=samples[-7200:-2400];cross=sum(a<=0<b for a,b in zip(tail,tail[1:]));self.assertLess(abs(cross/(len(tail)/24000)-220),10)
    def test_silence_dc_and_unvoiced_noise_not_stretched(self):
        random.seed(7)
        for pcm in [b'\0'*24000,array('h',[800]*12000).tobytes(),array('h',[random.randint(-8000,8000) for _ in range(12000)]).tobytes()]:
            self.assertEqual(stretch_tail(pcm,24000,120),(pcm,0))
    def test_disabled_and_invalid_budget_are_passthrough(self):
        pcm=self.tone()
        for ms in [0,201,-1]:self.assertEqual(stretch_tail(pcm,24000,ms),(pcm,0))
    def test_trailing_silence_remains_and_extension_is_bounded(self):
        pcm=self.tone()+b'\0'*4800;out,added=stretch_tail(pcm,24000,200)
        self.assertEqual(added,200);self.assertEqual(out[-4800:],pcm[-4800:])
    def test_configuration_limits(self):
        from bridge_settings import DEFAULTS,validate,ConfigError
        for key,value in [('tts_prefetch',0),('tts_prefetch',3),('tts_coalesce_wait_ms',401),('tts_tail_stretch_ms',201)]:
            with self.subTest(key=key,value=value),self.assertRaises(ConfigError):validate({**DEFAULTS,key:value})


class PreviewCleanupTests(unittest.IsolatedAsyncioTestCase):
    async def test_cloud_recognition_can_submit_before_preview_cleanup_finishes(self):
        from bridge_engine import Engine,Session
        from bridge_settings import DEFAULTS
        release=asyncio.Event();closed=asyncio.Event();model_started=asyncio.Event()
        class Live:
            async def close(self):await release.wait();closed.set()
        class Sink:
            closed=False
            async def send_str(self,s):pass
        cfg={**DEFAULTS,'tts_enabled':False,'stt_enabled':True,'stt_provider':'bailian','followup_enabled':False}
        engine=Engine(SimpleNamespace(values=cfg,path=Path(__file__).parent/'download_tmp/preview-test/config.json'))
        async def transcribe(*args):return '固定识别测试'
        async def model(*args):model_started.set();yield '固定回复。'
        engine.transcribe=transcribe;engine.model_chunks=model;s=Session(engine,Sink())
        s.live_stt=Live();s.audio=bytearray(array('h',[200]*8000).tobytes());s.audio_format=(16000,1)
        try:
            await s.ptt(False)
            await asyncio.wait_for(model_started.wait(),2)
            self.assertFalse(closed.is_set());release.set();await s.transcription_task
            self.assertTrue(closed.is_set())
        finally:release.set();await engine.close()

if __name__=='__main__':unittest.main()
