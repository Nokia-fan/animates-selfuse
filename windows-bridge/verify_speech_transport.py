"""Metadata-only live health sampling; no microphone capture or model request."""
import asyncio
from datetime import datetime
import json
from pathlib import Path
import time
import aiohttp


async def main():
    base='http://127.0.0.1:18081'
    async with aiohttp.ClientSession() as http:
        async def snapshot():
            async with http.get(base+'/health') as response:d=await response.json()
            return {'sampled_at':time.time(),'connected_clients':d['connected_clients'],
                    'input_stats':{k:d['input_stats'][k] for k in ('message_frames','audio_frames','invalid_frames')},
                    'sessions':[{k:s.get(k) for k in ('character','connected_at','last_received_at','heartbeat_seconds')} for s in d['sessions']]}
        before=await snapshot()
        await asyncio.sleep(3)
        after=await snapshot()
        async with http.ws_connect(base+'/ws',autoping=False) as ws:
            await ws.ping(b'local-health-probe')
            transport=False
            while not transport:
                msg=await ws.receive(timeout=3)
                transport=msg.type==aiohttp.WSMsgType.PONG and msg.data==b'local-health-probe'
            await ws.send_json({'type':'ping'})
            application=False
            while not application:
                msg=await ws.receive(timeout=3)
                application=msg.type==aiohttp.WSMsgType.TEXT and json.loads(msg.data).get('type')=='pong'
    evidence={'method':'Existing native client metadata sampled twice, plus separate loopback probe connection. No spoken/text turn or external API request.',
              'before':before,'after':after,'probe_transport_pong':transport,'probe_application_pong':application,
              'native_receive_frames_increased':after['input_stats']['audio_frames']>before['input_stats']['audio_frames'] or after['input_stats']['message_frames']>before['input_stats']['message_frames'],
              'limits':'Probe pongs do not prove native peer playback; client traffic proves inbound activity, not long-term stability or speaker experience.'}
    path=Path(__file__).parent.parent/'outputs/20261113/character-recovery'/('speech-transport-'+datetime.now().strftime('%Y%m%d-%H%M%S')+'.json')
    path.write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
    print(path)
    print(json.dumps(evidence,ensure_ascii=False))


if __name__=='__main__':asyncio.run(main())
