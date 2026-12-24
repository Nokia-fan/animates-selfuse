"""Real bridge scheduling with fixed model delays/mock PCM; no provider calls."""
import asyncio
import datetime
import json
from pathlib import Path
from test_speech_flow import AdaptiveBufferTests

WORK=Path(__file__).resolve().parent


async def main():
    runner=AdaptiveBufferTests()
    rows=[]
    for case,first,stall in [('long_first',1600,.2),('short_first',200,.95),('long_stall',200,1.8)]:
        for policy,wait,reserve in [('baseline',450,0),('fixed_delay',1000,0),('adaptive',900,1200)]:
            record=await runner.run_case(wait,reserve,first,stall)
            rows.append({'case':case,'policy':policy,'mock_model_stall_ms':round(stall*1000),'first_pcm_ms':first,**record})
    result={'scope':'9 real bridge/websocket scheduling runs, fixed local model and PCM; no LLM/TTS supplier or loudspeaker acceptance','rows':rows,
        'passed':all(r['stage']=='audio_sent' for r in rows)}
    stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
    folder=WORK/('speech-pipeline-experiment-'+stamp);folder.mkdir()
    (folder/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (WORK/'native_runtime/speech-pipeline-experiment-path.txt').write_text(str(folder),encoding='utf-8')
    print(json.dumps({'folder':str(folder),**result},ensure_ascii=False))


if __name__=='__main__':asyncio.run(main())
