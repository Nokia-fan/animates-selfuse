"""Real pipe-fed hypotheses before EOF; synthetic fixture only, no microphone/network."""
import asyncio
import json
import datetime
from pathlib import Path
import time
import wave
from windows_live_stt import WindowsLiveSTT

async def main():
    root=Path(__file__).parent
    with wave.open(str(root/'native_runtime/windows-stt-synthetic.wav'),'rb') as w:
        rate,channels=w.getframerate(),w.getnchannels();pcm=w.readframes(w.getnframes())
    updates=[];released=False;started=time.perf_counter()
    async def preview(text):updates.append({'before_release':not released,'ms':round((time.perf_counter()-started)*1000),'text':text})
    stream=WindowsLiveSTT(rate,channels,'zh-CN',preview)
    try:
        size=rate*channels*2//10
        for offset in range(0,len(pcm),size):
            stream.feed(pcm[offset:offset+size]);await asyncio.sleep(.1)
        stream.feed(b'\0'*(rate*channels*2));await asyncio.sleep(2)
        released=True
        text=await stream.finish(15)
        assert text and any(x['before_release'] for x in updates),'No live hypotheses before release'
        report={'synthetic_only':True,'network':False,'microphone':False,'partial_before_release':True,'updates':len(updates),'first_partial_ms':updates[0]['ms'],'final_text':text,'passed':True}
        (root/'native_runtime'/('windows-live-smoke-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps(report,ensure_ascii=True))
    finally:await stream.close()

if __name__=='__main__':asyncio.run(main())
