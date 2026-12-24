"""Loopback bridge HTTP/WebSocket adapter and local debug console."""
import asyncio
from collections import deque
import io
import json
import time
import os
from pathlib import Path
import uuid
import wave
import datetime
import aiohttp
from urllib.parse import quote
from aiohttp import web, WSMsgType
from bridge_settings import Settings, ConfigError, validate
from bridge_engine import Engine, Session, ProviderError
from bridge_protocol import decode_client_frame, submitted_text
from local_store import LocalStore, StoreError
from native_control import NativeControl
from wardrobe import WardrobeControl,catalog as wardrobe_catalog

BASE = Path(__file__).parent
SETTINGS = web.AppKey('settings', Settings)
ENGINE = web.AppKey('engine', Engine)
INSTANCE = web.AppKey('instance', str)
STORE = web.AppKey('store', LocalStore)
NATIVE = web.AppKey('native', NativeControl)


@web.middleware
async def console_guard(request, handler):
    if request.path.startswith(('/console', '/api/local')):
        if request.host not in (f'127.0.0.1:{request.url.port}', f'localhost:{request.url.port}'):
            raise web.HTTPForbidden(text='Console is loopback only')
        origin = request.headers.get('Origin')
        native = request.headers.get('X-Client-App') == 'animate-unity-v1' and origin in (None, 'http://' + request.host)
        if origin and origin != 'http://' + request.host:
            raise web.HTTPForbidden(text='Console origin mismatch')
        if request.method not in ('GET', 'HEAD') and request.headers.get('X-Animates-Console') != '1' and not native:
            raise web.HTTPForbidden(text='Console request header required')
    try:
        response = await handler(request)
        response.headers['Cache-Control'] = 'no-store'
        return response
    except (ConfigError, ProviderError, StoreError) as exc:
        return web.json_response({'error': str(exc)}, status=400)
    except (asyncio.TimeoutError, TimeoutError):
        return web.json_response({'error': '请求超时，请检查接口或语音服务'}, status=504)
    except aiohttp.ClientError:
        return web.json_response({'error':'无法连接上游服务，尚未收到有效响应；请检查网关地址、网络或代理线路。'},status=502)


def status(app):
    engine, settings = app[ENGINE], app[SETTINGS]
    sessions = engine.connected_sessions()
    try:
        native_state = json.loads((BASE/'mod_runtime/native-state.json').read_text(encoding='utf-8-sig'))
    except (OSError, ValueError):
        native_state = None
    return {'service': 'animates-local-bridge', 'diagnostics_version': 6,
            'audio_decoder': 'miniaudio', 'instance': app[INSTANCE], 'pid': os.getpid(),
            'model': settings.values['llm_model'], 'port': settings.values['port'],
            'connected_clients': len(sessions), 'last_turn': dict(engine.last_turn),
            'input_stats': dict(engine.input_stats),
            'native_state': native_state,
            'sessions': [{'id': session.id, 'character': session.character, 'queued': session.queue.qsize(), 'busy': session.turn_task is not None or bool(session.followup.task and not session.followup.task.done()),'continuous':session.continuous.enabled,'muted':session.continuous.muted,
                          'connected_at':session.connected_at,'last_received_at':session.last_received_at,'heartbeat_seconds':30,'followup':session.followup.status()}
                         for session in sessions.values()],
            'recent_turns': list(engine.recent_turns),
            'supports': {'text_input': True, 'streaming_llm': True, 'sentence_tts': True,
                         'configuration_ui': True, 'native_settings_extension': True,
                         'editable_prompts': True, 'local_diary_memory': True,
                         'manual_cancel': True, 'microphone_stt': True,
                         'continuous_voice_adapter':True,'continuous_voice_live_verified':True,'full_duplex_verified':False,
                         'latency_breakdown':True,'speech_format_filter':True,
                         'original_audio_animation_retained':True,'semantic_emotion_verified':False,
                         'semantic_emotion_adapter':True,'native_effect_preview':True,'windows_tts':True,
                         'native_action_receipts':True,'telegram_adapter_prepared':True,'qq_adapter_prepared':True,
                         'telegram_live_verified':False,'qq_live_verified':False,
                         'vision_adapter_prepared': True, 'ptt_stt_adapter_prepared': True,
                         'vision_configured': settings.values['vision_enabled'], 'stt_configured': settings.values['stt_enabled'],
                         'multimodal': False, 'character_switch': True, 'local_bundle_mapping': True,
                         'view_modes': ['transparent','background','pip','enlarged','holographic'],
                         'video': False,
                         'computer_control': False, 'qq': False, 'barge_in_verified': False}}


