"""One warm, cancellation-safe local SAPI worker. PCM never touches disk."""
import asyncio
import base64
import json
import os
from pathlib import Path


class WindowsTTS:
    def __init__(self):
        self.process=None
        self.lock=asyncio.Lock()
        self.last_voice=''

    async def _start(self):
        if self.process and self.process.returncode is None:return
        powershell=Path(os.environ.get('WINDIR','C:/Windows'))/'System32/WindowsPowerShell/v1.0/powershell.exe'
        launch=asyncio.create_task(asyncio.create_subprocess_exec(str(powershell),'-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-File',str(Path(__file__).with_name('windows_tts.ps1')),stdin=asyncio.subprocess.PIPE,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.DEVNULL,limit=8*1024*1024,creationflags=0x08000000))
        try:self.process=await asyncio.shield(launch)
        except asyncio.CancelledError:
            self.process=await launch;await self.close();raise
        ready=json.loads(await asyncio.wait_for(self.process.stdout.readline(),8))
        if not ready.get('ready'):raise RuntimeError('WindowsTTSUnavailable')

    async def synthesize(self,text,rate=0,voice=''):
        async with self.lock:
            try:
                await self._start()
                self.process.stdin.write((json.dumps({'text':text,'rate':rate,'voice':voice},ensure_ascii=False)+'\n').encode('utf-8'))
                await self.process.stdin.drain()
                result=json.loads(await asyncio.wait_for(self.process.stdout.readline(),15))
                if result.get('error'):raise RuntimeError('WindowsTTSUnavailable')
                self.last_voice=result.get('voice','')
                return base64.b64decode(result['pcm'],validate=True)
            except BaseException:
                await self.close();raise

    async def warmup(self):
        async with self.lock:
            try:await self._start()
            except BaseException:
                await self.close();raise

    async def close(self):
        process,self.process=self.process,None
        if process and process.returncode is None:
            process.kill();await process.communicate()
