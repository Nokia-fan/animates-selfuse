import asyncio
from array import array
import base64
import json
from pathlib import Path
import unittest
from types import SimpleNamespace
import aiohttp
from aiohttp import web
from aiohttp.test_utils import TestServer
from bridge_engine import Engine,Session,ProviderError
from bridge_settings import DEFAULTS,validate,ConfigError
from bailian_live_stt import BailianLiveSTT,PCM16Mono


class Resampling(unittest.TestCase):
    def test_packet_boundaries_preserve_samples_and_duration(self):
        pcm=array('h',[((n*13)%16000)-8000 for n in range(24000)]).tobytes()
        whole=PCM16Mono(24000,1);expected=whole.feed(pcm)+whole.feed(b'',True)
        part=PCM16Mono(24000,1);actual=b''.join(part.feed(pcm[i:i+177]) for i in range(0,len(pcm),177))+part.feed(b'',True)
        self.assertEqual(actual,expected);self.assertEqual(len(actual),32000)
    def test_stereo_downmix_and_validation(self):
        r=PCM16Mono(16000,2);pcm=array('h',[400,-400]*1000).tobytes()
        out=r.feed(pcm)+r.feed(b'',True);self.assertEqual(out,b'\0'*2000)
        for change in ({'tts_first_audio_timeout':2},{'tts_stream_audio':'yes'},{'stt_realtime':1}):
            with self.assertRaises(ConfigError):validate({**DEFAULTS,**change})


