"""Exercise original native outfit loading, preserving defaults after each role."""
import asyncio
import datetime
import json
from pathlib import Path
import aiohttp

ROOT=Path(__file__).parent


async def main():
    out=ROOT/'native_runtime'/('wardrobe-live-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.json')
    report={'scope':'original client IDs, meshes, materials and persistence; not human visual quality','roles':[]}
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=45)) as http:
        async def api(path,payload=None):
            async with http.request('GET' if payload is None else 'POST','http://127.0.0.1:18081/api/local/'+path,json=payload,headers={'X-Animates-Console':'1'}) as r:
                data=await r.json()
                if r.status!=200:raise RuntimeError(str(data.get('error',r.status)))
                return data

        async def ready(character):
            for _ in range(120):
                data=await api('wardrobe');s=data['state']
                if s.get('ready') and s.get('character')==character and not s.get('busy'):return data
                await asyncio.sleep(.1)
            raise RuntimeError('native wardrobe did not settle')

        initial=(await api('wardrobe'))['state'];original_character=initial.get('character','local_ani')
        data=await api('wardrobe')
        try:
            for character,collection in data['characters'].items():
                role={'character':character,'checks':[]};report['roles'].append(role)
                await api('native-action',{'action':'character','value':character})
                state=(await ready(character))['state'];role['initial']=state
                try:
                    for kind in ('cloth','hair'):
                        for item in collection[kind]:
                            if not item['available']:continue
                            result=await api('wardrobe',{'character':character,kind:item['id']})
                            actual=result['state']
                            assert actual[kind]==item['id'] and actual['cloth_meshes']>0
                            role['checks'].append({'kind':kind,'id':item['id'],'completed':True,'cloth_meshes':actual['cloth_meshes'],'hair_meshes':actual['hair_meshes'],'color_supported':actual['color_supported']})
                    state=(await ready(character))['state']
                    if state['color_supported']:
                        result=await api('wardrobe',{'character':character,'color':'#7FA9D1'})
                        assert result['state']['color']=='#7FA9D1' and result['state']['rendered_color']=='#7FA9D1'
                        assert result['state']['material_colors'] and all(c=='#7FA9D1' for c in result['state']['material_colors'])
                        role['checks'].append({'kind':'color','completed':True,'actual':result['state']['rendered_color'],'material_colors':result['state']['material_colors']})
                    role['resource_locations']=state['resource_locations']
                except Exception as exc:
                    role['error']=str(exc)
                finally:
                    restored=await api('wardrobe',{'character':character,'reset':True})
                    role['defaults_restored']=restored['completed'] and not restored['state']['saved']
                out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
                print(json.dumps({'character':character,'checks':len(role['checks']),'error':role.get('error'),'restored':role.get('defaults_restored')},ensure_ascii=False),flush=True)
        finally:
            await api('native-action',{'action':'character','value':original_character})
            await ready(original_character)
            # Initial Ani alternate was this turn's smoke test, restore shipped defaults.
            await api('wardrobe',{'character':original_character,'reset':True})
            out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'evidence':str(out),'roles':len(report['roles']),'errors':[r['character'] for r in report['roles'] if r.get('error')]},ensure_ascii=False))


if __name__=='__main__':asyncio.run(main())
