"""Real fixed speech tests, isolated/no archive, timings only, credentials never printed."""
import asyncio
import datetime
import json
from pathlib import Path
from types import SimpleNamespace
import time
import wave
import sys
import aiohttp
from bridge_engine import Engine,Session
from bridge_settings import Settings
from bailian_live_stt import BailianLiveSTT

W=Path(__file__).resolve().parent
async def main():
    cfg=dict(Settings(W/'bridge_config.json').values)
    cfg.update(followup_enabled=False,llm_memory_enabled=False,include_local_context=False,auto_reflection=False,
        system_prompt='你是语音助手。请只回答：你好，今天的语音接口测试已经完成。',tts_fallback_windows=False)
    result={'scope':'fixed synthetic recording and real configured providers, isolated/no store or archive; native PCM sink, not microphone or speaker','trials':[]}
    for streaming in ((True,) if '--stream-only' in sys.argv else (False,True)):
        settings=SimpleNamespace(values={**cfg,'tts_stream_audio':streaming},path=W/'download_tmp/stream-real/config.json')
        engine=Engine(settings);engine.http=aiohttp.ClientSession();preview=[];live=None
        trial={'streaming':streaming};begin=time.perf_counter()
        class Sink:
            closed=False
            async def send_str(self,s):pass
            async def send_bytes(self,b):trial.setdefault('sink_first_ms',round((time.perf_counter()-turn_started)*1000))
        try:
            with wave.open(str(W/'native_runtime/windows-stt-synthetic.wav'),'rb') as wav:
                rate=wav.getframerate();channels=wav.getnchannels();pcm=wav.readframes(wav.getnframes())
            if streaming:
                async def show(text):preview.append(round((time.perf_counter()-begin)*1000))
                live=BailianLiveSTT(engine.http,rate,channels,cfg,show)
                for i in range(0,len(pcm),rate*channels*2//10):
                    live.feed(pcm[i:i+rate*channels*2//10]);await asyncio.sleep(.1)
                released=time.perf_counter();text=await live.finish(15)
                trial['asr_after_release_ms']=round((time.perf_counter()-released)*1000)
                trial['asr_timing']=dict(live.timing);trial['cloud_preview_count']=len(preview)
            else:
                released=time.perf_counter();text=await engine.transcribe(pcm,rate,channels,cfg)
                trial['asr_after_release_ms']=round((time.perf_counter()-released)*1000)
            trial['fixed_hello_recognized']='你好' in text
            session=Session(engine,Sink());turn_started=time.perf_counter();await session.run_turn(text)
            fields=['stage','llm_first_token_ms','llm_done_ms','first_phrase_ready_ms','tts_first_request_ms','tts_first_provider_pcm_ms',
                'tts_first_chunk_ms','tts_first_request_duration_ms','tts_first_sentence_done_ms','tts_first_session_return_ms',
                'first_audio_ms','playback_buffer_wait_ms','completed_ms','tts_actual_provider','audio_gap_ms','tts_stream_audio','tts_connection','tts_warm_connection']
            trial['turn']={k:v for k,v in engine.last_turn.items() if k in fields}
            trial['passed']=trial['fixed_hello_recognized'] and engine.last_turn['stage']=='audio_sent' and engine.last_turn.get('tts_actual_provider')=='bailian'
            if streaming and 'tts_first_sentence_done_ms' in engine.last_turn:
                trial['native_pcm_before_sentence_done']=engine.last_turn['first_audio_ms']<engine.last_turn['tts_first_sentence_done_ms']
        except Exception as exc:trial.update(passed=False,error_type=type(exc).__name__)
        finally:
            if live:await live.close()
            await engine.close()
        result['trials'].append(trial)
    result['passed']=all(t['passed'] for t in result['trials'])
    folder=W/('stream-latency-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));folder.mkdir()
    (folder/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (W/'native_runtime/stream-latency-path.txt').write_text(str(folder),encoding='utf-8')
    print(json.dumps({'folder':str(folder),**result},ensure_ascii=False))

if __name__=='__main__':asyncio.run(main())
