"""OneBot v11 signed private text webhook -> own model -> private reply."""
import asyncio
from collections import deque
import hashlib
import hmac
import json
from pathlib import Path
import time
import aiohttp
from telegram_connector import TelegramConnector,TelegramError


class OneBotConnector:
    def __init__(self,engine):
        self.engine=engine;self.task=None;self.queue=asyncio.Queue(maxsize=16)
        self.conversation=TelegramConnector(engine);self.conversation.token_hash='onebot'
        self.conversation.call=self.reply
        self.state={'stage':'disabled','received':0,'replied':0}
        self.seen=deque(maxlen=1000)
        self.path=engine.settings.path.parent/'mod_runtime/qq-receipts.json'
        try:self.seen.extend(json.loads(self.path.read_text(encoding='utf-8'))[-1000:])
        except (OSError,ValueError,TypeError):pass

    async def close(self):
        if self.task:self.task.cancel();await asyncio.gather(self.task,return_exceptions=True);self.task=None
        while not self.queue.empty():self.queue.get_nowait();self.queue.task_done()
        self.conversation.history.clear();self.state['stage']='disabled'

    async def restart(self):
        await self.close()
        if self.engine.settings.values['qq_enabled']:
            self.state['stage']='waiting_events';self.task=asyncio.create_task(self.run())

    async def reply(self,method,data,cfg):
        # Text segments prevent a model response from injecting CQ operations.
        current=cfg['_onebot']
        headers={'Authorization':'Bearer '+current['qq_api_key']} if current['qq_api_key'] else {}
        async with self.engine.http.post(current['qq_api_base']+'/send_private_msg',json={'user_id':data['chat_id'],'message':[{'type':'text','data':{'text':data['text']}}]},headers=headers,timeout=aiohttp.ClientTimeout(total=15,sock_connect=5)) as response:
            if response.status!=200:raise TelegramError('QQ接口返回 HTTP '+str(response.status))
            result=await response.json()
            if result.get('status')!='ok' or result.get('retcode')!=0:raise TelegramError('QQ桥接拒绝发送，本次不自动重试。')
            if not isinstance((result.get('data') or {}).get('message_id'),int):raise TelegramError('QQ桥接未返回发送回执，本次不自动重试。')

    def accept(self,body,signature):
        cfg=self.engine.settings.values
        if not cfg['qq_enabled']:raise ValueError('QQ连接器未启用')
        expected='sha1='+hmac.new(cfg['qq_event_api_key'].encode(),body,hashlib.sha1).hexdigest()
        if not hmac.compare_digest(expected,signature or ''):raise PermissionError('事件签名无效')
        event=json.loads(body)
        if event.get('post_type')!='message' or event.get('message_type')!='private':return False
        user=str(event.get('user_id',''))
        if user not in cfg['qq_allowed_users'] or user==str(event.get('self_id')):return False
        # Require event ids/time for deduplication; reject old replays.
        if not isinstance(event.get('message_id'),int) or not isinstance(event.get('time'),(int,float)) or abs(time.time()-event['time'])>300:return False
        identifier=str(event.get('self_id'))+':'+str(event['message_id'])
        if identifier in self.seen:return False
        parts=event.get('message')
        if isinstance(parts,list):text=''.join(p.get('data',{}).get('text','') for p in parts if p.get('type')=='text')
        elif isinstance(parts,str):
            import re
            text=re.sub(r'\[CQ:[^\]]*\]','',parts)
        else:return False
        if not text.strip() or len(text)>8000:return False
        if self.queue.full():raise ValueError('QQ消息队列已满，请稍后重试')
        self.seen.append(identifier)
        self.path.parent.mkdir(exist_ok=True)
        temp=self.path.with_suffix('.tmp');temp.write_text(json.dumps(list(self.seen)),encoding='utf-8');temp.replace(self.path)
        self.queue.put_nowait({'message':{'chat':{'id':int(user),'type':'private'},'text':text}})
        self.state['received']+=1
        return True

    async def run(self):
        while True:
            event=await self.queue.get()
            try:
                self.state['stage']='replying'
                cfg=dict(self.engine.settings.values)
                adapted={**cfg,'telegram_character':cfg['qq_character'],'telegram_allowed_chats':cfg['qq_allowed_users'],'_onebot':cfg}
                await self.conversation.handle(event,adapted)
                self.state['replied']+=1;self.state.update(stage='waiting_events',error=None)
            except asyncio.CancelledError:raise
            except Exception as exc:self.state.update(stage='failed',error=str(exc) if isinstance(exc,TelegramError) else 'QQ或模型请求失败：'+type(exc).__name__)
            finally:self.queue.task_done()
