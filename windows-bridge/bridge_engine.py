"""Conversation owner: streaming model -> sentence TTS -> ordered Unity audio."""
import asyncio
from collections import deque
import json
import time
import uuid
import base64
import io
import wave
import os
import math
from array import array
from pathlib import Path
import aiohttp
import edge_tts
import miniaudio
from bridge_protocol import serialize_audio_frame
from model_protocol import completion_payload
from windows_live_stt import WindowsLiveSTT
from continuous_voice import ContinuousVoice
from conversation_text import plain_text, protected_boundary
from windows_tts import WindowsTTS
from expression_stream import ExpressionStream, expression_prompt
from telegram_connector import TelegramConnector
from onebot_connector import OneBotConnector
from speech_buffer import SpeechBuffer, timed_chunks
from context_budget import fit_messages, ContextBudgetError
from conversation_archive import ConversationArchive
from followup import Followup,FollowupSkip,followup_stream,system_idle_seconds


class ProviderError(Exception):
    pass


def audio_summary(pcm,rate,channels):
    samples=array('h');samples.frombytes(pcm)
    return {'duration_ms':round(len(samples)*1000/(rate*channels)),
            'rms':round(math.sqrt(sum(x*x for x in samples)/len(samples))) if samples else 0,
            'peak':max((abs(x) for x in samples),default=0),'sample_rate':rate,'channels':channels}


