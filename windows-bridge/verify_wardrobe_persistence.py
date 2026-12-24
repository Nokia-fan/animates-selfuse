"""Verify original PlayerPrefs through character reload and actual app restart."""
import asyncio
import datetime
import json
from pathlib import Path
import sys
import aiohttp

BASE=Path(__file__).parent


async def main():
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=45)) as http:
        async def api(path,payload=None):
            async with http.request('GET' if payload is None else 'POST','http://127.0.0.1:18081/api/local/'+path,json=payload,headers={'X-Animates-Console':'1'}) as r:
                data=await r.json()
                if r.status!=200:raise RuntimeError(data.get('error',r.status))
                return data
        async def ready(character):
            for _ in range(150):
                s=(await api('wardrobe'))['state']
                if s.get('ready') and s.get('character')==character and not s.get('busy'):return s
                await asyncio.sleep(.1)
            raise RuntimeError('role restore timeout')
        def matches(state,expected):
            assert all(state[k]==expected[k] for k in ('cloth','hair','color')) and state['saved']
            assert state['material_colors'] and all(c==expected['color'] for c in state['material_colors'])
        if len(sys.argv)==1:
            await api('native-action',{'action':'character','value':'local_ani'});await ready('local_ani')
            catalog=(await api('wardrobe'))['characters']['local_ani']
            expected={'character':'local_ani','cloth':catalog['cloth'][1]['id'],'hair':catalog['hair'][1]['id'],'color':'#96B8D9'}
            result=await api('wardrobe',expected);matches(result['state'],expected)
            await api('native-action',{'action':'character','value':'local_mika'});await ready('local_mika')
            await api('native-action',{'action':'character','value':'local_ani'})
            state=await ready('local_ani');matches(state,expected)
            path=BASE/'native_runtime'/('wardrobe-persistence-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.json')
            path.write_text(json.dumps({'expected':expected,'character_reload':state,'restart_verified':False},ensure_ascii=False,indent=2),encoding='utf-8')
            print(json.dumps({'evidence':str(path),'character_reload_verified':True,'ready_for_actual_restart':True}))
        else:
            path=Path(sys.argv[1]);data=json.loads(path.read_text(encoding='utf-8'))
            state=await ready('local_ani');matches(state,data['expected'])
            data.update(restart_verified=True,after_restart=state)
            reset=await api('wardrobe',{'character':'local_ani','reset':True})
            assert reset['completed'] and not reset['state']['saved']
            assert reset['state']['cloth']==reset['state']['default_cloth'] and reset['state']['hair']==reset['state']['default_hair']
            data['defaults_restored']=reset['state']
            path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
            print(json.dumps({'evidence':str(path),'restart_verified':True,'defaults_restored':True}))


if __name__=='__main__':asyncio.run(main())