class Streaming(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.gate=asyncio.Event();self.first_native=asyncio.Event();self.closed=asyncio.Event();self.appended=asyncio.Event()
        self.mode='tts';self.partial_error=False;self.initial_error=False;self.received=bytearray();self.modes=[];self.native=bytearray();self.previews=[];self.native_pcm=bytearray()
        self.pcm=array('h',[700]*24000).tobytes()
        async def ws_handler(request):
            ws=web.WebSocketResponse();await ws.prepare(request)
            try:
                await ws.send_json({'type':'session.created'})
                config=await ws.receive_json();self.modes.append(config['session'])
                if self.initial_error:
                    await ws.send_json({'type':'error'});await ws.receive();return ws
                await ws.send_json({'type':'session.updated'})
                if self.mode=='asr':
                    while True:
                        message=await ws.receive()
                        if message.type!=aiohttp.WSMsgType.TEXT:return ws
                        event=json.loads(message.data)
                        if event['type']=='input_audio_buffer.append':
                            self.received.extend(base64.b64decode(event['audio']));self.appended.set()
                            await ws.send_json({'type':'conversation.item.input_audio_transcription.text','text':'你','stash':'好'})
                        elif event['type']=='input_audio_buffer.commit':
                            await ws.receive_json()
                            await ws.send_json({'type':'conversation.item.input_audio_transcription.completed','transcript':'你好。'})
                            break
                    await ws.close();return ws
                await ws.receive_json();await ws.receive_json()
                for part in (self.pcm[:101],self.pcm[101:]):
                    await ws.send_json({'type':'response.audio.delta','delta':base64.b64encode(part).decode()})
                await self.gate.wait()
                if self.partial_error:await ws.send_json({'type':'error'})
                else:await ws.send_json({'type':'response.done','response':{'status':'completed'}})
                await ws.receive()
            finally:await ws.close();self.closed.set()
            return ws
        app=web.Application();app.router.add_get('/api-ws/v1/realtime',ws_handler)
        self.server=TestServer(app);await self.server.start_server();self.http=aiohttp.ClientSession()
        root=str(self.server.make_url('')).rstrip('/')
        self.cfg={**DEFAULTS,'tts_provider':'bailian','tts_api_base':root,'tts_api_key':'fixed-test-key','tts_model':'qwen3-tts-flash-realtime',
            'tts_voice':'Cherry','tts_timeout':5,'tts_first_audio_timeout':3,'tts_fallback_windows':True,'tts_playback_buffer_ms':0,
            'tts_coalesce_wait_ms':0,'emotion_enabled':False,'stt_api_base':root,'stt_api_key':'fixed-test-key','stt_timeout':5}
        self.engine=Engine(SimpleNamespace(values=self.cfg,path=Path(__file__).parent/'download_tmp/stream-pipeline-test/config.json'));self.engine.http=self.http
        class Sink:
            closed=False
            async def send_str(inner,s):pass
            async def send_bytes(inner,b):
                from bridge_protocol import decode_client_frame
                self.native.extend(b);self.native_pcm.extend(decode_client_frame(b)['pcm']);self.first_native.set()
        self.session=Session(self.engine,Sink())
        async def model(*args):yield '你好，这是固定的语音接口验证。'
        self.engine.model_chunks=model
    async def asyncTearDown(self):
        self.gate.set();await self.engine.close();await self.http.close();await self.server.close()
    async def test_native_pcm_before_provider_done_and_no_dropped_bytes(self):
        turn=asyncio.create_task(self.session.run_turn('固定测试'))
        await asyncio.wait_for(self.first_native.wait(),2)
        self.assertFalse(turn.done());self.assertFalse(self.gate.is_set())
        self.gate.set();await turn
        self.assertEqual(self.engine.last_turn['stage'],'audio_sent')
        self.assertEqual(self.engine.last_turn['audio_duration_ms'],1000)
        self.assertTrue(self.engine.last_turn['tts_stream_audio'])
        self.assertEqual(self.native_pcm,self.pcm)
    async def test_partial_online_error_does_not_replay_windows_sentence(self):
        called=[]
        async def local(*a):called.append(True);return self.pcm
        self.engine.synthesize_local=local;self.partial_error=True
        turn=asyncio.create_task(self.session.run_turn('固定测试'))
        await asyncio.wait_for(self.first_native.wait(),2);self.gate.set();await turn
        self.assertFalse(called);self.assertEqual(self.engine.last_turn['stage'],'failed')
    async def test_cancel_while_provider_streaming_closes_websocket(self):
        turn=asyncio.create_task(self.session.run_turn('固定测试'))
        await asyncio.wait_for(self.first_native.wait(),2);turn.cancel()
        await asyncio.gather(turn,return_exceptions=True);self.gate.set()
        await asyncio.wait_for(self.closed.wait(),2)
        self.assertEqual(self.engine.last_turn['stage'],'cancelled')
    async def test_asr_upload_and_cloud_preview_before_release(self):
        self.mode='asr'
        async def preview(text):self.previews.append(text)
        live=BailianLiveSTT(self.http,24000,1,self.cfg,preview)
        try:
            live.feed(self.pcm)
            await asyncio.wait_for(self.appended.wait(),2)
            for _ in range(50):
                if self.previews:break
                await asyncio.sleep(.01)
            self.assertEqual(self.previews[0],'你好');self.assertFalse(live.task.done())
            final=await live.finish(3)
            self.assertEqual(final,'你好。');self.assertEqual(self.modes[-1]['turn_detection'],None)
            self.assertEqual(len(self.received),32000)
        finally:await live.close()
    async def test_tts_connection_is_ready_while_model_has_not_produced_text(self):
        async def model(*args):
            for _ in range(100):
                if self.modes:break
                await asyncio.sleep(.01)
            self.assertTrue(self.modes);yield '你好，这是固定接口测试。'
        self.engine.model_chunks=model;self.gate.set()
        await self.session.run_turn('固定测试')
        self.assertTrue(self.engine.last_turn['tts_warm_connection'])
    async def test_initial_tts_error_can_fallback_once_before_any_cloud_pcm(self):
        self.initial_error=True;called=[]
        async def local(*a):called.append(True);return self.pcm
        self.engine.synthesize_local=local
        await self.session.run_turn('固定测试')
        self.assertEqual(called,[True]);self.assertEqual(self.native_pcm,self.pcm)
        self.assertEqual(self.engine.last_turn['stage'],'audio_sent')
    async def test_live_asr_error_falls_back_to_recorded_asr_and_submits_once(self):
        self.mode='asr';self.initial_error=True;self.cfg.update(stt_enabled=True,stt_provider='bailian',tts_enabled=False)
        calls=[]
        async def recorded(*args):calls.append(True);return '固定回退测试'
        self.engine.transcribe=recorded
        await self.session.ptt(True)
        self.session.media({'kind':'audio','sample_rate':24000,'channels':1,'pcm':self.pcm})
        await self.session.ptt(False);await self.session.transcription_task
        for _ in range(50):
            if self.engine.last_turn.get('stage')=='text_done':break
            await asyncio.sleep(.01)
        self.assertEqual(calls,[True]);self.assertTrue(self.session.speech_status['realtime_fallback'])
        self.assertEqual(len(self.session.history),2)
    async def test_continuous_warm_does_not_upload_and_mute_closes_it(self):
        self.mode='asr';self.cfg.update(stt_enabled=True,stt_provider='bailian',tts_enabled=False)
        await self.session.continuous.configure('start');task=self.session.stt_warm
        ws,_=await task;self.assertEqual(self.received,b'')
        await self.session.continuous.configure('mute')
        await asyncio.gather(*self.session.stt_warm_cleanup)
        self.assertTrue(ws.closed);self.assertIsNone(self.session.stt_warm)
    async def test_prepared_asr_reused_and_partial_never_submitted(self):
        self.mode='asr';self.cfg.update(stt_enabled=True,stt_provider='bailian',tts_enabled=False)
        await self.session.continuous.configure('start');await self.session.stt_warm
        self.assertEqual(len(self.modes),1)
        await self.session.ptt(True)
        self.session.media({'kind':'audio','sample_rate':24000,'channels':1,'pcm':self.pcm})
        await asyncio.wait_for(self.appended.wait(),2)
        self.assertEqual(self.session.history,[]);self.assertIsNone(self.session.transcription_task)
        await self.session.ptt(False);await self.session.transcription_task
        self.assertTrue(self.session.speech_status['realtime'])
        self.assertTrue(self.session.speech_status['realtime_timing']['warm_connection'])

if __name__=='__main__':unittest.main()
