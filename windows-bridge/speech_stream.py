"""Ordered bounded sentence prefetch with immediate PCM forwarding and a short tail reserve."""
import asyncio
import time
from conversation_text import plain_text
from speech_prefetch import ordered_phrases
from voice_router import resolve_tts_profile, tts_warm_key


async def stream_audio(engine,phrases,cfg,record,elapsed,guard):
    slots=asyncio.Semaphore(cfg['tts_prefetch']);tasks=set()
    rate=cfg['sample_rate'];packet=rate//10*2;tail=rate*2*400//1000
    warm=cfg.get('_tts_warm_task')
    warm_key=cfg.get('_tts_warm_key')
    character=cfg.get('_character','')
    record['tts_prefetch']=cfg['tts_prefetch'];record['tts_stream_audio']=True
    async def prepare(phrase,mood):
        nonlocal warm
        await slots.acquire()
        resolved_cfg,voice_meta=resolve_tts_profile(cfg,character,mood)
        connection=None
        if warm is not None:
            if warm_key is None or warm_key==tts_warm_key(resolved_cfg):
                connection=warm
            warm=None
        queue=asyncio.Queue(maxsize=16)
        async def run():
            began=time.perf_counter();at=elapsed();timing={};pending=bytearray();received=False
            async def deliver(data):
                nonlocal received
                received=True;guard();pending.extend(data)
                record.setdefault('tts_first_provider_pcm_ms',elapsed())
                while len(pending)>=tail+packet:
                    piece=bytes(pending[:packet]);del pending[:packet]
                    await queue.put((piece,False))
            try:
                text=plain_text(phrase,speech=True)
                if text:
                    guard();record.setdefault('tts_first_request_ms',at)
                    request_cfg={**resolved_cfg,'_speech_timing':timing,'_pcm_sink':deliver}
                    if connection is None:request_cfg.pop('_tts_warm_task',None)
                    else:request_cfg['_tts_warm_task']=connection
                    record.setdefault('tts_voice_used',voice_meta['voice'])
                    record.setdefault('tts_mood_voices',[]).append({'mood':voice_meta['mood'],'voice':voice_meta['voice'],'model':voice_meta['model'],'matched':voice_meta['matched']})
                    pcm=await engine.synthesize(text,request_cfg)
                    if 'connection' in timing:record.setdefault('tts_connection',timing['connection'])
                    record.setdefault('tts_warm_connection',timing.get('warm_connection',False))
                    if 'response_done_ms' in timing:record.setdefault('tts_first_sentence_done_ms',at+timing['response_done_ms'])
                    record.setdefault('tts_first_session_return_ms',elapsed())
                    if not received:pending.extend(pcm)  # Windows fallback still returns a complete sentence.
                    record['tts_actual_provider']=timing.get('actual_provider','windows' if cfg['tts_provider']=='windows' or time.monotonic()<engine.tts_retry_after else cfg['tts_provider'])
                    while len(pending)>tail:
                        piece=bytes(pending[:packet]);del pending[:packet]
                        await queue.put((piece,False))
                    if pending:await queue.put((bytes(pending),True))
                    record['tts_segments']=record.get('tts_segments',0)+1
                    record['tts_compute_ms']=record.get('tts_compute_ms',0)+round((time.perf_counter()-began)*1000)
                await queue.put(None)
            except Exception as ex:await queue.put(ex)
            finally:slots.release()
        task=asyncio.create_task(run());tasks.add(task)
        return queue,task
    source=ordered_phrases(phrases,prepare,cfg['tts_prefetch'],0 if cfg['tts_phrase_policy']=='legacy' else cfg['tts_coalesce_wait_ms'])
    try:
        async for phrase,mood,(queue,task) in source:
            first=True
            while True:
                item=await queue.get()
                if item is None:break
                if isinstance(item,Exception):raise item
                pcm,last=item;guard()
                record.setdefault('tts_first_chunk_ms',elapsed())
                record.setdefault('tts_first_request_duration_ms',record['tts_first_chunk_ms']-record['tts_first_request_ms'])
                record['audio_duration_ms']+=round(len(pcm)*500/rate)
                yield pcm,mood,plain_text(phrase),first,last
                first=False
            await task;tasks.discard(task)
    finally:
        await source.aclose()
        for task in tasks:task.cancel()
        await asyncio.gather(*tasks,return_exceptions=True)
