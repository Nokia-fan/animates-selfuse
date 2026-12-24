"""One labeled fixed request on the actual client, preserving current model."""
import asyncio
import datetime
import json
from pathlib import Path
import time
import urllib.request

WORK=Path(__file__).resolve().parent


def request(path,body=None):
    req=urllib.request.Request('http://127.0.0.1:18081'+path,data=json.dumps(body).encode() if body is not None else None,
        headers={'Content-Type':'application/json','X-Animates-Console':'1'})
    with urllib.request.urlopen(req,timeout=5) as response:return json.load(response)


async def main():
    initial=request('/health');result={'scope':'one labeled fixed test in production archive, unchanged configured model and actual native websocket; no microphone recording started by test'}
    if not initial['sessions'] or request('/api/local/memory-pipeline?character=local_ani')['foreground_busy']:
        raise RuntimeError('Native client missing or busy; no test sent')
    receipt=request('/console/chat',{'session':initial['sessions'][0]['id'],'text':'接口修复测试，不是用户个人资料，无需记忆。请只回答：语音已经恢复。'})
    result['submitted']=receipt['queued'];end=time.monotonic()+95
    while time.monotonic()<end:
        record=request('/health')['last_turn']
        if record.get('id')!=initial['last_turn'].get('id') and record.get('stage') in ('audio_sent','failed','cancelled'):
            result['turn']={k:v for k,v in record.items() if k in ('stage','model','tts_actual_provider','llm_first_token_ms','tts_first_request_duration_ms','first_audio_ms','completed_ms','memory_requested','error')}
            result['passed']=record['stage']=='audio_sent' and record.get('tts_actual_provider')=='bailian';break
        await asyncio.sleep(.3)
    else:result['passed']=False;result['failure']='Reply check timed out'
    stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
    folder=WORK/('voice-reply-'+stamp);folder.mkdir()
    (folder/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (WORK/'native_runtime/voice-reply-path.txt').write_text(str(folder),encoding='utf-8')
    print(json.dumps({'folder':str(folder),**result},ensure_ascii=False))


if __name__=='__main__':asyncio.run(main())