async def health(request):
    return web.json_response(status(request.app))


async def session_endpoint(request):
    port = request.app[SETTINGS].values['port']
    body = await request.json()
    character = LocalStore.character(body.get('characterId') or 'yuki_01')
    return web.json_response({'token': 'local_bypass_token', 'wsUrl': f'ws://127.0.0.1:{port}/ws?character={quote(character)}',
                              'sessionId': 'sess_' + uuid.uuid4().hex[:8]})


async def unity_ws(request):
    ws = web.WebSocketResponse(heartbeat=30)
    await ws.prepare(request)
    engine = request.app[ENGINE]
    session = Session(engine, ws, LocalStore.character(request.query.get('character') or 'yuki_01'))
    await engine.emit('connection', session=session.id, connected=True)
    try:
        async for message in ws:
            session.last_received_at=time.time()
            try:
                if message.type == WSMsgType.TEXT:
                    data = json.loads(message.data)
                elif message.type == WSMsgType.BINARY:
                    frame = decode_client_frame(message.data)
                    if not frame:
                        continue
                    if frame['kind'] != 'message':
                        engine.input_stats['audio_frames' if frame['kind'] == 'audio' else 'image_frames'] += 1
                        engine.input_stats['last_event'] = frame['kind']
                        if frame['kind']=='audio' and session.continuous.enabled:
                            await session.continuous.feed(frame)
                        else:session.media(frame)
                        if frame['kind'] == 'audio' and not session.recording and not session.continuous.enabled and session.last_notice is None:
                            await session.notice('尚未收到连续语音开启信号；请重新切换原连续语音开关，或使用按住说话。')
                        continue
                    data = frame['data']
                else:
                    continue
                engine.input_stats['message_frames'] += 1
                event_type = data.get('type') if isinstance(data, dict) else None
                engine.input_stats['last_event'] = event_type if event_type in ('send-text','text.submit','text-input','ping','ptt.start','ptt.stop','character.speech.stop','character.speech.done') else 'other'
                text = submitted_text(data)
                if text is not None:
                    await session.submit(text)
                elif isinstance(data, dict):
                    if data.get('type') == 'ping':
                        await ws.send_json({'type': 'pong'})
                    elif data.get('type') in ('ptt.start', 'ptt.stop'):
                        await session.ptt(data['type'] == 'ptt.start')
                    elif data.get('type') in ('local.continuous.start','local.continuous.stop','local.continuous.mute'):
                        await session.continuous.configure(data['type'].rsplit('.',1)[1])
                    elif data.get('type') == 'character.speech.stop':
                        await session.note_activity('stop')
                        await session.cancel()
                    elif data.get('type') in ('typing.start','typing.stop'):
                        # Typing ends when submit clears the input. It must never
                        # overwrite a response's thinking/speaking state.
                        await session.note_activity('typing',data['type']=='typing.start')
                        await session.send('local.typing',{'active':data['type']=='typing.start'})
            except (ValueError, ProviderError):
                engine.input_stats['invalid_frames'] += 1
                await engine.emit('error', session=session.id, text='输入帧无效或消息队列已满')
    finally:
        await session.close()
        await engine.emit('connection', session=session.id, connected=False)
    return ws


async def console_page(request):
    return web.Response(text=(BASE / 'console/index.html').read_text(encoding='utf-8'), content_type='text/html')


