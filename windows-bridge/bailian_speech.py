"""DashScope Qwen realtime TTS and audio-input ASR; no SDK or disk audio."""
import asyncio
import base64
import binascii
import json
import time
from urllib.parse import urlencode,urlsplit,urlunsplit
import uuid
import aiohttp


class BailianSpeechError(ValueError):
    pass


def _is_cosyvoice(cfg):
    return str(cfg.get('tts_model', '')).lower().startswith('cosyvoice')


async def open_tts_session(http,cfg):
    started=time.perf_counter();timing={};ws=None
    root=urlsplit(cfg['tts_api_base'])
    if _is_cosyvoice(cfg):
        url=urlunsplit(('wss' if root.scheme=='https' else 'ws',root.netloc,'/api-ws/v1/inference','',''))
        task_id=uuid.uuid4().hex
        try:
            async with asyncio.timeout(min(cfg['tts_timeout'],cfg.get('tts_first_audio_timeout',cfg['tts_timeout']))):
                ws=await http.ws_connect(url,headers={'Authorization':'Bearer '+cfg['tts_api_key']},heartbeat=15,
                    max_msg_size=4*1024*1024,timeout=aiohttp.ClientWSTimeout(ws_close=.5))
                timing['connected_ms']=round((time.perf_counter()-started)*1000)
                params={'text_type':'PlainText','voice':cfg['tts_voice'],'format':'pcm','sample_rate':24000}
                if cfg.get('_tts_instruction'):params['instruction']=cfg['_tts_instruction']
                if cfg.get('_tts_pitch') is not None:params['pitch']=cfg['_tts_pitch']
                if cfg.get('_tts_rate') is not None:params['rate']=cfg['_tts_rate']
                if cfg.get('_tts_volume') is not None:params['volume']=cfg['_tts_volume']
                await ws.send_json({
                    'header':{'action':'run-task','task_id':task_id,'streaming':'duplex'},
                    'payload':{'task_group':'audio','task':'tts','function':'SpeechSynthesizer',
                               'model':cfg['tts_model'],
                               'parameters':params,
                               'input':{}}
                })
                event=await ws.receive_json()
                hdr=event.get('header',{}) if isinstance(event,dict) else {}
                if hdr.get('event')!='task-started':
                    raise BailianSpeechError(f"百炼CosyVoice会话未就绪: {hdr.get('error_message') or hdr.get('error_code') or 'unknown'}")
                timing['ready_ms']=round((time.perf_counter()-started)*1000)
                timing['_task_id']=task_id
                return ws,timing
        except BaseException as exc:
            if ws is not None:await ws.close()
            if isinstance(exc,(ValueError,TypeError)):raise BailianSpeechError('百炼CosyVoice握手或会话配置无效') from None
            raise
    url=urlunsplit(('wss' if root.scheme=='https' else 'ws',root.netloc,'/api-ws/v1/realtime',urlencode({'model':cfg['tts_model']}),''))
    try:
        async with asyncio.timeout(min(cfg['tts_timeout'],cfg.get('tts_first_audio_timeout',cfg['tts_timeout']))):
            ws=await http.ws_connect(url,headers={'Authorization':'Bearer '+cfg['tts_api_key']},heartbeat=15,
                max_msg_size=4*1024*1024,timeout=aiohttp.ClientWSTimeout(ws_close=.5))
            timing['connected_ms']=round((time.perf_counter()-started)*1000)
            event=await ws.receive_json()
            if not isinstance(event,dict) or event.get('type')!='session.created':raise BailianSpeechError('百炼TTS握手未就绪')
            timing['created_ms']=round((time.perf_counter()-started)*1000)
            await ws.send_json({'event_id':'event_'+uuid.uuid4().hex,'type':'session.update','session':{'mode':'commit',
                'voice':cfg['tts_voice'],'language_type':'Auto','response_format':'pcm','sample_rate':24000}})
            event=await ws.receive_json()
            if not isinstance(event,dict) or event.get('type')!='session.updated':raise BailianSpeechError('百炼TTS会话配置未确认')
            timing['ready_ms']=round((time.perf_counter()-started)*1000)
            return ws,timing
    except BaseException as exc:
        if ws is not None:await ws.close()
        if isinstance(exc,(ValueError,TypeError)):raise BailianSpeechError('百炼TTS握手或会话配置无效') from None
        raise


