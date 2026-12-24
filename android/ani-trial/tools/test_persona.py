from pathlib import Path
import re,json,asyncio,aiohttp
ROOT=Path(__file__).resolve().parents[1];W=ROOT.parent
cfg=json.loads((W/'bridge_config.json').read_text('utf-8-sig'))
src=(ROOT/'engine/src/local/animates/selfuse/AniDefaults.java').read_text('utf8')
system=''.join(re.findall(r'"([^"]+)"',src.split('PERSONA =',1)[1]))
scenes=W/'voice_samples/scenes-20261124/scene-comparisons'
baseline='你是名为Ani的陪伴型助手。自然地用中文交流，保持角色一致。未接入的功能应如实说明。'
scenarios=[(p.name,*[json.loads((p/'comparison.json').read_text('utf8'))[k] for k in ('input','official')]) for p in sorted(scenes.iterdir())]
async def main():
    rows={}; sem=asyncio.Semaphore(2)
    async with aiohttp.ClientSession(trust_env=True) as h:
        async def take(k,user,official):
            rows[k]={'input':user,'official':official}
            for label,prompt in [('generic',baseline),('ani',system)]:
                async with sem:
                    async with h.post(cfg['llm_api_base'].rstrip('/')+'/chat/completions',headers={'Authorization':'Bearer '+cfg['llm_api_key']},json={'model':cfg['llm_model'],'messages':[{'role':'system','content':prompt},{'role':'user','content':user}],'max_tokens':320,'temperature':.65,'thinking':{'type':'disabled'}},timeout=aiohttp.ClientTimeout(total=100)) as r:
                        r.raise_for_status();answer=(await r.json())['choices'][0]['message']['content']
                rows[k][label]=answer
        await asyncio.gather(*(take(*s) for s in scenarios))
    (ROOT/'evidence/prompt-comparison.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),'utf8')
    for k,r in rows.items():print(k,r['ani'],flush=True)
asyncio.run(main())