async def get_config(request):
    return web.json_response(request.app[SETTINGS].public())


async def speech_status(request):
    sessions=request.app[ENGINE].connected_sessions()
    session=next(reversed(sessions.values()),None)
    return web.json_response(dict(session.speech_status) if session else {'stage':'disconnected','transcript':''})


async def put_config(request):
    changes=await request.json()
    result = request.app[SETTINGS].update(changes)
    if any(k.startswith('telegram_') or k=='clear_telegram_api_key' for k in changes):await request.app[ENGINE].telegram.restart()
    if any(k.startswith('qq_') or k.startswith('clear_qq_') for k in changes):await request.app[ENGINE].qq.restart()
    await request.app[ENGINE].emit('config_changed')
    return web.json_response(result)


def selected_session(request, body):
    sessions = request.app[ENGINE].connected_sessions()
    selected = sessions.get(body.get('session')) if body.get('session') else next(reversed(sessions.values()), None)
    if selected is None:
        raise ProviderError('角色尚未连接。请先运行「启动Animates自用版」，配置面板可以继续使用。')
    return selected


async def console_chat(request):
    data = await request.json()
    text = data.get('text')
    if not isinstance(text, str) or not text.strip() or len(text) > 8000:
        raise ConfigError('请输入 1–8000 字的消息')
    session = selected_session(request, data)
    await session.submit(text.strip())
    return web.json_response({'queued': True, 'session': session.id}, status=202)


async def console_cancel(request):
    session = selected_session(request, await request.json())
    await session.note_activity('stop')
    await session.cancel()
    return web.json_response({'cancelled': True})


async def local_effect(request):
    from expression_stream import allowed_effects
    if request.method=='GET':
        session=selected_session(request,{})
        return web.json_response({'character':session.character,'effects':allowed_effects(session.character)})
    data=await request.json()
    session=selected_session(request,data)
    effect=data.get('effect')
    if effect not in allowed_effects(session.character):raise ConfigError('当前角色没有此原生情绪特效')
    await session.send('effect.start',{'id':effect})
    return web.json_response({'sent':True,'effect':effect,'character':session.character})


async def local_native_action(request):
    data=await request.json()
    try:return web.json_response(await request.app[NATIVE].execute(data.get('action'),data.get('value')))
    except ValueError as exc:raise ConfigError(str(exc))


async def local_wardrobe(request):
    wardrobe=WardrobeControl(request.app[NATIVE])
    if request.method=='GET':
        return web.json_response({'characters':wardrobe_catalog(),'state':wardrobe.state()})
    try:
        return web.json_response(await wardrobe.execute(await request.json()))
    except ValueError as exc:
        raise ConfigError(str(exc))


async def local_connectors(request):
    return web.json_response({'telegram':dict(request.app[ENGINE].telegram.state),'qq':dict(request.app[ENGINE].qq.state)})


async def onebot_event(request):
    if request.content_length and request.content_length>131072:raise web.HTTPRequestEntityTooLarge(max_size=131072,actual_size=request.content_length)
    try:
        accepted=request.app[ENGINE].qq.accept(await request.read(),request.headers.get('X-Signature'))
        return web.json_response({'accepted':accepted})
    except PermissionError:raise web.HTTPUnauthorized(text='Invalid event signature')
    except (ValueError,TypeError,AttributeError):raise web.HTTPBadRequest(text='Invalid or disabled OneBot event')


async def local_features(request):
    return web.json_response(json.loads((BASE/'client_features.json').read_text(encoding='utf-8')))


async def original_telegram_status(request):
    return web.json_response({'bots':request.app[ENGINE].telegram.bots()})


