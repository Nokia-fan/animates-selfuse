"""Explicit per-utterance cloud ASR stream; no disk audio and no speculative LLM submits."""
import asyncio
from array import array
import base64
import json
import time
from urllib.parse import urlsplit,urlunsplit,urlencode
import uuid
import aiohttp


async def open_asr_session(http,cfg):
    started=time.perf_counter();timing={};ws=None;root=urlsplit(cfg['stt_api_base'])
    url=urlunsplit(('wss' if root.scheme=='https' else 'ws',root.netloc,'/api-ws/v1/realtime',urlencode({'model':cfg['stt_realtime_model']}),''))
    try:
        async with asyncio.timeout(min(12,cfg['stt_timeout'])):
            ws=await http.ws_connect(url,headers={'Authorization':'Bearer '+cfg['stt_api_key']},heartbeat=15,
                max_msg_size=1024*1024,timeout=aiohttp.ClientWSTimeout(ws_close=.5))
            timing['connected_ms']=round((time.perf_counter()-started)*1000)
            event=await ws.receive_json()
            if not isinstance(event,dict) or event.get('type')!='session.created':raise ValueError('实时识别握手无效')
            timing['created_ms']=round((time.perf_counter()-started)*1000)
            await ws.send_json({'event_id':'event_'+uuid.uuid4().hex,'type':'session.update','session':{'input_audio_format':'pcm','sample_rate':16000,
                'input_audio_transcription':{'language':'zh' if cfg['stt_language']=='zh-CN' else 'en'},'turn_detection':None}})
            event=await ws.receive_json()
            if not isinstance(event,dict) or event.get('type')!='session.updated':raise ValueError('实时识别配置未确认')
            timing['session_ready_ms']=round((time.perf_counter()-started)*1000)
            return ws,timing
    except BaseException:
        if ws is not None:await ws.close()
        raise


class PCM16Mono:
    """Stateful linear resampler, keeping phase across arbitrary source packet boundaries."""
    def __init__(self,rate,channels):
        self.rate,self.channels=rate,channels;self.pending=bytearray();self.samples=[];self.position=0
    def feed(self,pcm,final=False):
        self.pending.extend(pcm);size=len(self.pending)//(2*self.channels)*(2*self.channels)
        source=array('h');source.frombytes(self.pending[:size]);del self.pending[:size]
        self.samples.extend(round(sum(source[i:i+self.channels])/self.channels) for i in range(0,len(source),self.channels))
        if final and self.samples:self.samples.append(self.samples[-1])
        out=array('h');limit=(len(self.samples)-1)*16000
        while self.position<limit:
            i,remainder=divmod(self.position,16000)
            out.append(round((self.samples[i]*(16000-remainder)+self.samples[i+1]*remainder)/16000));self.position+=self.rate
        consumed=min(self.position//16000,max(0,len(self.samples)-1))
        if consumed:self.samples=self.samples[consumed:];self.position-=consumed*16000
        return out.tobytes()


class BailianLiveSTT:
    cloud=True
    def __init__(self,http,rate,channels,cfg,preview,warm=None):
        self.http,self.cfg,self.preview=http,dict(cfg),preview
        self.warm=warm
        self.queue=asyncio.Queue(maxsize=1600);self.resampler=PCM16Mono(rate,channels)
        self.overflow=False;self.finishing=False;self.timing={};self.started=time.perf_counter()
        self.task=asyncio.create_task(self.run())
        # Consume the exception even when a recording stops before finish() is called.
        self.task.add_done_callback(lambda t:None if t.cancelled() else t.exception())
    def feed(self,pcm):
        if not self.task.done() and not self.finishing:
            try:self.queue.put_nowait(pcm)
            except asyncio.QueueFull:self.overflow=True;self.task.cancel()
    async def run(self):
        cfg=self.cfg
        async def send(ws,kind,**data):await ws.send_json({'event_id':'event_'+uuid.uuid4().hex,'type':kind,**data})
        async def receive(ws):
            msg=await ws.receive(timeout=min(15,cfg['stt_timeout']))
            if msg.type!=aiohttp.WSMsgType.TEXT:raise ValueError('实时识别连接提前关闭')
            event=json.loads(msg.data)
            if not isinstance(event,dict) or event.get('type') in ('error','conversation.item.input_audio_transcription.failed'):raise ValueError('实时识别服务不可用')
            return event
        connection,timing=await self.warm if self.warm is not None else await open_asr_session(self.http,cfg)
        if connection.closed:connection,timing=await open_asr_session(self.http,cfg)
        self.timing.update(timing);self.timing['warm_connection']=self.warm is not None
        async with connection as ws:
            self.timing['ready_after_capture_ms']=round((time.perf_counter()-self.started)*1000)
            committed=asyncio.Event()
            async def write():
                pending=bytearray()
                while True:
                    data=await self.queue.get()
                    if data is None:pending.extend(self.resampler.feed(b'',True));break
                    pending.extend(self.resampler.feed(data))
                    while len(pending)>=3200:
                        self.timing.setdefault('first_upload_ms',round((time.perf_counter()-self.started)*1000))
                        await send(ws,'input_audio_buffer.append',audio=base64.b64encode(pending[:3200]).decode());del pending[:3200]
                if pending:await send(ws,'input_audio_buffer.append',audio=base64.b64encode(pending).decode())
                await send(ws,'input_audio_buffer.commit');committed.set()
                self.timing['committed_ms']=round((time.perf_counter()-self.started)*1000)
                await send(ws,'session.finish')
            writer=asyncio.create_task(write())
            try:
                while True:
                    read=asyncio.create_task(receive(ws))
                    done,_=await asyncio.wait({read,writer},return_when=asyncio.FIRST_COMPLETED)
                    if writer in done and writer.exception():
                        read.cancel();await asyncio.gather(read,return_exceptions=True);raise writer.exception()
                    event=await read;kind=event.get('type')
                    if kind=='conversation.item.input_audio_transcription.text':
                        text=event.get('text','')+event.get('stash','')
                        if isinstance(text,str) and text:
                            self.timing.setdefault('first_preview_ms',round((time.perf_counter()-self.started)*1000));await self.preview(text)
                    elif kind=='conversation.item.input_audio_transcription.completed':
                        text=event.get('transcript')
                        if not committed.is_set() or not isinstance(text,str) or not text.strip():raise ValueError('实时识别没有完整文本')
                        self.timing['final_ms']=round((time.perf_counter()-self.started)*1000)
                        return text.strip()
                    elif kind=='session.finished':raise ValueError('实时识别没有清晰文本')
            finally:
                writer.cancel();await asyncio.gather(writer,return_exceptions=True)
                if not read.done():read.cancel()
                await asyncio.gather(read,return_exceptions=True)
    async def finish(self,timeout=15):
        if self.overflow:raise ValueError('实时识别音频队列超限')
        self.finishing=True
        if not self.task.done():await self.queue.put(None)
        return await asyncio.wait_for(self.task,timeout)
    async def close(self):
        if not self.task.done():self.task.cancel()
        await asyncio.gather(self.task,return_exceptions=True)
