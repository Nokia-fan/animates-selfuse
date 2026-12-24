"""Single labeled native-client test. No microphone recording; timings only."""
import asyncio,datetime,json,time
from pathlib import Path
from verify_voice_reply import request
W=Path(__file__).resolve().parent
async def main():
    first=request('/health')
    if not first['sessions'] or request('/api/local/memory-pipeline?character=local_ani')['foreground_busy']:raise RuntimeError('Client missing or busy')
    request('/console/chat',{'session':first['sessions'][0]['id'],'text':'接口流式测试，不是个人资料，无需记忆。请只回答：你好，今天的语音接口测试已经完成。'})
    deadline=time.monotonic()+70;result={'scope':'one labeled fixed request in native client archive; no microphone recording'}
    while time.monotonic()<deadline:
        turn=request('/health')['last_turn']
        if turn.get('id')!=first['last_turn'].get('id') and turn.get('stage') in ('failed','cancelled','audio_sent'):
            fields=['stage','model','llm_first_token_ms','llm_done_ms','first_phrase_ready_ms','tts_first_request_ms','tts_first_provider_pcm_ms',
                'tts_first_chunk_ms','tts_first_request_duration_ms','tts_first_sentence_done_ms','tts_first_session_return_ms','tts_connection','tts_warm_connection',
                'first_audio_ms','playback_buffer_wait_ms','completed_ms','tts_actual_provider','audio_gap_ms','tts_stream_audio']
            result['turn']={k:v for k,v in turn.items() if k in fields}
            result['passed']=turn.get('stage')=='audio_sent' and turn.get('tts_actual_provider')=='bailian' and turn.get('tts_stream_audio') is True
            result['pcm_before_sentence_done']=turn.get('first_audio_ms',10**9)<turn.get('tts_first_sentence_done_ms',0)
            break
        await asyncio.sleep(.25)
    else:result['passed']=False;result['error_type']='TestTimeout'
    folder=W/('stream-native-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));folder.mkdir()
    (folder/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (W/'native_runtime/stream-native-path.txt').write_text(str(folder),encoding='utf-8')
    print(json.dumps({'folder':str(folder),**result},ensure_ascii=False))
if __name__=='__main__':asyncio.run(main())
