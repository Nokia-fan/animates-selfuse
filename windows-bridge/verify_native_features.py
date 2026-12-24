"""Exercise existing role/view callbacks and retain metadata only; restore state."""
import asyncio
import json
from pathlib import Path
import time
import aiohttp
from native_control import VIEWS,CHARACTERS


async def main():
    out=Path(__file__).parent.parent/'outputs/20261113/character-recovery/native-features-smoke.json'
    results={'method':'Original Unity callbacks, actual initialized scene and native window geometry; not visual quality or device tests','roles':[],'views':[]}
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=45)) as http:
        async def get():
            async with http.get('http://127.0.0.1:18081/health') as r:return await r.json()
        async def action(kind,value):
            t=time.perf_counter()
            async with http.post('http://127.0.0.1:18081/api/local/native-action',headers={'X-Animates-Console':'1'},json={'action':kind,'value':value}) as r:
                data=await r.json()
                return {'value':value,'http':r.status,'elapsed_ms':round((time.perf_counter()-t)*1000),**data}
        start=await get()
        assert start['connected_clients']==1 and not start['sessions'][0]['busy'],'Wait until current conversation ends'
        original_role=start['sessions'][0]['character'];original_view=next((k for k,v in VIEWS.items() if v==start['native_state']['view_mode']),'transparent')
        try:
            for role in CHARACTERS:
                result=await action('character',role);results['roles'].append(result)
                out.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
                print(json.dumps({'role':role,'http':result['http'],'scene':result.get('native_state',{}).get('scene'),'ms':result['elapsed_ms']},ensure_ascii=False),flush=True)
                if result['http']!=200:break
                # Give the original socket and GPU scene teardown time between roles.
                await asyncio.sleep(1)
            await action('character',original_role)
            for view in VIEWS:
                result=await action('view',view);results['views'].append(result)
                print(json.dumps({'view':view,'result':result},ensure_ascii=False),flush=True)
                out.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
                await asyncio.sleep(.5)
        finally:
            results['restored_role']=await action('character',original_role)
            results['restored_view']=await action('view',original_view)
            out.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')


if __name__=='__main__':asyncio.run(main())
