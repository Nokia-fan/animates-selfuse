"""Real Bailian TTS->ASR using a fixed synthetic phrase only. Never logs credentials."""
from pathlib import Path
import array,asyncio,base64,datetime,hashlib,inspect,json,sys,time,uuid,wave
import websockets
ROOT=Path(__file__).resolve().parents[1]
TEXT='这是手机语音连接测试。现在开始检查语音识别。'
class ServiceError(Exception):
    def __init__(self,code):self.code=code
def event(kind,**data):return json.dumps({'event_id':'event_'+uuid.uuid4().hex,'type':kind,**data},ensure_ascii=False)
def connection(cfg,kind):
    endpoint=cfg[kind];url=endpoint['base']+'?model='+endpoint['model'];headers={'Authorization':'Bearer '+cfg['api_key'],'OpenAI-Beta':'realtime=v1'}
    keyword='additional_headers' if 'additional_headers' in inspect.signature(websockets.connect).parameters else 'extra_headers'
    return websockets.connect(url,**{keyword:headers},open_timeout=15,close_timeout=3,max_size=4*1024*1024,max_queue=16)
async def receive(ws):
    message=json.loads(await asyncio.wait_for(ws.recv(),20))
    if message.get('type')=='error':raise ServiceError(str(message.get('error',{}).get('code','service_error')))
    return message
async def wait_for(ws,kind):
    for _ in range(100):
        message=await receive(ws)
        if message.get('type')==kind:return message
    raise ServiceError('unexpected_event_sequence')
async def tts(cfg,out):
    start=time.monotonic();pcm=bytearray();first=None;chunks=0
    async with connection(cfg,'tts') as ws:
        await wait_for(ws,'session.created');await ws.send(event('session.update',session={'voice':cfg['tts']['voice'],'mode':'commit','language_type':'Chinese','response_format':'pcm','sample_rate':24000}));await wait_for(ws,'session.updated')
        submitted=time.monotonic();await ws.send(event('input_text_buffer.append',text=TEXT));await ws.send(event('input_text_buffer.commit'))
        for _ in range(2000):
            message=await receive(ws);kind=message.get('type')
            if kind=='response.audio.delta':
                if first is None:first=time.monotonic()-submitted
                block=base64.b64decode(message['delta'],validate=True);pcm.extend(block);chunks+=1
                if len(pcm)>24000*2*60:raise ServiceError('audio_output_limit')
            elif kind=='response.done':break
        else:raise ServiceError('missing_response_done')
        await ws.send(event('session.finish'));await wait_for(ws,'session.finished')
    assert pcm and len(pcm)%2==0
    with wave.open(str(out/'bailian-fixed-tts.wav'),'wb') as wav:wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(24000);wav.writeframes(pcm)
    return bytes(pcm),{'passed':True,'model':cfg['tts']['model'],'voice':cfg['tts']['voice'],'sample_rate':24000,'channels':1,'sample_width':2,'pcm_bytes':len(pcm),'chunks':chunks,'first_audio_seconds':round(first,3),'total_seconds':round(time.monotonic()-start,3),'audio_seconds':round(len(pcm)/48000,3)}
def resample_to_16k(pcm):
    samples=array.array('h');samples.frombytes(pcm)
    if sys.byteorder!='little':samples.byteswap()
    result=array.array('h')
    for i in range(len(samples)*2//3):
        position=i*1.5;left=int(position);fraction=position-left;right=min(left+1,len(samples)-1);result.append(round(samples[left]*(1-fraction)+samples[right]*fraction))
    if sys.byteorder!='little':result.byteswap()
    return result.tobytes()
async def asr(cfg,pcm):
    start=time.monotonic();transcript='';completed=False
    async with connection(cfg,'stt') as ws:
        await wait_for(ws,'session.created');await ws.send(event('session.update',session={'modalities':['text'],'input_audio_format':'pcm','sample_rate':16000,'input_audio_transcription':{'language':'zh'},'turn_detection':None}));await wait_for(ws,'session.updated')
        for offset in range(0,len(pcm),3200):
            await ws.send(event('input_audio_buffer.append',audio=base64.b64encode(pcm[offset:offset+3200]).decode('ascii')));await asyncio.sleep(0.1)
        await ws.send(event('input_audio_buffer.commit'))
        for _ in range(200):
            message=await receive(ws)
            if message.get('type')=='conversation.item.input_audio_transcription.completed':transcript=message.get('transcript','');completed=True;break
        if not completed:raise ServiceError('transcription_not_completed')
        await ws.send(event('session.finish'));await wait_for(ws,'session.finished')
    matched='手机语音连接测试' in transcript and '语音识别' in transcript
    return {'passed':matched,'model':cfg['stt']['model'],'sample_rate':16000,'pcm_bytes':len(pcm),'fixed_phrase_transcript':transcript,'expected_fixture_match':matched,'total_seconds':round(time.monotonic()-start,3)}
async def main():
    cfg=json.loads((ROOT/'private/aliyun-speech-20261116.json').read_text(encoding='utf-8'));out=ROOT/'evidence'/('aliyun-speech-20261116-'+datetime.datetime.now().strftime('%H%M%S'));out.mkdir(parents=True)
    report={'date':'2026-11-16','provider':'aliyun_bailian','region':cfg['region'],'fixed_synthetic_phrase_only':True,'human_microphone':False,'android_device_verified':False,'key_in_report':False,'source':'host_python_websocket_protocol_probe','passed':False}
    try:
        pcm,report['tts']=await asyncio.wait_for(tts(cfg,out),60);report['stt']=await asyncio.wait_for(asr(cfg,resample_to_16k(pcm)),60);report['passed']=report['tts']['passed'] and report['stt']['passed'];report['wav_sha256']=hashlib.sha256((out/'bailian-fixed-tts.wav').read_bytes()).hexdigest()
    except Exception as exc:
        report['failure_class']=type(exc).__name__
        if isinstance(exc,ServiceError):report['service_error_code']=exc.code.replace(cfg['api_key'],'[redacted]')[:100]
        response=getattr(exc,'response',None);status=getattr(response,'status_code',None)
        if status:report['http_status']=status
    (out/'results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'passed':report['passed'],'evidence':str(out),'failure_class':report.get('failure_class'),'service_error_code':report.get('service_error_code')},ensure_ascii=False),flush=True)
    if not report['passed']:raise SystemExit(1)
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');asyncio.run(main())
