"""Small pitch-preserving WSOLA extension of a stable voiced tail; no dependencies."""
from array import array
import math


def stretch_tail(pcm,rate,extra_ms=120):
    if not 0<extra_ms<=200 or rate<8000 or len(pcm)%2:return pcm,0
    samples=array('h');samples.frombytes(pcm);hop=max(1,rate//100)
    levels=[math.sqrt(sum(x*x for x in samples[i:i+hop])/len(samples[i:i+hop])) for i in range(0,len(samples),hop)]
    if not levels or max(levels)<80:return pcm,0
    active=[i for i,v in enumerate(levels) if v>max(50,max(levels)*.12)]
    end=min(len(samples),(active[-1]+1)*hop)
    # Preserve trailing silence and consonants; do not manufacture speech from noise.
    if len(samples)-end>rate*.35:return pcm,0
    start=max(0,end-round(rate*.2));part=list(samples[start:end])
    grain=round(rate*.04);overlap=grain//2
    if len(part)<grain*2:return pcm,0
    probe=part[-grain:];step=max(1,rate//4000);best=-1
    if sum((a<0)!=(b<0) for a,b in zip(probe,probe[1:]))<4:return pcm,0
    for lag in range(max(1,rate//400),rate//80,step):
        a=probe[lag::step];b=probe[:-lag:step];dot=sum(x*y for x,y in zip(a,b));norm=math.sqrt(sum(x*x for x in a)*sum(x*x for x in b))
        if norm:best=max(best,dot/norm)
    if best<.78:return pcm,0
    extra=round(rate*extra_ms/1000);target=len(part)+extra;ratio=target/len(part)
    output=[0]*target;output[:grain]=part[:grain];positions=list(range(overlap,target-grain+1,overlap))
    if not positions or positions[-1]!=target-grain:positions.append(target-grain)
    for pos in positions:
        expected=round(pos/ratio);maximum=len(part)-grain
        if pos==target-grain:chosen=maximum
        else:
            lo=max(0,expected-rate//160);hi=min(maximum,expected+rate//160);chosen=max(0,min(maximum,expected));score=-2
            reference=output[pos:pos+overlap:step];energy=sum(x*x for x in reference)
            for candidate in range(lo,hi+1,step):
                data=part[candidate:candidate+overlap:step];norm=math.sqrt(energy*sum(x*x for x in data))
                current=sum(x*y for x,y in zip(reference,data))/norm if norm else -1
                if current>score:score=current;chosen=candidate
        for i in range(grain):
            at=pos+i
            if at>=target:break
            if i<overlap:
                weight=i/overlap;output[at]=round(output[at]*(1-weight)+part[chosen+i]*weight)
            else:output[at]=part[chosen+i]
    result=array('h',samples[:start]);result.extend(max(-32768,min(32767,x)) for x in output);result.extend(samples[end:])
    return result.tobytes(),round(extra*1000/rate)
