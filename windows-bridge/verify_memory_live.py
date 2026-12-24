"""Bounded real-provider memory/diary tests on invented, isolated local records."""
import asyncio
import datetime
import json
from pathlib import Path
import time
import aiohttp
from aiohttp import WSMsgType
from aiohttp.test_utils import TestClient,TestServer
from bridge_settings import Settings,validate
from bridge_http import create_app,ENGINE,STORE

BASE=Path(__file__).parent


async def main():
    folder=BASE/('memory-live-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
    folder.mkdir(exist_ok=False)
    settings=Settings(folder/'config-not-written.json')
    real=Settings(BASE/'bridge_config.json')
    settings.values=validate({**real.values,'tts_enabled':False,'stt_enabled':False,'emotion_enabled':False,
        'include_local_context':False,'summary_send_to_api':False,'llm_memory_enabled':True,
        'diary_daily_enabled':False,'followup_enabled':False,'telegram_enabled':False,'qq_enabled':False,
        'auto_reflection':False,'memory_pipeline_enabled':False,'vision_enabled':False,
        'llm_timeout':45,'max_tokens':256})
    result={'scope':'invented records in isolated database, real configured provider; no production record uploaded',
            'model':settings.values['llm_model'],'calls':[],'checks':{}}
    app=create_app(settings);engine=app[ENGINE];store=app[STORE]
    original=engine._model_chunks;label='initial'
    async def counted(cfg,messages):
        if len(result['calls'])>=7:raise RuntimeError('Probe model request cap reached')
        record={'stage':label,'tools_advertised':bool(cfg.get('_advertise_memory_tool')),'max_tokens':cfg['max_tokens']}
        result['calls'].append(record);start=time.monotonic()
        try:
            async for chunk in original(cfg,messages):yield chunk
            record['ok']=True
        except Exception as exc:
            record['ok']=False;record['error_type']=type(exc).__name__
            if type(exc).__name__=='ProviderError':record['error']=str(exc)
            raise
        finally:record['ms']=round((time.monotonic()-start)*1000)
    engine._model_chunks=counted
    try:
        async with TestClient(TestServer(app)) as client:
            engine.memory_worker.cancel();await asyncio.gather(engine.memory_worker,return_exceptions=True);engine.memory_worker=None
            async with client.ws_connect('/ws?character=local_ani') as ws:
                session=next(iter(engine.sessions.values()))
                async def turn(text):
                    await ws.send_json({'type':'send-text','data':{'content':text}})
                    async with asyncio.timeout(100):
                        while True:
                            message=await ws.receive()
                            if message.type==WSMsgType.TEXT and json.loads(message.data)['type']=='response.done':break
                            if message.type not in (WSMsgType.TEXT,WSMsgType.BINARY):raise RuntimeError('Websocket closed')
                    await asyncio.sleep(.05)
                    if engine.last_turn['stage']!='text_done':raise RuntimeError('Chat failed: '+engine.last_turn.get('error',engine.last_turn['stage']))
                label='chat_auto_tool'
                await turn('这是虚构测试资料：请叫我小岚。我只喝无糖茶，以后推荐饮料请记住这个偏好。')
                result['checks']['llm_auto_requested_memory']=bool(engine.last_turn.get('memory_requested'))
                if not result['checks']['llm_auto_requested_memory']:raise RuntimeError('Provider did not choose the memory tool')
                label='background_memory'
                result['checks']['scheduler_ran_memory']=bool(await engine.memory_tick())
                entries=store.entries('memory','local_ani')
                summary=engine.archive.summary('local_ani')
                result['checks'].update(memory_saved=bool(entries),summary_saved=bool(summary),
                    memory_not_diary=not store.entries('diary','local_ani'),
                    memory_local_only=all(not x['send_to_api'] for x in entries),
                    summary_unapproved_hidden=not engine.archive.shared_summary('local_ani'))
                if not entries or not summary:raise RuntimeError('Memory job failed to commit')
                print(json.dumps({'stage':'memory','checks':result['checks']},ensure_ascii=False),flush=True)
                tz=datetime.timezone(datetime.timedelta(hours=8));today=datetime.datetime.now(tz).date();yesterday=today-datetime.timedelta(days=1)
                created=datetime.datetime.combine(yesterday,datetime.time(18),tzinfo=tz).timestamp()
                engine.archive.append('local_mika','今天完成了一幅水彩画，心情很好。','我很高兴与你分享这个进展。',created)
                engine.archive.append('local_mika','今天讨论了骑车计划。','我们商量了明天出发的时间。',created+60)
                engine.archive.append('local_mika','今天洗衣服。','好的。')
                settings.values.update(llm_memory_enabled=False,diary_daily_enabled=True)
                before=datetime.datetime.combine(today,datetime.time(1,59),tzinfo=tz).timestamp()
                engine.archive.schedule_policy(settings.values,before)
                with store.connect() as db:before_count=db.execute("SELECT count(*) FROM chat_jobs WHERE kind='diary'").fetchone()[0]
                engine.archive.schedule_policy(settings.values,before+60)
                label='daily_diary'
                await engine.archive.process_one(engine,['diary'])
                diary=store.entries('diary','local_mika')
                result['checks'].update(no_diary_before_schedule=before_count==0,diary_saved=bool(diary),
                    diary_not_memory=not store.entries('memory','local_mika'),
                    diary_local_only=all(not x['send_to_api'] for x in diary),
                    diary_dated_previous_day=bool(diary) and diary[0]['title'].startswith(yesterday.isoformat()))
                if not diary:raise RuntimeError('Daily diary job failed to commit')
                with store.connect() as db:done=db.execute("SELECT count(*) FROM chat_jobs WHERE kind='diary' AND state='done'").fetchone()[0]
                engine.archive.schedule_policy(settings.values,before+120)
                with store.connect() as db:total=db.execute("SELECT count(*) FROM chat_jobs WHERE kind='diary'").fetchone()[0]
                result['checks']['diary_no_repeat_same_day']=done==total==1
                label='approved_summary_recall'
                preview=engine.archive.preview('local_ani');assert engine.archive.approve('local_ani',preview['digest'])
                settings.values.update(diary_daily_enabled=False,include_local_context=True,summary_send_to_api=True)
                session.history=[]
                await turn('按你保留的摘要，我喝茶时要加糖吗？')
                reply=session.history[-1]['content']
                result['checks']['approved_summary_recall']=any(x in reply for x in ('无糖','不加糖','不要加糖','不需要加糖','不应加糖','unsweetened'))
                with store.connect() as db:
                    result['jobs']=[dict(r) for r in db.execute('SELECT kind,state,attempts FROM chat_jobs')]
                result['passed']=all(result['checks'].values())
    except Exception as exc:
        result['passed']=False;result['failure']=str(exc) if isinstance(exc,RuntimeError) else type(exc).__name__
    finally:
        (folder/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(json.dumps({'evidence':str(folder/'verification.json'),**result},ensure_ascii=False),flush=True)


if __name__=='__main__':asyncio.run(main())