async def original_telegram_init(request):
    connector=request.app[ENGINE].telegram
    if not connector.state['connected'] or not connector.identity:
        return web.json_response({'error':'请在设置→连接器填写自有Telegram Bot Token和私聊chat_id并启用。'},status=409)
    name=connector.identity['username']
    body=await request.json()
    if body.get('characterId',request.app[SETTINGS].values['telegram_character'])!=request.app[SETTINGS].values['telegram_character']:
        return web.json_response({'error':'机器人绑定其他角色，请在设置→连接器切换绑定角色。'},status=409)
    return web.json_response({'deepLinkUrl':'https://t.me/'+name,'suggestedUsername':name,'suggestedName':name,'linkToken':''})


async def clear_history(request):
    session = selected_session(request, await request.json())
    if session.turn_task or not session.queue.empty():
        raise ProviderError('请先结束当前回复和队列，再清空对话')
    await session.note_activity('stop')
    session.history.clear()
    engine = request.app[ENGINE]
    engine.events = deque((event for event in engine.events if event.get('session') != session.id), maxlen=250)
    await engine.emit('history_cleared', session=session.id)
    return web.json_response({'cleared': True})


async def get_models(request):
    return web.json_response({'models': await request.app[ENGINE].models()})


async def preview_tts(request):
    data = await request.json()
    text = data.get('text', '你好，我是你的桌面伙伴。')
    if not isinstance(text, str) or not 1 <= len(text) <= 200:
        raise ConfigError('试听文字限制为 1–200 字')
    cfg = validate({**request.app[SETTINGS].values,
                    'tts_voice': data.get('voice', request.app[SETTINGS].values['tts_voice']),
                    'tts_rate': data.get('rate', request.app[SETTINGS].values['tts_rate'])})
    pcm = await request.app[ENGINE].synthesize(text, cfg)
    output = io.BytesIO()
    with wave.open(output, 'wb') as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(cfg['sample_rate'])
        wav.writeframes(pcm)
    return web.Response(body=output.getvalue(), content_type='audio/wav')


async def console_events(request):
    ws = web.WebSocketResponse(heartbeat=30)
    await ws.prepare(request)
    engine = request.app[ENGINE]
    engine.observers.add(ws)
    try:
        await ws.send_json({'type': 'snapshot', 'events': list(engine.events), 'status': status(request.app)})
        async for _ in ws:
            pass
    finally:
        engine.observers.discard(ws)
    return ws


async def fallback(request):
    return web.json_response({'error':'此接口尚未在自用版实现，请查看设置中的功能核对。'},status=501)


async def original_memory(request):
    character=LocalStore.character(request.match_info['character'])
    if request.method=='GET':return web.json_response({'total':len(request.app[STORE].entries('memory',character))})
    engine=request.app[ENGINE]
    for session in list(engine.connected_sessions().values()):
        if session.character!=character:continue
        await session.note_activity('stop')
        if session.reflection_task:
            session.reflection_task.cancel();await asyncio.gather(session.reflection_task,return_exceptions=True)
        await session.cancel()
        while not session.queue.empty():
            session.queue.get_nowait();session.queue.task_done()
        session.history.clear()
    for key in list(engine.telegram.history):
        if key[-1]==character:del engine.telegram.history[key]
    if engine.telegram.task and engine.settings.values['telegram_character']==character:await engine.telegram.restart()
    if engine.settings.values['qq_character']==character:await engine.qq.restart()
    count=request.app[STORE].reset_memory(character)
    if engine.archive:engine.archive.clear(character)
    return web.json_response({'success':True,'deleted_memories':count,'diaries_preserved':True})


async def local_prompts(request):
    character = LocalStore.character(request.query.get('character', 'yuki_01'))
    if request.method == 'POST':
        data = await request.json()
        if data.get('name') == 'system':
            request.app[SETTINGS].update({'system_prompt': data.get('content')})
        else:
            request.app[STORE].save_prompt(character, data)
    prompts = [{'name': 'system', 'label': '全局系统提示词', 'content': request.app[SETTINGS].values['system_prompt'], 'enabled': True},
               *request.app[STORE].prompts(character)]
    return web.json_response({'prompts': prompts, 'note': '这些是自有后台实际使用的提示词；没有恢复原厂服务端的隐藏提示词。'})