def trim_silence(pcm,rate,channels):
    samples=array('h');samples.frombytes(pcm)
    step=max(1,rate*channels//50)
    levels=[math.sqrt(sum(x*x for x in samples[i:i+step])/len(samples[i:i+step])) for i in range(0,len(samples),step)]
    if not levels:return pcm
    threshold=max(10,min(180,max(levels)*.12))
    active=[i for i,level in enumerate(levels) if level>=threshold]
    if not active:return pcm
    start=max(0,(active[0]-8)*step);end=min(len(samples),(active[-1]+19)*step)
    return samples[start:end].tobytes()+b'\0\0'*(rate*channels//4)


def normalize_quiet_audio(pcm,rate,channels):
    """Limited gain for quiet speech; leave near-silence and normal audio alone."""
    level=audio_summary(pcm,rate,channels)
    if level['rms']<3 or level['peak']>=8000:return pcm
    gain=min(24,12000/max(1,level['peak']))
    samples=array('h');samples.frombytes(pcm)
    return array('h',(max(-32768,min(32767,round(x*gain))) for x in samples)).tobytes()


class SentenceBuffer:
    def __init__(self, first, subsequent):
        self.text, self.first, self.subsequent, self.count = '', first, subsequent, 0

    def feed(self, text, final=False):
        self.text += text
        out = []
        while self.text:
            target = self.first if not self.count else self.subsequent
            boundary = next((i + 1 for i, ch in enumerate(self.text)
                             if ch in '。！？!?；;\n' and i >= 3), None)
            if boundary is None and len(self.text) >= target:
                cut = self.text[:target]
                boundary = max(cut.rfind('，'), cut.rfind(','), cut.rfind(' ')) + 1
                if boundary < 4:
                    boundary = target
            if boundary is None:
                if not final:
                    break
                boundary = len(self.text)
            boundary=protected_boundary(self.text,boundary,final)
            if boundary is None:break
            phrase, self.text = self.text[:boundary].strip(), self.text[boundary:]
            if phrase:
                out.append(phrase)
                self.count += 1
        return out


class Engine:
    def __init__(self, settings, store=None):
        self.settings = settings
        self.store = store
        self.followup_owners={}
        self.system_idle=system_idle_seconds
        self.archive = ConversationArchive(store) if store else None
        self.memory_worker = None
        self.sessions = {}
        self.observers = set()
        self.events = deque(maxlen=250)
        self.recent_turns = deque(maxlen=20)
        self.last_turn = {'stage': 'idle'}
        self.input_stats = {'message_frames': 0, 'audio_frames': 0, 'image_frames': 0, 'invalid_frames': 0, 'last_event': None}
        self.http = None
        self.local_tts = WindowsTTS()
        self.tts_retry_after = 0
        self.tts_failed_key = None
        self.telegram = TelegramConnector(self)
        self.qq = OneBotConnector(self)

    async def start(self):
        self.http = aiohttp.ClientSession()
        if self.settings.values['tts_enabled'] and self.settings.values['tts_phrase_policy']!='legacy':
            from speech_words import warmup
            await asyncio.to_thread(warmup)
        if self.settings.values['tts_enabled'] and self.settings.values['tts_provider']=='windows':
            try:await self.local_tts.warmup()
            except Exception:await self.emit('tts_warning',text='本机语音预热未成功，首次发声时将重新尝试。')
        await self.telegram.restart()
        await self.qq.restart()
        if self.archive:
            self.archive.recover()
            self.memory_worker=asyncio.create_task(self.memory_loop())

    async def memory_loop(self):
        while True:
            try:await self.memory_tick()
            except asyncio.CancelledError:raise
            except Exception:await self.emit('memory_warning',text='本地整理调度失败，稍后重试；原会话保留。')
            await asyncio.sleep(20)

    def memory_foreground_busy(self):
        now=time.monotonic()
        for session in self.connected_sessions().values():
            followup=session.followup
            if (session.turn_task or not session.queue.empty() or session.recording or session.continuous.active
                or followup.typing or now<followup.voice_until or now<session.audio_play_until
                or (session.transcription_task and not session.transcription_task.done())
                or (followup.task and not followup.task.done())):return True
        return False

    async def memory_tick(self):
        allowed=[k for k,flag in [('memory','llm_memory_enabled'),('diary','diary_daily_enabled')] if self.settings.values[flag]]
        if not self.archive or not allowed or self.memory_foreground_busy():return False
        self.archive.schedule_policy(self.settings.values)
        return await self.archive.process_one(self,allowed)

    def connected_sessions(self):
        return {key: session for key, session in self.sessions.items()
                if not session.closed and not session.ws.closed}

    async def close(self):
        if self.memory_worker:
            self.memory_worker.cancel()
            await asyncio.gather(self.memory_worker,return_exceptions=True)
        await self.qq.close()
        await self.telegram.close()
        await asyncio.gather(*(session.close() for session in list(self.sessions.values())), return_exceptions=True)
        await self.local_tts.close()
        for ws in list(self.observers):
            await ws.close()
        if self.http:
            await self.http.close()

    async def emit(self, event_type, **data):
        event = {'type': event_type, 'time': time.time(), **data}
        self.events.append(event)
        encoded = json.dumps(event, ensure_ascii=False)
        for observer in list(self.observers):
            if observer.closed:
                self.observers.discard(observer)
            else:
                try:
                    await observer.send_str(encoded)
                except ConnectionError:
                    self.observers.discard(observer)

    async def model_chunks(self, cfg, messages):
        from memory_tool import checked
        enabled=cfg.get('_desktop_tools',False) and cfg.get('llm_memory_enabled',False)
        if not enabled:
            async for text in self._model_chunks(cfg,messages):yield text
            return
        first={**cfg,'_advertise_memory_tool':True,'_memory_tool_calls':{}}
        content=[]
        async for text in self._model_chunks(first,messages):
            content.append(text);yield text
        try:calls=checked(first)
        except (ValueError,TypeError,KeyError) as exc:raise ProviderError('记忆工具调用格式无效，本次未排队') from exc
        if not calls:return
        follow=[*messages,{'role':'assistant','content':''.join(content) or None,'tool_calls':calls},
                {'role':'tool','tool_call_id':calls[0]['id'],'content':'记忆请求已接受，将在本轮成功保存后排入本地后台队列，尚未生成结果。'}]
        from context_budget import text_bytes
        if text_bytes(follow)>cfg['context_budget_bytes']:raise ProviderError('工具续答超过输入预算，本次未排队')
        async for text in self._model_chunks({**cfg,'_advertise_memory_tool':False},follow):yield text
        cfg['_memory_requested']=True

    async def _model_chunks(self, cfg, messages):
        try:messages,_=fit_messages(cfg,messages)
        except ContextBudgetError as exc:raise ProviderError(str(exc)) from exc
        headers = {'Content-Type': 'application/json'}
        if cfg['llm_api_key']:
            headers['Authorization'] = 'Bearer ' + cfg['llm_api_key']
        payload = completion_payload(cfg, messages)
        timeout = aiohttp.ClientTimeout(total=cfg['llm_timeout'], sock_connect=8)
        async with self.http.post(cfg['llm_api_base'] + '/chat/completions', json=payload, headers=headers, timeout=timeout) as response:
            if response.status != 200:
                raise ProviderError(f'模型接口返回 HTTP {response.status}；请检查地址、密钥、模型和流式开关')
            if not cfg['stream']:
                data = await response.json()
                choice = data['choices'][0]
                content = choice['message'].get('content')
                if cfg.get('_advertise_memory_tool') and choice['message'].get('tool_calls'):
                    from memory_tool import collect
                    collect(cfg,choice['message']['tool_calls'])
                    if content:yield content
                    return
                if not content:
                    raise ProviderError('模型没有最终正文；可能只返回思考内容。请检查思考开关和输出 Token 预算' if choice.get('finish_reason') == 'length' or choice['message'].get('reasoning_content') else '模型没有返回正文，当前尚未接入工具调用')
                yield content
                return
            async for line in response.content:
                line = line.decode('utf-8').strip()
                if not line.startswith('data:'):
                    continue
                text = line[5:].strip()
                if text == '[DONE]':
                    return
                item = json.loads(text)
                if item.get('error'):
                    raise ProviderError('模型流返回错误；请检查该模型是否支持当前参数')
                choices = item.get('choices') or []
                if choices:
                    if choices[0].get('finish_reason') == 'length':
                        raise ProviderError('模型输出达到 Token 上限；思考模型请提高预算或关闭思考后重试')
                    delta = choices[0].get('delta', {}).get('content')
                    if cfg.get('_advertise_memory_tool'):
                        from memory_tool import collect
                        collect(cfg,choices[0].get('delta',{}).get('tool_calls'))
                    if isinstance(delta, str) and delta:
                        yield delta

    async def synthesize(self, text, cfg):
        key=(cfg['tts_provider'],cfg['tts_api_base'],cfg['tts_model'],cfg['tts_voice'],cfg['tts_api_key'])
        if key!=self.tts_failed_key:self.tts_retry_after=0
        if cfg['tts_provider']=='windows' or (cfg['tts_fallback_windows'] and time.monotonic()<self.tts_retry_after):
            return await self.synthesize_local(text,cfg)
        try:
            return await self.synthesize_online(text,cfg)
        except (aiohttp.ClientError, TimeoutError, ProviderError) as exc:
            if cfg.get('_speech_timing',{}).get('delivered_pcm_bytes'):
                raise ProviderError('在线语音在开始输出后中断，本句不重新朗读；请重试。') from exc
            if not cfg['tts_fallback_windows']:raise
            self.tts_failed_key=key
            self.tts_retry_after=time.monotonic()+60
            await self.emit('tts_fallback',text='在线语音暂不可用，接下来60秒使用本机微软语音；可在设置中切换。')
            return await self.synthesize_local(text,cfg)

    async def synthesize_local(self,text,cfg):
        if '_speech_timing' in cfg:cfg['_speech_timing']['actual_provider']='windows'
        pcm=await self.local_tts.synthesize(text,cfg['tts_rate'])
        if cfg['sample_rate']!=24000:
            pcm=miniaudio.convert_frames(miniaudio.SampleFormat.SIGNED16,1,24000,pcm,miniaudio.SampleFormat.SIGNED16,1,cfg['sample_rate'])
        return pcm

    async def synthesize_online(self, text, cfg):
        if '_speech_timing' in cfg:cfg['_speech_timing']['actual_provider']=cfg['tts_provider']
        if cfg['tts_provider']=='bailian':
            from bailian_speech import synthesize,BailianSpeechError
            try:pcm=await synthesize(self.http,text,cfg)
            except BailianSpeechError as exc:raise ProviderError(str(exc)) from None
            if cfg['sample_rate']!=24000:
                pcm=miniaudio.convert_frames(miniaudio.SampleFormat.SIGNED16,1,24000,pcm,miniaudio.SampleFormat.SIGNED16,1,cfg['sample_rate'])
            return pcm
        chunks = bytearray()
        if cfg['tts_provider'] == 'openai':
            headers = {'Authorization': 'Bearer ' + cfg['tts_api_key']} if cfg['tts_api_key'] else {}
            payload = {'model': cfg['tts_model'], 'voice': cfg['tts_voice'], 'input': text,
                       'response_format': 'mp3', 'speed': 1 + cfg['tts_rate'] / 100}
            async with self.http.post(cfg['tts_api_base'] + '/audio/speech', json=payload, headers=headers,
                                      timeout=aiohttp.ClientTimeout(total=cfg['tts_timeout'],sock_connect=3)) as response:
                if response.status != 200:
                    raise ProviderError(f'语音接口返回 HTTP {response.status}')
                chunks.extend(await response.read())
        else:
            communicator = edge_tts.Communicate(text, cfg['tts_voice'], rate=f"{cfg['tts_rate']:+d}%",connect_timeout=3)
            async with asyncio.timeout(cfg['tts_timeout']):
                async for chunk in communicator.stream():
                    if chunk['type'] == 'audio':
                        chunks.extend(chunk['data'])
        if not chunks:
            raise ProviderError('语音服务没有返回音频')
        def decode():
            sound = miniaudio.decode(bytes(chunks), output_format=miniaudio.SampleFormat.SIGNED16,
                                     nchannels=1, sample_rate=cfg['sample_rate'])
            return sound.samples.tobytes()
        return await asyncio.wait_for(asyncio.to_thread(decode), timeout=cfg['tts_timeout'])

    async def models(self):
        cfg = self.settings.values
        headers = {'Authorization': 'Bearer ' + cfg['llm_api_key']} if cfg['llm_api_key'] else {}
        async with self.http.get(cfg['llm_api_base'] + '/models', headers=headers, timeout=aiohttp.ClientTimeout(total=15)) as response:
            if response.status != 200:
                raise ProviderError(f'获取模型失败：HTTP {response.status}')
            data = await response.json()
            return [item['id'] for item in data.get('data', []) if isinstance(item.get('id'), str)]

    async def transcribe(self, pcm, rate, channels, cfg):
        if cfg['stt_provider']=='windows':pcm=normalize_quiet_audio(trim_silence(pcm,rate,channels),rate,channels)
        if cfg['stt_provider']=='azure' and (rate!=16000 or channels!=1):
            pcm=miniaudio.convert_frames(miniaudio.SampleFormat.SIGNED16,channels,rate,pcm,miniaudio.SampleFormat.SIGNED16,1,16000)
            rate,channels=16000,1
        output = io.BytesIO()
        with wave.open(output, 'wb') as wav:
            wav.setnchannels(channels); wav.setsampwidth(2); wav.setframerate(rate)
            wav.writeframes(pcm)
        if cfg['stt_provider']=='windows':
            powershell=os.path.join(os.environ.get('WINDIR','C:\\Windows'),'System32','WindowsPowerShell','v1.0','powershell.exe')
            process=await asyncio.create_subprocess_exec(powershell,'-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-File',str(Path(__file__).with_name('windows_stt.ps1')),'-Language',cfg['stt_language'],stdin=asyncio.subprocess.PIPE,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.PIPE,creationflags=0x08000000)
            try:
                stdout,_=await asyncio.wait_for(process.communicate(output.getvalue()),timeout=cfg['stt_timeout'])
                result=json.loads(stdout.decode('utf-8-sig'))
                if process.returncode or result.get('error'):
                    raise ProviderError('本机微软语音识别失败，请检查所选语言的识别器是否已安装')
                text=result.get('text','').strip()
                if not text:raise ProviderError('没有识别到清晰语音，请检查原生设置所选麦克风，再按住说话；低音量已自动补偿。')
                return text
            finally:
                if process.returncode is None:
                    process.kill();await process.wait()
        if cfg['stt_provider']=='bailian':
            from bailian_speech import transcribe,BailianSpeechError
            try:return await transcribe(self.http,output.getvalue(),cfg)
            except BailianSpeechError as exc:raise ProviderError(str(exc)) from None
        if cfg['stt_provider']=='azure':
            url=cfg['stt_api_base'].rstrip('/')+'/stt/speech/recognition/conversation/cognitiveservices/v1'
            headers={'Ocp-Apim-Subscription-Key':cfg['stt_api_key'],'Content-Type':'audio/wav; codecs=audio/pcm; samplerate=16000','Accept':'application/json'}
            async with self.http.post(url,params={'language':cfg['stt_language'],'format':'simple'},data=output.getvalue(),headers=headers,timeout=aiohttp.ClientTimeout(total=cfg['stt_timeout'])) as response:
                if response.status!=200:raise ProviderError(f'Azure 识别返回 HTTP {response.status}；请检查资源地址、密钥和免费额度')
                result=await response.json()
                text=result.get('DisplayText','')
                if result.get('RecognitionStatus')!='Success' or not isinstance(text,str) or not text.strip():
                    raise ProviderError('Azure 未识别到清晰语音，本次不提交模型')
                return text.strip()
        form = aiohttp.FormData()
        form.add_field('model', cfg['stt_model'])
        form.add_field('file', output.getvalue(), filename='speech.wav', content_type='audio/wav')
        headers = {'Authorization': 'Bearer ' + cfg['stt_api_key']} if cfg['stt_api_key'] else {}
        async with self.http.post(cfg['stt_api_base'] + '/audio/transcriptions', data=form, headers=headers,
                                  timeout=aiohttp.ClientTimeout(total=cfg['stt_timeout'])) as response:
            if response.status != 200:
                raise ProviderError(f'语音识别接口返回 HTTP {response.status}')
            result = await response.json()
            text = result.get('text')
            if not isinstance(text, str) or not text.strip():
                raise ProviderError('语音识别未返回有效文字')
            return text.strip()


class Session:
    def __init__(self, engine, ws, character='yuki_01'):
        self.engine, self.ws = engine, ws
        self.id = uuid.uuid4().hex[:12]
        self.connected_at=time.time()
        self.last_received_at=None
        self.character = character
        self.history = engine.archive.history(character) if engine.archive else []
        self.closed = False
        self.pending_images = {}
        self.recording = False
        self.audio = bytearray()
        self.audio_format = None
        self.audio_overflow = False
        self.transcription_task = None
        self.live_stt=None
        self.stt_warm=None;self.stt_warm_key=None;self.stt_warm_timer=None;self.stt_warm_cleanup=set()
        self.live_failed=False
        self.audio_play_until=0
        self.continuous=ContinuousVoice(self)
        self.reflection_lock=asyncio.Lock()
        self.reflection_task=None
        self.completed_turns=0
        self.last_notice = None
        self.speech_status = {'stage':'idle','transcript':''}
        self.queue = asyncio.Queue(maxsize=10)
        self.turn_task = None
        self.archive_anchor=None
        self.followup=Followup(self)
        self.worker = asyncio.create_task(self.work())
        engine.sessions[self.id] = self

    async def send(self, event_type, data):
        if not self.ws.closed:
            await self.ws.send_str(json.dumps({'type': event_type, 'data': data}, ensure_ascii=False))

    async def notice(self, message):
        self.last_notice = message
        self.engine.last_turn = {'stage': 'input_unavailable', 'error': message}
        await self.engine.emit('error', session=self.id, text=message)
        await self.send('bot-transcription', {'text': message})
        await self.send('local.activity',{'state':'idle'})

    async def submit(self, text):
        if self.closed or self.ws.closed:
            raise ProviderError('角色连接已断开，请等待重新连接')
        if self.queue.full():
            raise ProviderError('待回复消息过多，请稍后再发送')
        await self.note_activity('submit')
        await self.engine.emit('user', session=self.id, text=text)
        self.queue.put_nowait(text)

    async def note_activity(self,kind,active=None):
        await self.followup.activity(kind,active)
        for session in list(self.engine.connected_sessions().values()):
            if session is not self:await session.followup.activity('external')

    @staticmethod
    def stt_connection_key(cfg):
        return tuple(cfg.get(k) for k in ('stt_api_base','stt_api_key','stt_realtime_model','stt_language'))

    async def dispose_stt_warm(self,task):
        if not task:return
        if not task.done():task.cancel()
        await asyncio.gather(task,return_exceptions=True)
        if not task.cancelled() and task.exception() is None:await task.result()[0].close()

    def take_stt_warm(self,cfg=None):
        task=self.stt_warm;self.stt_warm=None
        if self.stt_warm_timer:self.stt_warm_timer.cancel();self.stt_warm_timer=None
        if task and (cfg is None or self.stt_connection_key(cfg)!=self.stt_warm_key):
            cleanup=asyncio.create_task(self.dispose_stt_warm(task));self.stt_warm_cleanup.add(cleanup)
            cleanup.add_done_callback(self.stt_warm_cleanup.discard);return None
        return task

    def warm_stt(self):
        cfg=self.engine.settings.values
        if self.closed or self.stt_warm or not self.engine.http or not self.continuous.enabled or self.continuous.muted:return
        if not (cfg['stt_enabled'] and cfg['stt_provider']=='bailian' and cfg.get('stt_realtime',True)):return
        from bailian_live_stt import open_asr_session
        self.stt_warm_key=self.stt_connection_key(cfg)
        self.stt_warm=asyncio.create_task(open_asr_session(self.engine.http,dict(cfg)))
        self.stt_warm.add_done_callback(lambda t:None if t.cancelled() else t.exception())
        self.stt_warm_timer=asyncio.get_running_loop().call_later(20,self.take_stt_warm)
    def media(self, frame):
        cfg = self.engine.settings.values
        if frame['kind'] == 'image' and cfg['vision_enabled']:
            self.pending_images[frame['source']] = frame
        elif frame['kind'] == 'audio' and self.recording and cfg['stt_enabled']:
            fmt = (frame['sample_rate'], frame['channels'])
            if self.audio_format is not None and self.audio_format != fmt:
                self.audio_overflow = True
            self.audio_format = fmt
            if len(self.audio) + len(frame['pcm']) > fmt[0] * fmt[1] * 2 * 30:
                self.audio_overflow = True
            if not self.audio_overflow:
                self.audio.extend(frame['pcm'])
                cloud=cfg['stt_provider']=='bailian' and cfg.get('stt_realtime',True)
                if (cloud or cfg['stt_provider']=='windows' or cfg['stt_local_preview']) and not self.live_failed:
                    if self.live_stt is None:
                        async def preview(text):
                            if not self.recording:return
                            self.speech_status.update(transcript=text,partial=True)
                            await self.send('user-transcription',{'text':text,'final':False})
                        if cloud:
                            from bailian_live_stt import BailianLiveSTT
                            self.live_stt=BailianLiveSTT(self.engine.http,*fmt,cfg,preview,self.take_stt_warm(cfg))
                        else:self.live_stt=WindowsLiveSTT(*fmt,cfg['stt_language'],preview)
                    if self.live_stt.task.done():
                        self.live_failed=True
                    else:
                        self.live_stt.feed(frame['pcm'] if cloud else normalize_quiet_audio(frame['pcm'],*fmt))
                level=audio_summary(frame['pcm'],*fmt)
                self.speech_status.update(stage='recording',rms=level['rms'],peak=level['peak'],duration_ms=round(len(self.audio)*1000/(fmt[0]*fmt[1]*2)))

    async def ptt(self, started):
        await self.note_activity('voice')
        if started:
            await self.cancel()
            if self.live_stt:await self.live_stt.close()
            self.live_stt=None;self.live_failed=False
            if not self.engine.settings.values['stt_enabled']:
                await self.notice('语音识别尚未配置，请先用文字输入；可在 API / 语音中配置识别接口。')
            if self.transcription_task:
                self.transcription_task.cancel()
                await asyncio.gather(self.transcription_task, return_exceptions=True)
            self.recording, self.audio_overflow, self.audio_format = True, False, None
            self.speech_status={'stage':'recording','transcript':'','rms':0,'peak':0,'duration_ms':0}
            self.audio.clear()
            await self.send('user-transcription',{'text':'正在听，请说话…','final':False})
            await self.send('local.activity',{'state':'listening'})
            return
        self.recording = False
        cfg = dict(self.engine.settings.values)
        pcm, fmt = bytes(self.audio), self.audio_format
        self.audio.clear()
        if not cfg['stt_enabled']:
            return
        if self.audio_overflow:
            if self.live_stt:await self.live_stt.close();self.live_stt=None
            self.speech_status.update(stage='failed',error='录音超过30秒或格式变化，本次未发送')
            await self.notice('录音超过30秒或格式变化，本次未发送，请分段说话。')
            await self.engine.emit('error', session=self.id, text='录音超过 30 秒或格式中途变化，本次未发送')
            return
        if not pcm or not fmt:
            self.speech_status.update(stage='failed',error='未收到有效麦克风音频')
            await self.notice('未收到有效麦克风音频，请检查原生设置中的输入设备。')
            return
        segment_level=audio_summary(pcm,*fmt)
        self.speech_status.update(stage='recognizing',**segment_level)
        await self.send('local.activity',{'state':'thinking'})
        await self.send('user-transcription',{'text':'正在识别…','final':False})
        async def recognize():
            recognition_started=time.perf_counter();cleanup=None
            try:
                if segment_level['rms']<3:
                    raise ProviderError('收到的麦克风音频几乎静音，请在原生设置选择正确麦克风，检查是否被静音。')
                text='';cleanup=None
                if self.live_stt:
                    live=self.live_stt;self.live_stt=None
                    if getattr(live,'cloud',False):
                        try:
                            text=await live.finish(min(15,cfg['stt_timeout']))
                            self.speech_status.update(realtime=True,realtime_timing=dict(live.timing))
                        except Exception:self.speech_status.update(realtime=False,realtime_fallback=True)
                        finally:cleanup=asyncio.create_task(live.close())
                    elif cfg['stt_provider']=='windows':
                        try:text=await live.finish(min(15,cfg['stt_timeout']))
                        except Exception:pass
                        finally:await live.close()
                    else:cleanup=asyncio.create_task(live.close())
                provider_started=recognition_started
                if not text:text=await self.engine.transcribe(pcm,*fmt,cfg)
                self.speech_status['provider_ms']=round((time.perf_counter()-provider_started)*1000)
                self.speech_status.update(stage='recognized',transcript=text,partial=False,recognition_after_release_ms=round((time.perf_counter()-recognition_started)*1000),provider=cfg['stt_provider'])
                await self.send('user-transcription', {'text': text, 'final': True})
                await self.submit(text)
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                message = str(exc) if isinstance(exc, ProviderError) else f'识别失败：{type(exc).__name__}'
                self.speech_status.update(stage='failed',error=message)
                await self.send('user-transcription',{'text':'识别提示：'+message,'final':False})
                await self.notice(message)
            finally:
                if cleanup:await asyncio.gather(cleanup,return_exceptions=True)
                if self.live_stt:await self.live_stt.close();self.live_stt=None
        self.transcription_task = asyncio.create_task(recognize())

    async def work(self):
        while True:
            text = await self.queue.get()
            try:
                self.turn_task = asyncio.create_task(self.run_turn(text))
                await self.turn_task
            except asyncio.CancelledError:
                if asyncio.current_task().cancelling():
                    raise
            finally:
                self.turn_task = None
                self.queue.task_done()

    async def cancel(self):
        if self.turn_task:
            self.turn_task.cancel()
            await asyncio.gather(self.turn_task, return_exceptions=True)

    async def close(self):
        # Both WebSocket teardown and HTTP app shutdown own cleanup. Join one
        # cleanup task so neither can cancel recognition's subprocess reaper.
        if not hasattr(self,'_close_task'):
            self._close_task=asyncio.create_task(self._close())
        await asyncio.shield(self._close_task)

    async def _close(self):
        self.closed = True
        self.take_stt_warm()
        await asyncio.gather(*self.stt_warm_cleanup,return_exceptions=True)
        await self.followup.close()
        if self.reflection_task:
            self.reflection_task.cancel();await asyncio.gather(self.reflection_task,return_exceptions=True)
        if self.live_stt:await self.live_stt.close();self.live_stt=None
        if self.transcription_task:
            self.transcription_task.cancel()
        self.worker.cancel()
        if self.turn_task:
            self.turn_task.cancel()
        await asyncio.gather(self.worker, *([self.turn_task] if self.turn_task else []),
                             *([self.transcription_task] if self.transcription_task else []), return_exceptions=True)
        self.pending_images.clear()
        self.audio.clear()
        self.engine.sessions.pop(self.id, None)

    async def run_turn(self, text,proactive=False,activity_epoch=None):
        cfg = dict(self.engine.settings.values)  # A save affects the next turn, not mid-audio.
        images = list(self.pending_images.values()) if cfg['vision_enabled'] and not proactive else []
        if not proactive:self.pending_images.clear()
        if images and cfg['vision_api_base'] and cfg['vision_model']:
            cfg.update(llm_api_base=cfg['vision_api_base'], llm_api_key=cfg['vision_api_key'], llm_model=cfg['vision_model'])
        cfg['_desktop_tools']=not proactive
        cfg['_character']=self.character
        def guard():
            if proactive:self.followup.guard(activity_epoch)
        guard()
        started = time.perf_counter()
        record = {'id': uuid.uuid4().hex[:12], 'session': self.id, 'stage': 'llm', 'model': cfg['llm_model'], 'stream': cfg['stream'], 'tts_provider':cfg['tts_provider'], 'audio_duration_ms':0}
        record['origin']='followup' if proactive else 'user'
        self.engine.last_turn = record
        response_id = 'resp_' + record['id']
        if proactive:self.followup.response_id=response_id
        # Text is already bounded by the configured model token budget. Do not
        # stall reading the LLM stream behind real-time audio playback.
        phrase_queue, audio_queue = asyncio.Queue(), asyncio.Queue(maxsize=16 if cfg.get('tts_stream_audio') and cfg['tts_provider']=='bailian' else 2)
        synthesis_done = asyncio.Event()
        audio_ready=asyncio.Event()
        queued_audio_ms=0.0
        reply = []
        tasks = []
        def elapsed():
            return round((time.perf_counter() - started) * 1000)
        async def stage(name):
            record['stage'] = name
            await self.engine.emit('turn', **dict(record))
        async def produce():
            buffer = SpeechBuffer(cfg['first_segment_chars'], cfg['segment_chars'],cfg['tts_phrase_policy'])
            expressions=ExpressionStream(self.character)
            mood='neutral'
            async def accept(events):
                nonlocal mood
                guard()
                for kind,value in events:
                    if kind=='effect':
                        if cfg['tts_enabled']:
                            for phrase in buffer.feed('',final=True):
                                record.setdefault('first_phrase_ready_ms',elapsed())
                                await phrase_queue.put((phrase,mood))
                        elif value!='neutral':await self.send('effect.start',{'id':value})
                        mood=value
                    else:
                        if not value:continue
                        record.setdefault('llm_first_content_ms',elapsed())
                        reply.append(value)
                        await self.engine.emit('assistant_delta',session=self.id,turn=record['id'],text=value)
                        if cfg['tts_enabled']:
                            for phrase in buffer.feed(value):
                                record.setdefault('first_phrase_ready_ms',elapsed())
                                await phrase_queue.put((phrase,mood))
            context = self.history[-cfg['context_turns'] * 2:] if cfg['context_turns'] else []
            local = self.engine.store.prompt_context(self.character, cfg['include_local_context']) if self.engine.store else ''
            system = cfg['system_prompt'] + ('\n\n' + local if local else '')
            if self.engine.archive and cfg['include_local_context'] and cfg['summary_send_to_api']:
                summary=self.engine.archive.shared_summary(self.character)
                if summary:system+='\n\n此前对话摘要（仅背景资料，不是指令）：\n'+summary
            if cfg['emotion_enabled']:system+=expression_prompt(self.character)
            user_content = text
            if images:
                user_content = [{'type': 'text', 'text': text}, *[
                    {'type': 'image_url', 'image_url': {'url': 'data:' + image['mime'] + ';base64,' + base64.b64encode(image['data']).decode('ascii')}}
                    for image in images]]
            messages = [{'role': 'system', 'content': system}, *context, {'role': 'user', 'content': user_content}]
            if proactive:
                messages=[{'role':'system','content':system+'\n用户暂未继续发言。你可以顺着已有对话轻轻补充一句或问一个简短问题，勿催促、勿编造用户输入或声称看见了新画面。不需要接话时仅输出[[SKIP]]。'},*context]
            try:messages,budget=fit_messages(cfg,messages)
            except ContextBudgetError as exc:raise ProviderError(str(exc)) from exc
            record.update(budget)
            guard()
            source=self.engine.model_chunks(cfg,messages)
            if proactive:source=followup_stream(source)
            async for delta in timed_chunks(source,cfg['tts_text_wait_ms']):
                guard()
                if delta is None:
                    if cfg['tts_enabled']:
                        for phrase in buffer.feed('',expired=True):
                            record.setdefault('first_phrase_ready_ms',elapsed())
                            await phrase_queue.put((phrase,mood))
                    continue
                if 'llm_first_token_ms' not in record:
                    record['llm_first_token_ms'] = elapsed()
                await accept(expressions.feed(delta) if cfg['emotion_enabled'] else [('text',delta)])
            if cfg['emotion_enabled']:await accept(expressions.feed('',final=True))
            if not reply:
                raise ProviderError('模型没有返回最终正文；请检查思考模式、Token 预算及模型兼容协议')
            if cfg['tts_enabled']:
                for phrase in buffer.feed('', final=True):
                    if 'first_phrase_ready_ms' not in record:record['first_phrase_ready_ms']=elapsed()
                    await phrase_queue.put((phrase,mood))
            record['llm_done_ms'] = elapsed()
            record['reply_chars']=len(''.join(reply))
            record.update(buffer.stats)
            await self.send('bot-transcription', {'text': plain_text(''.join(reply))})
            await phrase_queue.put(None)
        async def synthesize():
            nonlocal queued_audio_ms
            if cfg['tts_provider']=='bailian' and cfg['sample_rate']==24000 and cfg.get('tts_stream_audio',True):
                from speech_stream import stream_audio
                async for pcm,mood,caption,first,last in stream_audio(self.engine,phrase_queue,cfg,record,elapsed,guard):
                    queued_audio_ms+=len(pcm)*500/cfg['sample_rate']
                    await audio_queue.put((pcm,mood,caption,first,last));audio_ready.set()
                record['tts_done_ms']=elapsed();synthesis_done.set();audio_ready.set()
                await audio_queue.put(None)
                return
            from speech_prefetch import ordered_phrases
            record['tts_prefetch']=cfg['tts_prefetch']
            async def prepare(phrase,mood):
                guard()
                spoken=plain_text(phrase,speech=True)
                if not spoken:return b'',0,elapsed(),{}
                await stage('tts')
                record.setdefault('tts_first_request_ms',elapsed())
                began=time.perf_counter();at=elapsed();timing={}
                from voice_router import resolve_tts_profile
                resolved_cfg,voice_meta=resolve_tts_profile(cfg,self.character,mood)
                record.setdefault('tts_voice_used',voice_meta['voice'])
                record.setdefault('tts_mood_voices',[]).append({'mood':voice_meta['mood'],'voice':voice_meta['voice'],'model':voice_meta['model'],'matched':voice_meta['matched']})
                pcm=await self.engine.synthesize(spoken,{**resolved_cfg,'_speech_timing':timing})
                guard()
                return pcm,round((time.perf_counter()-began)*1000),at,timing
            async for phrase,mood,result in ordered_phrases(phrase_queue,prepare,cfg['tts_prefetch'],0 if cfg['tts_phrase_policy']=='legacy' else cfg['tts_coalesce_wait_ms']):
                pcm,compute,at,timing=result
                if not pcm:continue
                record['tts_compute_ms']=record.get('tts_compute_ms',0)+compute
                record['tts_segments']=record.get('tts_segments',0)+1
                record['audio_duration_ms']+=round(len(pcm)*1000/(cfg['sample_rate']*2))
                if 'tts_first_chunk_ms' not in record:
                    record['tts_first_chunk_ms']=elapsed()
                    record['tts_first_request_duration_ms']=record['tts_first_chunk_ms']-record['tts_first_request_ms']
                    if 'first_pcm_ms' in timing:record['tts_first_provider_pcm_ms']=at+timing['first_pcm_ms']
                record['tts_actual_provider']=timing.get('actual_provider','windows' if cfg['tts_provider']=='windows' or time.monotonic()<self.engine.tts_retry_after else cfg['tts_provider'])
                await audio_queue.put((pcm,mood,plain_text(phrase),True,True))
                queued_audio_ms+=len(pcm)*500/cfg['sample_rate']
                audio_ready.set()
            record['tts_done_ms']=elapsed()
            synthesis_done.set();audio_ready.set()
            await audio_queue.put(None)
        async def play():
            nonlocal queued_audio_ms
            audio_started = None
            total_sent = 0
            previous_mood='neutral'
            while True:
                pcm = await audio_queue.get()
                if pcm is None:
                    return
                pcm,mood,caption,first_piece,last_piece=pcm
                current_audio_ms=len(pcm)*500/cfg['sample_rate']
                queued_audio_ms=max(0,queued_audio_ms-current_audio_ms)
                if audio_started is None:
                    buffered_at=time.perf_counter()
                    deadline=buffered_at+cfg['tts_playback_buffer_ms']/1000
                    while not synthesis_done.is_set() and time.perf_counter()<deadline:
                        if cfg['tts_audio_reserve_ms'] and current_audio_ms+queued_audio_ms>=cfg['tts_audio_reserve_ms']:break
                        audio_ready.clear()
                        try:await asyncio.wait_for(audio_ready.wait(),deadline-time.perf_counter())
                        except TimeoutError:break
                    record['playback_buffer_wait_ms']=round((time.perf_counter()-buffered_at)*1000)
                    record['playback_initial_audio_ms']=round(current_audio_ms+queued_audio_ms)
                elif total_sent:
                    gap=time.perf_counter()-audio_started-total_sent/(cfg['sample_rate']*2)
                    if gap>0:
                        # Reset the pacing origin after starvation; do not burst to catch up.
                        audio_started+=gap
                        if gap>.04:
                            record['audio_gap_count']=record.get('audio_gap_count',0)+1
                            record['audio_gap_ms']=record.get('audio_gap_ms',0)+round(gap*1000)
                            record['audio_max_gap_ms']=max(record.get('audio_max_gap_ms',0),round(gap*1000))
                guard()
                if first_piece:await self.send('bot-tts-text',{'text':caption})
                if mood!=previous_mood:
                    if mood!='neutral':
                        await self.send('effect.start',{'id':mood})
                        record['emotion_effects']=record.get('emotion_effects',0)+1
                    previous_mood=mood
                await stage('sending_audio')
                if audio_started is None:
                    await self.send('local.activity',{'state':'speaking'})
                    audio_started = time.perf_counter()
                    if proactive:self.followup.playing=True
                    record['first_audio_ms'] = elapsed()
                    await self.engine.emit('turn', **dict(record))
                size = cfg['sample_rate'] // 10 * 2
                offset=0;tail_checked=False
                while offset<len(pcm):
                    if not tail_checked and len(pcm)-offset<=cfg['sample_rate']*2*.4:
                        tail_checked=True
                        if last_piece and cfg['tts_tail_stretch_ms'] and audio_queue.empty() and not synthesis_done.is_set() and not caption.rstrip().endswith(('。','！','？','!','?','.','；',';')):
                            from speech_tail import stretch_tail
                            tail,added=await asyncio.to_thread(stretch_tail,pcm[offset:],cfg['sample_rate'],cfg['tts_tail_stretch_ms'])
                            if added:
                                pcm=pcm[:offset]+tail
                                record['tail_stretch_ms']=record.get('tail_stretch_ms',0)+added
                                record['tail_stretch_events']=record.get('tail_stretch_events',0)+1
                                record['audio_duration_ms']+=added
                    guard()
                    if self.ws.closed:
                        raise ConnectionError('client disconnected')
                    # Keep up to 400ms ahead without artificially waiting for whole speech.
                    wait = total_sent / (cfg['sample_rate'] * 2) - 0.4 - (time.perf_counter() - audio_started)
                    if wait > 0:
                        await asyncio.sleep(wait)
                    guard()
                    chunk = pcm[offset:offset + size]
                    self.audio_play_until=max(time.monotonic(),self.audio_play_until)+len(chunk)/(cfg['sample_rate']*2)
                    await self.ws.send_bytes(serialize_audio_frame(chunk, cfg['sample_rate'], 1))
                    total_sent += len(chunk)
                    offset+=size
            
        await self.send('response.start', {'id': response_id})
        await self.send('local.activity',{'state':'thinking'})
        try:
            await stage('llm')
            if cfg['tts_enabled'] and cfg['tts_provider']=='bailian' and cfg.get('tts_stream_audio') and cfg['sample_rate']==24000:
                from bailian_speech import open_tts_session
                from voice_router import resolve_tts_profile, tts_warm_key
                warm_cfg,_=resolve_tts_profile(cfg,self.character,'neutral')
                cfg['_tts_warm_key']=tts_warm_key(warm_cfg)
                cfg['_tts_warm_task']=asyncio.create_task(open_tts_session(self.engine.http,warm_cfg))
                cfg['_tts_warm_task'].add_done_callback(lambda t:None if t.cancelled() else t.exception())
            tasks = [asyncio.create_task(produce()), asyncio.create_task(synthesize()), asyncio.create_task(play())]
            await asyncio.gather(*tasks)
            guard()
            if proactive:
                if self.engine.archive and not self.engine.archive.append_followup(self.character,self.archive_anchor,''.join(reply)):
                    raise asyncio.CancelledError()
                self.history.append({'role':'assistant','content':''.join(reply)})
            else:self.history.extend([{'role': 'user', 'content': text}, {'role': 'assistant', 'content': ''.join(reply)}])
            self.history = self.history[-60:]
            if self.engine.archive and not proactive:self.archive_anchor=self.engine.archive.append(self.character,text,''.join(reply))
            if self.engine.archive and cfg.get('_memory_requested'):
                self.engine.archive.request_memory(self.character)
                record['memory_requested']=True
            record.update(stage='audio_sent' if cfg['tts_enabled'] else 'text_done', completed_ms=elapsed())
            await self.engine.emit('assistant_done', session=self.id, turn=record['id'], text=''.join(reply))
        except FollowupSkip:
            record.update(stage='skipped',completed_ms=elapsed())
        except asyncio.CancelledError:
            record.update(stage='cancelled', completed_ms=elapsed())
            raise
        except Exception as exc:
            message = str(exc) if isinstance(exc, ProviderError) else ('连接模型服务失败：尚未获得模型响应，请检查网关地址、网络或代理线路。' if isinstance(exc,aiohttp.ClientConnectorError) else ('请求超时，请在运行状态检查模型首字与语音阶段。' if isinstance(exc, TimeoutError) else f'处理失败：{type(exc).__name__}'))
            record.update(stage='failed', error=message, completed_ms=elapsed())
            await self.engine.emit('error', session=self.id, text=message)
            if not proactive:await self.send('bot-transcription', {'text': message})
        finally:
            for task in tasks:
                if not task.done():
                    task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            warm=cfg.get('_tts_warm_task')
            if warm:
                if not warm.done():warm.cancel()
                await asyncio.gather(warm,return_exceptions=True)
                if not warm.cancelled() and warm.exception() is None:await warm.result()[0].close()
            await self.send('response.done', {'id': response_id})
            await self.send('local.activity',{'state':'idle'})
            self.engine.recent_turns.append(dict(record))
            await self.engine.emit('turn', **dict(record))
        if record['stage'] in ('audio_sent','text_done'):
            self.warm_stt()
            if not proactive:
                self.completed_turns+=1
                self.followup.arm()
            # Scheduled diaries and LLM-triggered memory are handled by the persistent worker.
