"""Bounded probe through the already running native client's real bridge session.

Changes only follow-up fields temporarily, restores them in finally, never dumps
configuration, messages or model output. Uses at most one follow-up attempt for
the fixed submitted user turn; Windows user activity may legitimately prevent it.
"""
import asyncio
import datetime
import json
from pathlib import Path
import time
import aiohttp

BASE = Path(__file__).parent
URL = 'http://127.0.0.1:18081'
HEADERS = {'X-Animates-Console': '1'}


async def main():
    result = {'scope': 'real running bridge and original Unity client; no acoustic listening',
              'samples': [], 'speech_done_receipts': [], 'settings_restored': False}
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=40)) as http:
        async def get(path):
            async with http.get(URL + path) as r:
                r.raise_for_status()
                return await r.json()

        async def post(path, data):
            async with http.post(URL + path, json=data, headers=HEADERS) as r:
                r.raise_for_status()
                return await r.json()

        original = await get('/api/local/config')
        keys = ('followup_enabled', 'followup_delay_seconds', 'followup_max_attempts')
        original = {k: original[k] for k in keys}
        temporary = dict(zip(keys, (True, 10, 1)))
        health = await get('/health')
        sessions = health['sessions']
        if len(sessions) != 1 or sessions[0]['busy'] or sessions[0]['queued']:
            raise RuntimeError('Expected one idle native session; no message sent')
        sid = sessions[0]['id']
        result['character'] = sessions[0]['character']
        result['before_message_frames'] = health['input_stats']['message_frames']
        last_id = health['last_turn'].get('id')
        turn_ids = set()
        started = time.monotonic()
        try:
            await post('/api/local/config', temporary)
            await post('/console/chat', {'session': sid, 'text': '这是一条客户端链路测试。请先只回复“准备好了”。稍后我安静时，你可以再问我是否继续测试。'})
            deadline = time.monotonic() + 85
            user_finished = False
            while time.monotonic() < deadline:
                h = await get('/health')
                if not any(s['id'] == sid for s in h['sessions']):
                    result['session_disconnected'] = True
                    break
                turn = h['last_turn']
                if h['input_stats']['last_event'] == 'character.speech.done':
                    receipt = {'after_ms': round((time.monotonic()-started)*1000), 'frames': h['input_stats']['message_frames']}
                    if not result['speech_done_receipts'] or result['speech_done_receipts'][-1]['frames'] != receipt['frames']:
                        result['speech_done_receipts'].append(receipt)
                if turn.get('id') != last_id and turn.get('stage') in ('audio_sent', 'text_done', 'failed', 'skipped', 'cancelled') and turn.get('id') not in turn_ids:
                    turn_ids.add(turn['id'])
                    fields = ('origin', 'stage', 'llm_first_token_ms', 'llm_first_content_ms', 'first_phrase_ready_ms',
                              'tts_first_request_duration_ms', 'first_audio_ms', 'completed_ms', 'audio_duration_ms', 'audio_gap_ms', 'reply_chars', 'error')
                    result['samples'].append({k: turn[k] for k in fields if k in turn})
                    if turn.get('origin') == 'user':
                        user_finished = True
                        if turn['stage'] not in ('audio_sent', 'text_done'): break
                    elif turn.get('origin') == 'followup':
                        await asyncio.sleep(1)
                        break
                if time.monotonic() - started > 45 and not user_finished:
                    result['user_turn_timeout'] = True
                    break
                await asyncio.sleep(.15)
            h = await get('/health')
            result['connected_clients'] = h['connected_clients']
            result['after_message_frames'] = h['input_stats']['message_frames']
            result['last_input_event'] = h['input_stats']['last_event']
            result['followup'] = [s['followup'] for s in h['sessions'] if s['id'] == sid]
            snapshot = json.loads((BASE/'mod_runtime/native-state.json').read_text(encoding='utf-8-sig'))
            result['native_state'] = {k: snapshot[k] for k in ('scene', 'scene_initialized', 'activity_state', 'view_mode', 'window')}
        finally:
            current = await get('/api/local/config')
            if all(current[k] == temporary[k] for k in keys):
                await post('/api/local/config', original)
                current = await get('/api/local/config')
                result['settings_restored'] = all(current[k] == original[k] for k in keys)
            else:
                result['concurrent_setting_change_preserved'] = True
            result['elapsed_seconds'] = round(time.monotonic()-started, 2)
            stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
            path = BASE/'native_runtime'/('followup-runtime-probe-'+stamp+'.json')
            path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
            print(json.dumps({'evidence': str(path), **result}, ensure_ascii=False))


if __name__ == '__main__':
    asyncio.run(main())
