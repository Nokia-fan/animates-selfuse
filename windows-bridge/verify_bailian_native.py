"""One explicitly labeled speech check on the actual connected Windows client."""
import asyncio
import datetime
import json
from pathlib import Path
import time
import urllib.request

WORK=Path(__file__).resolve().parent


def request(path,body=None):
    req=urllib.request.Request('http://127.0.0.1:18081'+path,
        data=json.dumps(body).encode() if body is not None else None,
        headers={'Content-Type':'application/json','X-Animates-Console':'1'})
    with urllib.request.urlopen(req,timeout=5) as response:return json.load(response)


async def main():
    before=request('/health')
    if len(before['sessions'])!=1 or before['sessions'][0]['busy']:raise RuntimeError('Native client missing or busy; no test submitted')
    receipt=request('/console/chat',{'session':before['sessions'][0]['id'],
        'text':'接口连通性测试，不是用户个人资料，无需记忆。请只回答：你好，语音接入成功。'})
    result={'scope':'one labeled test turn in production archive; actual existing LLM + Bailian TTS + original Windows websocket',
        'submitted':receipt['queued'],'native_listening_and_visual_lips_verified':False}
    end=time.monotonic()+100
    while time.monotonic()<end:
        health=request('/health');record=health['last_turn']
        if record.get('id')!=before['last_turn'].get('id') and record.get('stage') in ('audio_sent','failed','cancelled'):
            fields=('stage','model','tts_provider','tts_actual_provider','llm_first_token_ms','llm_done_ms','tts_first_request_duration_ms',
                'first_audio_ms','audio_duration_ms','completed_ms','memory_requested','error')
            result['turn']={k:record[k] for k in fields if k in record}
            result['passed']=record.get('stage')=='audio_sent' and record.get('tts_actual_provider')=='bailian'
            break
        await asyncio.sleep(.3)
    else:result['passed']=False;result['failure']='Native turn did not finish within 100 seconds'
    result['checked_at']=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec='seconds')
    path=WORK/'native_runtime/bailian-native-20261116.json'
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))


if __name__=='__main__':asyncio.run(main())
