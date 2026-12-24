"""One bounded PTT stream; hypotheses are previews, only final text is submitted."""
import asyncio
import base64
import json
import os
from pathlib import Path


class WindowsLiveSTT:
    def __init__(self,rate,channels,language,preview):
        self.rate,self.channels,self.language,self.preview=rate,channels,language,preview
        self.queue=asyncio.Queue(maxsize=1600)
        self.process=None
        self.overflow=False
        self.task=asyncio.create_task(self.run())

    def feed(self,pcm):
        if not self.task.done():
            try:self.queue.put_nowait(pcm)
            except asyncio.QueueFull:self.overflow=True;self.task.cancel()

    async def run(self):
        powershell=os.path.join(os.environ.get('WINDIR','C:\\Windows'),'System32/WindowsPowerShell/v1.0/powershell.exe')
        spawn=asyncio.create_task(asyncio.create_subprocess_exec(powershell,'-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-File',str(Path(__file__).with_name('windows_stt.ps1')),'-Live','-Language',self.language,'-SampleRate',str(self.rate),'-Channels',str(self.channels),stdin=asyncio.subprocess.PIPE,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.DEVNULL,creationflags=0x08000000))
        try:self.process=await asyncio.shield(spawn)
        except asyncio.CancelledError:
            process=await spawn
            if process.returncode is None:process.kill()
            await process.communicate()
            raise
        async def write():
            try:
                while True:
                    pcm=await self.queue.get()
                    if pcm is None:break
                    self.process.stdin.write(pcm);await self.process.stdin.drain()
                self.process.stdin.write(b'\0'*(self.rate*self.channels*2))
                await self.process.stdin.drain()
            finally:
                self.process.stdin.close()
        writer=asyncio.create_task(write())
        final=''
        try:
            while line:=await self.process.stdout.readline():
                item=json.loads(line.decode('utf-8-sig'))
                if item.get('error'):raise RuntimeError('WindowsStreamingRecognitionFailed')
                text=base64.b64decode(item['text_b64']).decode('utf-8')
                if item.get('final'):final=text
                elif text:await self.preview(text)
            await writer
            await self.process.wait()
            if self.process.returncode:raise RuntimeError('WindowsStreamingRecognitionFailed')
            return final
        finally:
            writer.cancel();await asyncio.gather(writer,return_exceptions=True)
            if self.process.returncode is None:self.process.kill()
            await self.process.communicate()

    async def finish(self,timeout=15):
        if self.overflow:raise RuntimeError('LiveAudioQueueFull')
        if not self.task.done():await self.queue.put(None)
        return await asyncio.wait_for(self.task,timeout)

    async def close(self):
        # WebSocket cleanup and app shutdown can close the same session. A
        # second cancellation during subprocess creation used to orphan it.
        if not self.task.done() and not self.task.cancelling():self.task.cancel()
        await asyncio.gather(self.task,return_exceptions=True)
