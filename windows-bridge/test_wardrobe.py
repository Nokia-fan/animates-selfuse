import asyncio
from datetime import datetime,timezone,timedelta
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from wardrobe import WardrobeControl,catalog,validate_change


class Validation(unittest.TestCase):
    def test_catalog_has_only_confirmed_local_choices_enabled(self):
        data=catalog()
        self.assertEqual(len(data),8)
        self.assertEqual(sum(x['available'] for d in data.values() for x in d['cloth']),12)
        self.assertEqual(sum(x['available'] for d in data.values() for x in d['hair']),8)
        self.assertFalse(data['local_nixie']['cloth'][1]['available'])

    def test_foreign_missing_color_and_unknown_fields_rejected(self):
        data=catalog();cloth=data['local_ani']['cloth'][0]['id']
        invalid=[{'character':'yuki_01','cloth':cloth},
                 {'character':'local_nixie','cloth':data['local_nixie']['cloth'][1]['id']},
                 {'character':'local_ani','color':'red'},
                 {'character':'local_ani','reset':True,'cloth':cloth},
                 {'character':'local_ani','reset':'yes'},
                 {'character':'local_ani','script':'x'}, {'character':'local_ani'}]
        for payload in invalid:
            with self.subTest(payload=payload),self.assertRaises(ValueError):validate_change(payload,data)


class Commands(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp=tempfile.TemporaryDirectory();self.path=Path(self.temp.name)
        self.control=WardrobeControl(SimpleNamespace(directory=self.path,lock=asyncio.Lock()))
        self.payload={'character':'local_ani','cloth':catalog()['local_ani']['cloth'][0]['id']}
        self.write_state()

    def write_state(self,**extra):
        state={'ready':True,'scene':'Ani','busy':False,'color_supported':False,'at':datetime.now(timezone.utc).isoformat(),**extra}
        (self.path/'wardrobe-state.json').write_text(json.dumps(state),encoding='utf-8')

    async def asyncTearDown(self):self.temp.cleanup()

    async def wait_command(self):
        for _ in range(100):
            if (self.path/'wardrobe-command.json').exists():return json.loads((self.path/'wardrobe-command.json').read_text())
            await asyncio.sleep(.01)
        raise AssertionError('command not written')

    async def test_stale_state_scene_change_and_unsupported_color_fail_before_dispatch(self):
        for extra in [{'at':(datetime.now(timezone.utc)-timedelta(seconds=9)).isoformat()}, {'scene':'Mika'}, {'busy':True}]:
            self.write_state(**extra)
            with self.assertRaises(ValueError):await self.control.execute(self.payload)
            self.assertFalse((self.path/'wardrobe-command.json').exists())
        self.write_state()
        with self.assertRaises(ValueError):await self.control.execute({'character':'local_ani','color':'#ff0000'})

    async def test_only_matching_completed_receipt_reports_success(self):
        task=asyncio.create_task(self.control.execute(self.payload))
        command=await self.wait_command()
        (self.path/'wardrobe-result.json').write_text(json.dumps({'id':'old','completed':True}),encoding='utf-8')
        await asyncio.sleep(.15);self.assertFalse(task.done())
        (self.path/'wardrobe-result.json').write_text(json.dumps({'id':command['id'],'completed':True,'state':{'cloth':self.payload['cloth']}}),encoding='utf-8')
        result=await task;self.assertTrue(result['completed'])

    async def test_failure_is_not_empty_success(self):
        task=asyncio.create_task(self.control.execute(self.payload));command=await self.wait_command()
        (self.path/'wardrobe-result.json').write_text(json.dumps({'id':command['id'],'completed':False,'error':'load failed'}),encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'load failed'):await task

    async def test_timeout_cancel_is_identity_bound_and_does_not_remove_new_command(self):
        task=asyncio.create_task(self.control.execute(self.payload,timeout=.15));command=await self.wait_command()
        (self.path/'wardrobe-command.json').write_text(json.dumps({'id':'next-command'}),encoding='utf-8')
        with self.assertRaises(TimeoutError):await task
        self.assertEqual((self.path/'wardrobe-cancel.txt').read_text(),command['id'])
        self.assertEqual(json.loads((self.path/'wardrobe-command.json').read_text())['id'],'next-command')


if __name__=='__main__':unittest.main()