async def local_entries(request):
    kind = request.match_info['kind']
    character = LocalStore.character(request.query.get('character', 'yuki_01'))
    store = request.app[STORE]
    if request.method == 'POST':
        data = await request.json()
        if data.get('operation') == 'delete':
            store.delete(kind, character, data)
        else:
            store.save(kind, character, data)
    cfg=request.app[SETTINGS].values
    return web.json_response({'entries': store.entries(kind, character), 'include_local_context': cfg['include_local_context'],'auto_reflection':cfg['auto_reflection'],'reflection_every_turns':cfg['reflection_every_turns'],
                             'memory_pipeline_enabled':cfg['memory_pipeline_enabled'],'summary_send_to_api':cfg['summary_send_to_api'],'memory_idle_seconds':cfg['memory_idle_seconds'],
                             'pipeline':request.app[ENGINE].archive.status(character,cfg)})


async def local_reflect(request):
    from local_reflection import reflect
    session=selected_session(request,await request.json())
    if session.character!=request.query.get('character',session.character):raise ProviderError('只能整理当前已连接角色的会话')
    if session.turn_task or (session.followup.task and not session.followup.task.done()):raise ProviderError('请等当前回复完成再整理')
    return web.json_response(await reflect(session))


async def memory_pipeline(request):
    character=LocalStore.character(request.query.get('character','yuki_01'))
    archive=request.app[ENGINE].archive
    if request.method=='POST':
        payload=await request.json()
        if payload.get('operation')=='approve':
            if not archive.approve(character,payload.get('digest')):raise StoreError('摘要已更新或尚不存在，请先重新预览再批准。')
        else:archive.retry(character)
    if request.query.get('preview')=='1':return web.json_response(archive.preview(character))
    result=archive.status(character,request.app[SETTINGS].values)
    result['foreground_busy']=request.app[ENGINE].memory_foreground_busy()
    return web.json_response(result)


def diary_dto(row,read=False):
    return {'id': row['id'], 'title': row['title'], 'body': row['body'], 'emoji': row['mood'],
            'image_url': None, 'read': read,
            'created_at': datetime.datetime.fromtimestamp(row['created_at'], datetime.timezone.utc).isoformat()}


async def original_diary(request):
    character = LocalStore.character(request.match_info['character'])
    suffix = request.match_info['suffix']
    data=await request.json() if suffix=='read' else {}
    entries,read,summary=request.app[STORE].diary_state(character,data.get('ids',[]) if suffix=='read' else None,request.query.get('tz','UTC'))
    if suffix == 'summary':
        return web.json_response(summary)
    if suffix == 'read':
        return web.json_response({'persona_id': character, 'unread_count': summary['unread_count']})
    try:
        limit = max(1, min(200, int(request.query.get('limit', '30'))))
    except ValueError:
        raise ConfigError('日记页数参数无效')
    before = request.query.get('before')
    if before:
        match = next((i for i, item in enumerate(entries) if item['id'] == before), None)
        entries = entries[match + 1:] if match is not None else []
    page = entries[:limit]
    return web.json_response({'persona_id': character, 'entries': [diary_dto(row,row['id'] in read) for row in page],
                             'has_more': len(entries) > limit, 'next_before': page[-1]['id'] if len(entries) > limit else None})


async def local_characters(request):
    # Only advertise scenes whose original local bundles are actually present.
    assets = BASE / 'mod_workspace/Animates_Data/StreamingAssets/aa/StandaloneWindows64'
    available = []
    for identifier, scene in (('yuki_01', 'Yuki'), ('local_nixie', 'Nixie'), ('local_bot', 'Bot'),
                              ('local_raccoon', 'Raccoon'), ('local_jareth', 'Jareth'),
                              ('local_ani', 'Ani'), ('local_mika', 'Mika'), ('local_valentine', 'Valentine')):
        if any(assets.glob(scene.lower() + '_scenes_*.bundle')):
            available.append({'id': identifier, 'title': scene, 'assetId': scene})
    return web.json_response({'characters': available})


