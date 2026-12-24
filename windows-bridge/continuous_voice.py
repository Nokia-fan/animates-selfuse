"""Bounded local energy VAD. Requires the original app's explicit continuous switch."""
from collections import deque
import time
import asyncio


class ContinuousVoice:
    def __init__(self,session):
        self.session=session;self.enabled=False;self.muted=False
        self.fmt=None;self.pending=bytearray();self.preroll=deque(maxlen=15)
        self.active=False;self.hot=0;self.quiet=0;self.frames=0;self.noise=3.0

    def clear(self):
        self.pending.clear();self.preroll.clear()
        self.active=False;self.hot=0;self.quiet=0;self.frames=0

    async def configure(self,mode):
        if hasattr(self.session,'note_activity'):await self.session.note_activity('voice')
        enabled=mode!='stop';muted=mode=='mute'
        if (enabled,muted)==(self.enabled,self.muted):return
        self.enabled,self.muted=enabled,muted
        if hasattr(self.session,'take_stt_warm'):
            if not enabled or muted:self.session.take_stt_warm()
            else:self.session.warm_stt()
        self.clear();self.fmt=None
        s=self.session;s.recording=False;s.audio.clear()
        if mode=='stop' and s.transcription_task:
            s.transcription_task.cancel();await asyncio.gather(s.transcription_task,return_exceptions=True)
            s.transcription_task=None
        if s.live_stt:await s.live_stt.close();s.live_stt=None
        pending=s.transcription_task and not s.transcription_task.done()
        if pending:s.speech_status.update(continuous=enabled,muted=muted)
        else:s.speech_status={'stage':'muted' if muted else 'continuous_idle' if enabled else 'idle','transcript':'','continuous':enabled,'muted':muted}
        await s.send('user-stopped-speaking',{})
        await s.send('local.activity',{'state':'thinking' if pending else 'idle'})

    async def feed(self,frame):
        from bridge_engine import audio_summary
        s=self.session;cfg=s.engine.settings.values
        if self.muted or not cfg['stt_enabled']:return
        fmt=(frame['sample_rate'],frame['channels'])
        if self.fmt!=fmt:
            if self.active:await self.configure('stop');await self.configure('start')
            self.clear();self.fmt=fmt
        # Do not feed the character's loudspeaker reply back to the recognizer.
        # The original AEC is retained, but duplex/barge-in needs separate acceptance.
        followup=getattr(s,'followup',None)
        busy=(getattr(s,'turn_task',None) is not None and not s.turn_task.done()) or (getattr(s,'queue',None) is not None and not s.queue.empty())
        if (time.monotonic()<s.audio_play_until or busy) and not (followup and followup.playing):
            self.clear();return
        self.pending.extend(frame['pcm']);size=fmt[0]*fmt[1]*2//50
        while len(self.pending)>=size:
            pcm=bytes(self.pending[:size]);del self.pending[:size]
            level=audio_summary(pcm,*fmt)
            threshold=max(cfg['vad_min_rms'],self.noise*cfg['vad_noise_ratio'])
            speech=level['rms']>=threshold
            if speech and hasattr(s,'note_activity'):await s.note_activity('vad')
            if not self.active:
                if not speech:self.noise=.98*self.noise+.02*level['rms']
                self.hot=self.hot+1 if speech else 0;self.preroll.append(pcm)
                s.speech_status.update(input_rms=level['rms'],input_peak=level['peak'],continuous=True)
                if s.speech_status.get('stage')=='continuous_idle':s.speech_status.update(rms=level['rms'],peak=level['peak'])
                if self.hot<cfg['vad_start_ms']//20:continue
                if s.transcription_task and not s.transcription_task.done():continue
                await s.ptt(True);self.active=True;self.frames=0;self.quiet=0
                await s.send('user-started-speaking',{})
                for first in self.preroll:s.media({'kind':'audio','pcm':first,'sample_rate':fmt[0],'channels':fmt[1]})
                self.preroll.clear()
            else:
                s.media({'kind':'audio','pcm':pcm,'sample_rate':fmt[0],'channels':fmt[1]})
            self.frames+=1;self.quiet=0 if speech else self.quiet+1
            if self.quiet>=cfg['vad_end_ms']//20 or self.frames>=750:
                self.active=False;self.hot=0;self.quiet=0;self.preroll.clear()
                await s.ptt(False);await s.send('user-stopped-speaking',{})