async def synthesize(http,text,cfg):
    timing=cfg.get('_speech_timing');started=time.perf_counter()
    def mark(name):
        if timing is not None:timing.setdefault(name,round((time.perf_counter()-started)*1000))
    if not text.strip() or len(text)>600:raise BailianSpeechError('百炼单段文本须为1–600字符')
    pcm=bytearray();pending=bytearray();sink=cfg.get('_pcm_sink')
    first_deadline=time.monotonic()+cfg.get('tts_first_audio_timeout',cfg['tts_timeout'])
    async def receive(ws):
        if not pcm:
            async with asyncio.timeout(max(.001,first_deadline-time.monotonic())):msg=await ws.receive()
        else:
            async with asyncio.timeout(cfg['tts_timeout']):msg=await ws.receive()
        if msg.type!=aiohttp.WSMsgType.TEXT:raise BailianSpeechError('百炼TTS连接提前关闭，未返回完整音频')
        try:event=json.loads(msg.data)
        except (ValueError,TypeError):raise BailianSpeechError('百炼TTS事件格式无效') from None
        if not isinstance(event,dict):raise BailianSpeechError('百炼TTS事件格式无效')
        if event.get('type')=='error':raise BailianSpeechError('百炼TTS返回错误；检查地域、模型、音色、权限及可用额度')
        return event
    async def send(ws,kind,**data):
        await ws.send_json({'event_id':'event_'+uuid.uuid4().hex,'type':kind,**data})
    try:
        async with asyncio.timeout(cfg['tts_timeout']+(120 if sink else 0)):
            warm=cfg.get('_tts_warm_task')
            connection,connection_timing=await warm if warm is not None else await open_tts_session(http,cfg)
            if timing is not None:timing['connection']=connection_timing;timing['warm_connection']=warm is not None
            async with connection as ws:
                mark('session_ready_ms')
                if _is_cosyvoice(cfg):
                    task_id=connection_timing.get('_task_id') or uuid.uuid4().hex
                    await ws.send_json({'header':{'action':'continue-task','task_id':task_id,'streaming':'duplex'},'payload':{'input':{'text':text}}})
                    await ws.send_json({'header':{'action':'finish-task','task_id':task_id,'streaming':'duplex'},'payload':{'input':{}}})
                    while True:
                        if not pcm:
                            async with asyncio.timeout(max(.001,first_deadline-time.monotonic())):msg=await ws.receive()
                        else:
                            async with asyncio.timeout(cfg['tts_timeout']):msg=await ws.receive()
                        if msg.type==aiohttp.WSMsgType.BINARY:
                            mark('first_pcm_ms')
                            chunk=msg.data
                            pcm.extend(chunk)
                            if len(pcm)>24000*2*120:raise BailianSpeechError('百炼TTS单段音频超过120秒限制')
                            if sink:
                                pending.extend(chunk);even=len(pending)//2*2
                                if even:
                                    await sink(bytes(pending[:even]));del pending[:even]
                                    if timing is not None:timing['delivered_pcm_bytes']=timing.get('delivered_pcm_bytes',0)+even
                        elif msg.type==aiohttp.WSMsgType.TEXT:
                            try:event=json.loads(msg.data)
                            except (ValueError,TypeError):raise BailianSpeechError('百炼CosyVoice事件格式无效') from None
                            hdr=event.get('header',{}) if isinstance(event,dict) else {}
                            ev_name=hdr.get('event')
                            if ev_name=='task-finished':
                                mark('response_done_ms')
                                break
                            if ev_name=='task-failed':
                                raise BailianSpeechError(f"百炼CosyVoice返回错误: {hdr.get('error_message') or hdr.get('error_code') or 'unknown'}")
                        else:
                            raise BailianSpeechError('百炼CosyVoice连接提前关闭，未返回完整音频')
                    if not pcm or len(pcm)%2:raise BailianSpeechError('百炼CosyVoice没有返回有效16位PCM音频')
                    mark('return_ms')
                    return bytes(pcm)
                await send(ws,'input_text_buffer.append',text=text)
                await send(ws,'input_text_buffer.commit')
                while True:
                    event=await receive(ws)
                    if event.get('type')=='response.audio.delta':
                        mark('first_pcm_ms')
                        try:chunk=base64.b64decode(event.get('delta',''),validate=True)
                        except (ValueError,TypeError,binascii.Error):raise BailianSpeechError('百炼TTS音频编码无效') from None
                        pcm.extend(chunk)
                        if len(pcm)>24000*2*120:raise BailianSpeechError('百炼TTS单段音频超过120秒限制')
                        if sink:
                            pending.extend(chunk);even=len(pending)//2*2
                            if even:
                                await sink(bytes(pending[:even]));del pending[:even]
                                if timing is not None:timing['delivered_pcm_bytes']=timing.get('delivered_pcm_bytes',0)+even
                    elif event.get('type')=='response.done':
                        mark('response_done_ms')
                        response=event.get('response',{})
                        if not isinstance(response,dict):raise BailianSpeechError('百炼TTS结束事件格式无效')
                        status=response.get('status')
                        if status not in (None,'completed','done'):raise BailianSpeechError('百炼TTS生成未完整结束')
                        break
                if not pcm or len(pcm)%2:raise BailianSpeechError('百炼TTS没有返回有效16位PCM音频')
                # Audio is complete at response.done. Teardown is not a playback dependency.
                if sink:
                    mark('return_ms')
                    await send(ws,'session.finish')
                    return bytes(pcm)
                await send(ws,'session.finish')
                while (await receive(ws)).get('type')!='session.finished':pass
                mark('session_finished_ms')
    except aiohttp.WSServerHandshakeError as exc:
        raise BailianSpeechError(f'百炼TTS握手 HTTP {exc.status}；检查地域、密钥、模型权限及额度') from None
    except TimeoutError:raise BailianSpeechError('百炼TTS请求超时') from None
    except aiohttp.ClientError:raise BailianSpeechError('百炼TTS网络连接失败') from None
    mark('return_ms')
    return bytes(pcm)