async def local_user(request):
    return web.json_response({'id': 'local_user', 'username': '本地自用', 'email': None, 'createdAt': '2026-11-12T00:00:00Z'})


def create_app(settings=None):
    settings = settings or Settings(BASE / 'bridge_config.json')
    app = web.Application(middlewares=[console_guard], client_max_size=64 * 1024)
    store = LocalStore(settings.path.parent / 'local_data/animates.sqlite3')
    app[SETTINGS], app[STORE], app[ENGINE], app[INSTANCE] = settings, store, Engine(settings, store), uuid.uuid4().hex
    app[NATIVE]=NativeControl(settings.path.parent/'mod_runtime')
    async def startup(app):
        await app[ENGINE].start()
    async def cleanup(app):
        await app[ENGINE].close()
    app.on_startup.append(startup)
    app.on_cleanup.append(cleanup)
    app.router.add_get('/health', health)
    app.router.add_post('/api/voice/session', session_endpoint)
    app.router.add_get('/api/characters', local_characters)
    app.router.add_get('/api/user', local_user)
    app.router.add_get('/ws', unity_ws)
    app.router.add_get('/api/local/config', get_config)
    app.router.add_get('/api/local/characters', local_characters)
    app.router.add_get('/api/local/speech', speech_status)
    app.router.add_post('/api/local/reflect',local_reflect)
    app.router.add_get('/api/local/memory-pipeline',memory_pipeline)
    app.router.add_post('/api/local/memory-pipeline',memory_pipeline)
    app.router.add_post('/api/local/config', put_config)
    app.router.add_get('/api/local/status', health)
    app.router.add_get('/api/local/effect',local_effect)
    app.router.add_post('/api/local/effect',local_effect)
    app.router.add_post('/api/local/native-action',local_native_action)
    app.router.add_get('/api/local/wardrobe',local_wardrobe)
    app.router.add_post('/api/local/wardrobe',local_wardrobe)
    app.router.add_get('/api/local/connectors',local_connectors)
    app.router.add_post('/api/integrations/onebot/events',onebot_event)
    app.router.add_get('/api/local/features',local_features)
    app.router.add_get('/api/agentic-chats/telegram/managed-bots/status',original_telegram_status)
    app.router.add_post('/api/agentic-chats/telegram/managed-bots/init',original_telegram_init)
    app.router.add_post('/api/local/models', get_models)
    app.router.add_get('/api/local/prompts', local_prompts)
    app.router.add_post('/api/local/prompts', local_prompts)
    app.router.add_get('/api/local/entries/{kind}', local_entries)
    app.router.add_post('/api/local/entries/{kind}', local_entries)
    app.router.add_get('/api/relay/{character}/diary/{suffix:v2|summary}', original_diary)
    app.router.add_post('/api/relay/{character}/diary/{suffix:read}', original_diary)
    app.router.add_get('/api/relay/{character}/memory-count',original_memory)
    app.router.add_delete('/api/relay/{character}',original_memory)
    app.router.add_get('/console', console_page)
    app.router.add_get('/console/', console_page)
    app.router.add_get('/console/config', get_config)
    app.router.add_post('/console/config', put_config)
    app.router.add_get('/console/status', health)
    app.router.add_get('/console/events', console_events)
    app.router.add_post('/console/chat', console_chat)
    app.router.add_post('/console/cancel', console_cancel)
    app.router.add_post('/console/clear', clear_history)
    app.router.add_post('/console/models', get_models)
    app.router.add_post('/console/tts-preview', preview_tts)
    app.router.add_route('*', '/{tail:.*}', fallback)
    return app


def main():
    app = create_app()
    port = app[SETTINGS].values['port']
    print(f'Animates bridge + console: http://127.0.0.1:{port}/console', flush=True)
    web.run_app(app, host='127.0.0.1', port=port)
