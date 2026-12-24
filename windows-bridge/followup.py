"""Owned follow-up scheduling on the shipped response/audio/effect wire."""
import asyncio
import time
import ctypes


def system_idle_seconds():
    """Input age only: never inspect key values, text, windows or screenshots."""
    try:
        class LastInput(ctypes.Structure):
            _fields_=[('size',ctypes.c_uint),('tick',ctypes.c_uint)]
        info=LastInput();info.size=ctypes.sizeof(info)
        if not ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info)):return None
        now=ctypes.windll.kernel32.GetTickCount()&0xffffffff
        return ((now-info.tick)&0xffffffff)/1000
    except (AttributeError,OSError):return None


class FollowupSkip(Exception):
    pass


async def followup_stream(source):
    prefix='';opened=False
    async for chunk in source:
        if opened:yield chunk;continue
        prefix+=chunk
        stripped=prefix.lstrip()
        if stripped.startswith('[[SKIP]]'):raise FollowupSkip()
        if '[[SKIP]]'.startswith(stripped):continue
        opened=True;yield prefix
    if not opened:raise FollowupSkip()


class Followup:
    def __init__(self,session):
        self.s=session;self.typing=False;self.epoch=0;self.armed=False
        self.attempts=0;self.last=time.monotonic();self.voice_until=0
        self.task=None;self.response_id=None;self.playing=False
        self.loop_task=asyncio.create_task(self.loop())

    async def activity(self,kind,active=None):
        self.epoch+=1;self.last=time.monotonic()
        if kind=='typing':self.typing=active
        if kind=='submit':self.typing=False;self.armed=False
        if kind=='vad':self.voice_until=self.last+.35
        if kind=='stop':self.armed=False
        await self.stop()

    async def stop(self):
        if self.task and not self.task.done():
            # Cancel the original audio inference/playback on Unity's main thread.
            await self.s.send('local.followup.cancel',{'id':self.response_id})
            self.task.cancel();await asyncio.gather(self.task,return_exceptions=True)
            self.s.audio_play_until=0
        elif self.playing and time.monotonic()<self.s.audio_play_until:
            await self.s.send('local.followup.cancel',{'id':self.response_id})
            self.s.audio_play_until=0
        self.playing=False

    def arm(self):
        self.armed=True;self.attempts=0
        self.last=max(time.monotonic(),self.s.audio_play_until)
        self.s.engine.followup_owners[self.s.character]=self.s.id

    def quiet(self):
        now=time.monotonic()
        for s in self.s.engine.connected_sessions().values():
            f=s.followup
            if f.typing or s.recording or s.continuous.active or now<f.voice_until:return False
            if s.turn_task or not s.queue.empty() or (s.transcription_task and not s.transcription_task.done()):return False
            if s is not self.s and f.task and not f.task.done():return False
            if now<s.audio_play_until:return False
        return True

    def eligible(self):
        cfg=self.s.engine.settings.values
        idle=self.s.engine.system_idle()
        return (cfg['followup_enabled'] and self.armed and not self.s.closed and not self.s.ws.closed
                and idle is not None and idle>=cfg['followup_delay_seconds']
                and self.s.engine.followup_owners.get(self.s.character)==self.s.id
                and self.attempts<cfg['followup_max_attempts'] and not (self.task and not self.task.done())
                and time.monotonic()-self.last>=cfg['followup_delay_seconds'] and self.quiet())

    def guard(self,epoch):
        idle=self.s.engine.system_idle()
        if self.s.closed or self.epoch!=epoch or not self.s.engine.settings.values['followup_enabled'] or self.typing or self.s.recording or self.s.continuous.active or idle is None or idle<self.s.engine.settings.values['followup_delay_seconds']:
            raise asyncio.CancelledError()

    async def tick(self):
        if not self.s.engine.settings.values['followup_enabled']:
            self.armed=False;await self.stop();return
        idle=self.s.engine.system_idle()
        if (self.task and not self.task.done() or self.playing and time.monotonic()<self.s.audio_play_until) and (idle is None or idle<self.s.engine.settings.values['followup_delay_seconds']):
            await self.activity('system');return
        if self.eligible():
            self.attempts+=1;epoch=self.epoch
            async def run():
                try:await self.s.run_turn('',proactive=True,activity_epoch=epoch)
                finally:self.last=max(time.monotonic(),self.s.audio_play_until)
            self.task=asyncio.create_task(run())

    async def loop(self):
        while True:
            await asyncio.sleep(.25)
            try:await self.tick()
            except asyncio.CancelledError:raise
            except Exception:
                self.armed=False
                await self.s.engine.emit('followup_warning',session=self.s.id,text='主动接话已暂停，等待下一轮用户对话。')

    async def close(self):
        self.armed=False;self.loop_task.cancel()
        await asyncio.gather(self.loop_task,return_exceptions=True)
        await self.stop()

    def status(self):
        return {'armed':self.armed,'attempts':self.attempts,'typing':self.typing,'running':bool(self.task and not self.task.done())}
