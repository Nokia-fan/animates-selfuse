"""Opt-in own-bot private text conversations. No account/OAuth impersonation."""
import asyncio
from collections import OrderedDict
import hashlib
import json
from pathlib import Path
import re
import aiohttp
from conversation_text import plain_text


class TelegramError(Exception):pass


class TelegramConnector:
    def __init__(self,engine,api_base='https://api.telegram.org'):
        self.engine=engine;self.api_base=api_base;self.task=None
        self.state={'stage':'disabled','connected':False,'received':0,'replied':0}
        self.history=OrderedDict();self.identity=None;self.offset=0;self.token_hash=''

    async def close(self):
        if self.task:
            self.task.cancel();await asyncio.gather(self.task,return_exceptions=True);self.task=None
        self.state.update(stage='disabled',connected=False)

    async def restart(self):
        await self.close();self.history.clear();self.identity=None
        if self.engine.settings.values['telegram_enabled']:self.task=asyncio.create_task(self.run())

    async def call(self,method,data,cfg):
        async with self.engine.http.post(self.api_base+'/bot'+cfg['telegram_api_key']+'/'+method,json=data,timeout=aiohttp.ClientTimeout(total=35,sock_connect=8)) as response:
            if response.status!=200:raise TelegramError('Telegram HTTP '+str(response.status)+'；409通常表示已有Webhook或其他轮询进程，不自动删除Webhook。')
            result=await response.json()
            if not result.get('ok'):raise TelegramError('Telegram拒绝请求，请检查机器人配置。')
            return result.get('result')

    @property
    def offset_path(self):return self.engine.settings.path.parent/'mod_runtime/telegram-offset.json'

    def save_offset(self):
        self.offset_path.parent.mkdir(exist_ok=True)
        temp=self.offset_path.with_suffix('.tmp');temp.write_text(json.dumps({'token_hash':self.token_hash,'offset':self.offset}),encoding='utf-8');temp.replace(self.offset_path)

    async def run(self):
        cfg=dict(self.engine.settings.values)
        self.token_hash=hashlib.sha256(cfg['telegram_api_key'].encode()).hexdigest()
        initialized=False
        while True:
            try:
                if not initialized:
                    self.state.update(stage='connecting',connected=False)
                    self.identity=await self.call('getMe',{},cfg)
                    name=self.identity.get('username','')
                    if not re.fullmatch(r'[A-Za-z0-9_]{1,64}',name):raise TelegramError('机器人身份格式无效')
                    try:
                        saved=json.loads(self.offset_path.read_text(encoding='utf-8'))
                        self.offset=int(saved['offset']) if saved['token_hash']==self.token_hash else 0
                    except (OSError,ValueError,KeyError):self.offset=0
                    if not self.offset:
                        old=await self.call('getUpdates',{'offset':-1,'timeout':0,'allowed_updates':['message']},cfg)
                        self.offset=max((u['update_id']+1 for u in old),default=0)
                        self.save_offset()
                    initialized=True
                    self.state.update(stage='polling',connected=True,username=name,error=None)
                updates=await self.call('getUpdates',{'offset':self.offset,'timeout':20,'allowed_updates':['message']},cfg)
                for update in updates:
                    if update['update_id']<self.offset:continue
                    # Persist before external reply: ambiguous send failures are
                    # reported, never retried blindly or replayed after restart.
                    self.offset=update['update_id']+1;self.save_offset()
                    await self.handle(update,dict(self.engine.settings.values))
                self.state.update(stage='polling',connected=True)
                await asyncio.sleep(.05)
            except asyncio.CancelledError:raise
            except Exception as exc:
                message=str(exc) if isinstance(exc,TelegramError) else '连接或模型请求失败：'+type(exc).__name__
                self.state.update(stage='failed',connected=False,error=message)
                await asyncio.sleep(5)

    async def handle(self,update,cfg):
        message=update.get('message',{});chat=message.get('chat',{})
        identifier=str(chat.get('id',''));text=message.get('text')
        if chat.get('type')!='private' or identifier not in cfg['telegram_allowed_chats'] or message.get('from',{}).get('is_bot') or not isinstance(text,str) or not text.strip():return
        if len(text)>8000:return
        self.state['received']+=1;self.state['stage']='replying'
        character=cfg['telegram_character'];key=(self.token_hash,identifier,character)
        history=self.history.pop(key,[]);self.history[key]=history
        while len(self.history)>50:self.history.popitem(last=False)
        # Telegram conversations do not inherit desktop conversations or local
        # diary/memory. Only explicitly enabled persona/style prompt templates.
        context=self.engine.store.prompt_context(character,False) if self.engine.store else ''
        system=cfg['system_prompt']+('\n'+context if context else '')
        messages=[{'role':'system','content':system},*(history[-cfg['context_turns']*2:] if cfg['context_turns'] else []),{'role':'user','content':text}]
        parts=[]
        async for delta in self.engine.model_chunks(cfg,messages):parts.append(delta)
        answer=plain_text(''.join(parts)).strip()
        if not answer:raise TelegramError('模型未返回正文，本次未发送')
        for pos in range(0,len(answer),3500):
            await self.call('sendMessage',{'chat_id':chat['id'],'text':answer[pos:pos+3500]},cfg)
        history.extend([{'role':'user','content':text},{'role':'assistant','content':answer}]);del history[:-60]
        self.state['replied']+=1

    def bots(self):
        if not self.state['connected'] or not self.identity:return []
        return [{'botId':str(self.identity['id']),'botUsername':self.identity['username'],'characterId':self.engine.settings.values['telegram_character'],'status':'active'}]
