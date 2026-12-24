"""Two bounded real-provider turns; fixed text, private config in RAM only."""
import asyncio
import json
from pathlib import Path
import tempfile
import time
from aiohttp import WSMsgType
from aiohttp.test_utils import TestClient, TestServer
from bridge_settings import Settings, validate
from bridge_http import create_app, ENGINE

BASE = Path(__file__).parent


async def main():
    real = Settings(BASE / 'bridge_config.json')
    if not real.values['llm_api_key']:
        raise RuntimeError('No configured model key')
    root = BASE / 'download_tmp'
    root.mkdir(exist_ok=True)
    result = {'scope': 'fixed isolated conversation, real provider and Windows TTS, no speaker playback',
              'model': real.values['llm_model'], 'max_model_requests': 2, 'turns': []}
    with tempfile.TemporaryDirectory(prefix='followup-live-', dir=root) as folder:
        settings = Settings(Path(folder) / 'not-written.json')
        settings.values = validate({**real.values,
            'system_prompt': '你是桌面伴侣。这是链路测试，请用一句简短自然的中文回答。',
            'include_local_context': False, 'summary_send_to_api': False,
            'llm_memory_enabled': False, 'diary_daily_enabled': False,
            'auto_reflection': False, 'memory_pipeline_enabled': False,
            'telegram_enabled': False, 'qq_enabled': False, 'vision_enabled': False,
            'stt_enabled': False, 'tts_enabled': True, 'tts_provider': 'windows',
            'max_tokens': 256, 'llm_timeout': 45, 'followup_enabled': True,
            'followup_delay_seconds': 3600, 'followup_max_attempts': 1})
        app = create_app(settings)
        engine = app[ENGINE]
        engine.system_idle = lambda: 10000  # Test scheduler; production uses actual Windows input age.
        async with TestClient(TestServer(app)) as client:
            ws = await client.ws_connect('/ws?character=local_ani')
            session = next(iter(engine.sessions.values()))

            async def response():
                counts = {'audio_frames': 0, 'captions': 0, 'effects': 0}
                async with asyncio.timeout(75):
                    while True:
                        msg = await ws.receive()
                        if msg.type == WSMsgType.BINARY:
                            counts['audio_frames'] += 1
                        elif msg.type == WSMsgType.TEXT:
                            event = json.loads(msg.data)
                            if event['type'] == 'bot-tts-text': counts['captions'] += 1
                            if event['type'] == 'effect.start': counts['effects'] += 1
                            if event['type'] == 'response.done': break
                        else:
                            raise RuntimeError('Unexpected websocket termination')
                fields = ('origin', 'stage', 'llm_first_token_ms', 'llm_first_content_ms',
                          'first_phrase_ready_ms', 'tts_first_request_duration_ms',
                          'first_audio_ms', 'llm_done_ms', 'completed_ms',
                          'audio_duration_ms', 'audio_gap_ms', 'reply_chars')
                counts.update({key: engine.last_turn[key] for key in fields if key in engine.last_turn})
                # Only our fixed, non-user conversation is ever submitted. Never emit secrets or responses.
                if engine.last_turn.get('error'): counts['error'] = engine.last_turn['error']
                result['turns'].append(counts)

            await ws.send_json({'type': 'send-text', 'data': {'content': '你好，这是语音链路测试，请简短回答。'}})
            await response()
            for _ in range(100):
                if session.followup.armed: break
                await asyncio.sleep(.01)
            if session.followup.armed:
                session.audio_play_until = 0
                session.followup.last = time.monotonic() - 4000
                await session.followup.tick()
                if session.followup.task:
                    await response()
                    await session.followup.task
            result['saved_user_turns'] = engine.archive.status('local_ani')['saved_turns']
            result['user_messages'] = sum(x['role'] == 'user' for x in session.history)
            result['followup_attempts'] = session.followup.attempts
            await ws.close()
    output = BASE / 'native_runtime/followup-live-20261114.json'
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    asyncio.run(main())
