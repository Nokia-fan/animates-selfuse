"""One real TTS and ASR roundtrip on fixed text, no chat or personal records."""
import asyncio
import datetime
import hashlib
import io
import json
from pathlib import Path
import time
import wave
import aiohttp
from bridge_engine import Engine,ProviderError,audio_summary
from bridge_settings import Settings,validate

WORK=Path(__file__).resolve().parent
TEXT='你好，这是语音接口测试。今天天气很好。'


async def main():
    stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
    folder=WORK/('bailian-live-'+stamp);folder.mkdir()
    s=Settings(WORK/'bridge_config.json')
    cfg=validate({**s.values,'tts_provider':'bailian','tts_api_base':'https://dashscope.aliyuncs.com',
        'tts_model':'qwen3-tts-flash-realtime','tts_voice':'Cherry','tts_rate':0,'tts_fallback_windows':False,
        'stt_provider':'bailian','stt_api_base':'https://dashscope.aliyuncs.com/compatible-mode/v1',
        'stt_model':'qwen3-asr-flash','stt_enabled':True,'stt_language':'zh-CN'})
    engine=Engine(s)
    result={'scope':'fixed synthetic text/audio, real DashScope, no personal chat or record','tts_model':cfg['tts_model'],
        'stt_model':cfg['stt_model'],'voice':cfg['tts_voice'],'text':TEXT,'windows_fallback_disabled':True}
    try:
        async with aiohttp.ClientSession() as engine.http:
            start=time.monotonic();pcm=await engine.synthesize_online(TEXT,cfg)
            result['tts_total_ms']=round((time.monotonic()-start)*1000)
            result['audio']=audio_summary(pcm,cfg['sample_rate'],1)
            output=io.BytesIO()
            with wave.open(output,'wb') as wav:
                wav.setframerate(cfg['sample_rate']);wav.setnchannels(1);wav.setsampwidth(2);wav.writeframes(pcm)
            audio=output.getvalue();(folder/'fixed-test.wav').write_bytes(audio)
            result['audio_sha256']=hashlib.sha256(audio).hexdigest()
            start=time.monotonic();recognized=await engine.transcribe(pcm,cfg['sample_rate'],1,cfg)
            result['stt_total_ms']=round((time.monotonic()-start)*1000)
            result['recognized_fixed_text']=recognized
            result['passed']=('语音接口测试' in recognized and '天气' in recognized and result['audio']['rms']>0)
    except Exception as exc:
        result['passed']=False;result['error_type']=type(exc).__name__
        if isinstance(exc,ProviderError):result['safe_error']=str(exc)
    (folder/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (WORK/'native_runtime/bailian-live-path.txt').write_text(str(folder),encoding='utf-8')
    print(json.dumps({'evidence':str(folder/'verification.json'),**result},ensure_ascii=False))


if __name__=='__main__':asyncio.run(main())
