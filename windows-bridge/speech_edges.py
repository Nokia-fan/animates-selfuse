"""Conservative PCM edge silence reduction; never remove internal pauses."""
from array import array
import math


def edge_info(pcm,rate=24000):
    samples=array('h');samples.frombytes(pcm)
    step=max(1,rate//100)
    levels=[math.sqrt(sum(v*v for v in samples[i:i+step])/len(samples[i:i+step])) for i in range(0,len(samples),step)]
    peak=max(levels,default=0)
    threshold=max(8,min(60,peak*.01))
    active=[i for i,v in enumerate(levels) if v>=threshold]
    first=active[0]*step if active else 0
    end=min(len(samples),(active[-1]+1)*step) if active else len(samples)
    return {'leading_ms':round(first*1000/rate),'trailing_ms':round((len(samples)-end)*1000/rate),
            'duration_ms':round(len(samples)*1000/rate),'threshold_rms':round(threshold,2)},first,end


def trim_edges(pcm,rate=24000):
    info,first,end=edge_info(pcm,rate)
    # Preserve soft consonants/breath onsets and natural release. Do not join by
    # crossfading speech, stretch voices, or touch silence inside an utterance.
    start=max(0,first-rate*80//1000)
    stop=min(len(pcm)//2,end+rate*160//1000)
    if info['duration_ms']<250 or stop<=start:return pcm,0
    result=pcm[start*2:stop*2]
    return result,round((len(pcm)-len(result))*500/rate)
