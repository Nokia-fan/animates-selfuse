"""Eight bounded real TTS calls, fixed scripts, waveform edge measurements."""
import asyncio
import datetime
import hashlib
import json
from pathlib import Path
import time
import wave
import aiohttp
from bridge_engine import Engine
from bridge_settings import Settings
from speech_edges import edge_info,trim_edges

WORK=Path(__file__).resolve().parent
GROUPS={'broken_word':['今天','的天气不错，很适合出去散步。'],
        'clauses':['今天的天气不错，','很适合出去散步。'],
        'whole_weather':['今天的天气不错，很适合出去散步。'],
        'tiny_clause':['好的，','我们先一起看看今天的天气。'],
        'whole_short':['好的，我们先一起看看今天的天气。']}


def write_wav(path,pcm):
    with wave.open(str(path),'wb') as wav:
        wav.setframerate(24000);wav.setnchannels(1);wav.setsampwidth(2);wav.writeframes(pcm)


async def main():
    stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
    folder=WORK/('speech-audio-experiment-'+stamp);folder.mkdir()
    engine=Engine(Settings(WORK/'bridge_config.json'))
    cfg={**engine.settings.values,'tts_fallback_windows':False}
    assert cfg['tts_provider']=='bailian'
    result={'scope':'fixed texts, real TTS only, no LLM/ASR/private dialogue; broken_word is deliberately artificial illustration','clips':{},'groups':{}}
    cache={}
    try:
        async with aiohttp.ClientSession() as engine.http:
            for text in dict.fromkeys(t for values in GROUPS.values() for t in values):
                assert len(cache)<8
                started=time.perf_counter();pcm=await engine.synthesize_online(text,cfg);cache[text]=pcm
                ident=hashlib.sha256(text.encode()).hexdigest()[:10]
                write_wav(folder/(ident+'.wav'),pcm)
                cleaned,removed=trim_edges(pcm)
                result['clips'][text]={'request_ms':round((time.perf_counter()-started)*1000),**edge_info(pcm)[0],
                    'removed_edge_ms':removed,'trimmed_edges':edge_info(cleaned)[0],'file':ident+'.wav'}
            for name,texts in GROUPS.items():
                raw=b''.join(cache[t] for t in texts)
                cleaned=b''.join(trim_edges(cache[t])[0] for t in texts)
                write_wav(folder/(name+'-raw.wav'),raw);write_wav(folder/(name+'-edges.wav'),cleaned)
                seams=[result['clips'][a]['trailing_ms']+result['clips'][b]['leading_ms'] for a,b in zip(texts,texts[1:])]
                result['groups'][name]={'segments':len(texts),'raw_internal_edge_silence_ms':seams,'raw_ms':len(raw)//48,'trimmed_ms':len(cleaned)//48}
        result['passed']=True
    except Exception as exc:result['passed']=False;result['failure_type']=type(exc).__name__
    result['real_tts_requests_completed']=len(cache)
    (folder/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (WORK/'native_runtime/speech-audio-experiment-path.txt').write_text(str(folder),encoding='utf-8')
    print(json.dumps({'folder':str(folder),**result},ensure_ascii=False))


if __name__=='__main__':asyncio.run(main())
