"""At most four real TTS requests for actual old/new planner outputs."""
import asyncio
import datetime
import json
from pathlib import Path
import time
import aiohttp
from bridge_engine import Engine
from bridge_settings import Settings
from experiment_speech_audio import write_wav
from speech_edges import edge_info

WORK=Path(__file__).resolve().parent


async def main():
    planner=Path((WORK/'native_runtime/speech-planner-experiment-path.txt').read_text(encoding='utf-8'))
    rows=json.loads((planner/'results.json').read_text(encoding='utf-8'))['rows']
    selected={name:next(r for r in rows if r['policy']==name and r['case']=='short_clause' and r['rate']==80 and r['stall_ms']==650) for name in ('baseline','hybrid')}
    texts=list(dict.fromkeys(s['text'] for row in selected.values() for s in row['segments']))
    assert len(texts)<=4
    stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
    folder=WORK/('speech-ab-'+stamp);folder.mkdir()
    engine=Engine(Settings(WORK/'bridge_config.json'));cache={};calls=[]
    async with aiohttp.ClientSession() as engine.http:
        for text in texts:
            start=time.perf_counter();pcm=await engine.synthesize_online(text,{**engine.settings.values,'tts_fallback_windows':False})
            cache[text]=pcm;calls.append({'text':text,'request_ms':round((time.perf_counter()-start)*1000),**edge_info(pcm)[0]})
    groups={}
    for name,row in selected.items():
        pcm=b''.join(cache[s['text']] for s in row['segments']);write_wav(folder/(name+'.wav'),pcm)
        groups[name]={'segments':row['segments'],'audio_ms':len(pcm)//48,'requests':len(row['segments'])}
    result={'scope':'real TTS for actual planner-produced fixed text segments; concatenation excludes simulated network gaps; listening judgement pending',
        'calls':calls,'groups':groups,'passed':True}
    (folder/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (WORK/'native_runtime/speech-ab-path.txt').write_text(str(folder),encoding='utf-8')
    print(json.dumps({'folder':str(folder),**result},ensure_ascii=False))


if __name__=='__main__':asyncio.run(main())
