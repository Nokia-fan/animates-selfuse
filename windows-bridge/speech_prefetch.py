"""Bounded two-request TTS prefetch, retaining exact phrase/mood order."""
import asyncio


async def ordered_phrases(queue,synthesize,prefetch=2,grace_ms=200):
    jobs=asyncio.Queue(maxsize=prefetch)
    slots=asyncio.Semaphore(prefetch)
    running=set()
    async def produce():
        carry=None;ended=False
        while not ended:
            item=carry if carry is not None else await queue.get();carry=None
            if item is None:break
            text,mood=item;deadline=asyncio.get_running_loop().time()+grace_ms/1000
            while grace_ms>0 and len(text)<32:
                try:next_item=queue.get_nowait()
                except asyncio.QueueEmpty:
                    remaining=deadline-asyncio.get_running_loop().time()
                    if remaining<=0:break
                    try:next_item=await asyncio.wait_for(queue.get(),remaining)
                    except TimeoutError:break
                if next_item is None:ended=True;break
                if next_item[1]!=mood or len(text)+len(next_item[0])>32:carry=next_item;break
                text+=next_item[0]
            await slots.acquire()
            job=asyncio.create_task(synthesize(text,mood));running.add(job)
            await jobs.put((job,text,mood))
        await jobs.put(None)
    producer=asyncio.create_task(produce())
    try:
        while True:
            item=await jobs.get()
            if item is None:break
            job,text,mood=item
            try:result=await job
            finally:running.discard(job);slots.release()
            yield text,mood,result
        await producer
    finally:
        producer.cancel()
        for job in running:job.cancel()
        await asyncio.gather(producer,*running,return_exceptions=True)
