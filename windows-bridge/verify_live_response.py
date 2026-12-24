"""Two explicitly labeled live fixtures; persist timing only, never transcripts."""
import asyncio
import json
from pathlib import Path
import time
import aiohttp


async def main():
    base='http://127.0.0.1:18081';records=[]
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as http:
        async def status():
            async with http.get(base+'/health') as r:return await r.json()
        start=await status()
        if start['connected_clients']!=1 or any(s['busy'] for s in start['sessions']):raise RuntimeError('Conversation busy; no fixture submitted')
        fixtures=['这是一条功能测试消息，请用一句简短的问候回答。','这是一条情绪测试：请用开心的语气祝贺我完成测试，简短一句即可。']
        for text in fixtures:
            before=(await status())['last_turn'].get('id')
            async with http.post(base+'/console/chat',headers={'X-Animates-Console':'1'},json={'text':text}) as r:
                assert r.status==202
            deadline=time.monotonic()+90
            while time.monotonic()<deadline:
                s=await status();turn=s['last_turn']
                if turn.get('id')!=before and turn.get('stage') in ('audio_sent','text_done','failed'):
                    records.append(turn);print(json.dumps(turn,ensure_ascii=False),flush=True);break
                await asyncio.sleep(.3)
            else:raise TimeoutError('Live fixture did not complete')
            await asyncio.sleep(2)
    result={'method':'Actual configured upstream model -> Windows TTS -> connected original Unity client. Fixed testing messages, metrics only. Speaker/listening quality not accepted.','turns':records}
    path=Path(__file__).parent.parent/'outputs/20261113/character-recovery/live-response-feature-closure.json'
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')


if __name__=='__main__':asyncio.run(main())
