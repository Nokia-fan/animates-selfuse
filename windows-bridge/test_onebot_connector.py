import asyncio
import hashlib
import hmac
import json
from pathlib import Path
import tempfile
import time
import unittest
from aiohttp import web
from aiohttp.test_utils import TestClient,TestServer
from bridge_http import create_app,ENGINE
from bridge_settings import Settings,ConfigError


class OneBotTests(unittest.IsolatedAsyncioTestCase):
    async def test_signed_private_event_model_reply_dedupe_and_isolation(self):
        with tempfile.TemporaryDirectory() as d:
            sent=[];ready=asyncio.Event();captured=[]
            async def send(request):
                self.assertEqual(request.headers['Authorization'],'Bearer mock-key')
                body=await request.json();sent.append(body);ready.set()
                return web.json_response({'status':'ok','retcode':0,'data':{'message_id':1}})
            provider=web.Application();provider.router.add_post('/send_private_msg',send)
            server=TestServer(provider);await server.start_server()
            settings=Settings(Path(d)/'c.json')
            settings.update({'qq_enabled':True,'qq_api_base':str(server.make_url('/')).rstrip('/'),'qq_api_key':'mock-key','qq_event_api_key':'fixture-event-secret','qq_allowed_users':['10']})
            self.assertNotIn('mock-key',json.dumps(settings.public()))
            self.assertNotIn('fixture-event-secret',json.dumps(settings.public()))
            app=create_app(settings)
            async def chunks(cfg,messages):captured.append(messages);yield '[CQ:at,qq=all]纯文本'
            app[ENGINE].model_chunks=chunks
            client=TestClient(TestServer(app));await client.start_server()
            event={'post_type':'message','message_type':'private','message_id':1,'time':int(time.time()),'self_id':99,'user_id':10,'message':[{'type':'text','data':{'text':'fixture'}}]}
            async def submit(event,valid=True):
                data=json.dumps(event).encode();sig='sha1='+hmac.new(b'fixture-event-secret',data,hashlib.sha1).hexdigest()
                return await client.post('/api/integrations/onebot/events',data=data,headers={'X-Signature':sig if valid else 'wrong','Content-Type':'application/json'})
            try:
                self.assertEqual((await submit(event,False)).status,401)
                self.assertTrue((await(await submit(event)).json())['accepted'])
                await asyncio.wait_for(ready.wait(),3)
                self.assertFalse((await(await submit(event)).json())['accepted'])
                self.assertFalse((await(await submit({**event,'message_id':2,'user_id':20})).json())['accepted'])
                self.assertFalse((await(await submit({**event,'message_id':3,'message_type':'group'})).json())['accepted'])
                self.assertEqual(len(captured),1);self.assertEqual(len(sent),1)
                self.assertEqual(sent[0]['message'][0]['type'],'text')
                self.assertEqual(sent[0]['user_id'],10)
                self.assertEqual(app[ENGINE].qq.state['replied'],1)
                # A fresh connector retains receipts, without retaining chat text.
                from onebot_connector import OneBotConnector
                fresh=OneBotConnector(app[ENGINE]);self.assertFalse(fresh.accept(json.dumps(event).encode(),'sha1='+hmac.new(b'fixture-event-secret',json.dumps(event).encode(),hashlib.sha1).hexdigest()))
            finally:await client.close();await server.close()

    async def test_configuration_requires_explicit_scope_and_signed_events(self):
        with tempfile.TemporaryDirectory() as d:
            settings=Settings(Path(d)/'c.json')
            for change in ({'qq_enabled':True},{'qq_api_base':'http://remote.example'},{'qq_allowed_users':['invalid']}):
                with self.assertRaises(ConfigError):settings.update(change)


if __name__=='__main__':unittest.main()