async def transcribe(http,wav,cfg):
    # One recorded utterance only; no conversation, diary, memory or image data.
    audio='data:audio/wav;base64,'+base64.b64encode(wav).decode('ascii')
    if len(audio.encode())>10*1024*1024:raise BailianSpeechError('百炼ASR音频编码后超过10MB限制')
    payload={'model':cfg['stt_model'],'messages':[{'role':'user','content':[{'type':'input_audio','input_audio':{'data':audio}}]}],
             'stream':False,'asr_options':{'enable_itn':True,'language':'zh' if cfg['stt_language']=='zh-CN' else 'en'}}
    try:
        async with http.post(cfg['stt_api_base']+'/chat/completions',json=payload,
            headers={'Authorization':'Bearer '+cfg['stt_api_key']},timeout=aiohttp.ClientTimeout(total=cfg['stt_timeout'],sock_connect=8)) as response:
            if response.status!=200:raise BailianSpeechError(f'百炼ASR返回 HTTP {response.status}；检查地域、密钥、模型权限及额度')
            raw=bytearray()
            async for chunk in response.content.iter_chunked(65536):
                raw.extend(chunk)
                if len(raw)>1024*1024:raise BailianSpeechError('百炼ASR响应过大，本次不提交对话')
            try:
                result=json.loads(raw);choice=result['choices'][0]
                text=choice['message']['content']
                if choice.get('finish_reason') not in (None,'stop'):raise ValueError()
                if not isinstance(text,str) or not text.strip():raise ValueError()
            except (ValueError,KeyError,IndexError,TypeError):raise BailianSpeechError('百炼ASR未返回完整清晰文本，本次不提交对话') from None
    except TimeoutError:raise BailianSpeechError('百炼ASR请求超时') from None
    except aiohttp.ClientError:raise BailianSpeechError('百炼ASR网络连接失败') from None
    return text.strip()
