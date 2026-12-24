"""Bounded phrase lookahead; timeout ticks never cancel the provider iterator."""
import asyncio
from conversation_text import protected_boundary


class SpeechBuffer:
    def __init__(self, first, subsequent,mode='hybrid'):
        self.text = ''
        self.first, self.subsequent, self.count = first, subsequent, 0
        self.mode=mode
        self.stats={'word_boundaries':0,'word_deferrals':0,'coalesced_sentences':0}

    def feed(self, text, final=False, expired=False):
        self.text += text
        out = []
        while self.text:
            target = max(24, self.first) if not self.count else self.subsequent
            # Prefer a full sentence, even when its first tokens arrive quickly.
            boundary = next((i+1 for i,c in enumerate(self.text)
                             if c in '。！？!?；;\n' or (c=='.' and i>0 and not self.text[i-1].isdigit()
                                 and ((i+1<len(self.text) and self.text[i+1].isspace())
                                      or i+1==len(self.text) and (final or self.mode=='legacy')))), None)
            if self.mode!='legacy' and boundary and boundary>max(80,target*2):boundary=None
            if self.mode!='legacy' and boundary is not None:
                # Already-available short sentences share one prosodic context.
                ends=[i+1 for i,c in enumerate(self.text[:max(80,target*2)]) if c in '。！？!?；;\n']
                merge=[n for n in ends if n<=target]
                if merge and merge[-1]>boundary:
                    self.stats['coalesced_sentences']+=len(merge)-1;boundary=merge[-1]
                # A genuinely short final reply is emitted at stream completion;
                # a short preamble waits at most the existing expiry interval.
                if boundary<min(12,max(6,self.first)) and not (final or expired):
                    following=[n for n in ends if n>boundary]
                    if following:
                        boundary=following[0];self.stats['coalesced_sentences']+=1
                    elif len(self.text)<max(80,target*2):break
                    else:boundary=None
            if boundary is None:
                commas = [i+1 for i,c in enumerate(self.text[:target]) if c in '，,、：: ' and i>=3
                          and protected_boundary(self.text,i+1,False) is not None]
                if self.mode!='legacy':commas=[n for n in commas if n>=min(12,max(6,self.first))]
                if commas and (expired or len(self.text)>=target):boundary=commas[-1]
                elif self.mode=='legacy' and len(self.text)>=max(80,target*2):boundary=max(80,target*2)
                elif final and (self.mode=='legacy' or len(self.text)<max(80,target*2)):boundary=len(self.text)
                elif self.mode!='legacy' and (len(self.text)>=max(80,target*2) or
                     (expired or self.mode=='words') and len(self.text)>=target+6):
                    from speech_words import safe_boundary
                    limit=max(80,target*2) if len(self.text)>=max(80,target*2) else target
                    boundary=safe_boundary(self.text,limit,lookahead=0 if final else 6,minimum=min(12,max(6,self.first)))
                    if final and boundary is None:boundary=len(self.text)
                    self.stats['word_boundaries' if boundary else 'word_deferrals']+=1
            if boundary is None:break
            boundary=protected_boundary(self.text,boundary,final)
            if boundary is None:break
            phrase,self.text=self.text[:boundary].strip(),self.text[boundary:]
            if phrase:out.append(phrase);self.count+=1
        return out


async def timed_chunks(source, wait_ms):
    """None signals a wait expiry; keep the same pending anext on slow models."""
    iterator=source.__aiter__()
    pending=None
    try:
        while True:
            if pending is None:pending=asyncio.create_task(anext(iterator))
            done,_=await asyncio.wait({pending},timeout=wait_ms/1000)
            if not done:
                yield None
                continue
            try:value=pending.result()
            except StopAsyncIteration:return
            finally:pending=None
            yield value
    finally:
        if pending is not None:
            pending.cancel()
            await asyncio.gather(pending,return_exceptions=True)
        if hasattr(iterator,'aclose'):await iterator.aclose()
