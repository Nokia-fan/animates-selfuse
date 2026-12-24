"""One bounded synthetic request, using desktop's exact protocol; no body/key logs."""
import asyncio, json, sys, datetime
from pathlib import Path
import aiohttp
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parents[1]/'work'))
from model_protocol import completion_payload
async def main():
    cfg=json.loads((ROOT.parents[1]/'work/bridge_config.json').read_text(encoding='utf-8-sig'))
    messages=[{'role':'system','content':'Reply concisely.'},{'role':'user','content':'Reply only with ANDROID_API_OK'}]
    payload=completion_payload(cfg,messages)
    record={'time':datetime.datetime.now().isoformat(),'model':cfg['llm_model'],'synthetic_only':True}
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30)) as session:
            async with session.post(cfg['llm_api_base']+'/chat/completions',json=payload,headers={'Authorization':'Bearer '+cfg['llm_api_key']},allow_redirects=False) as r:
                record['http_status']=r.status
                body=await r.content.read(65536)
                record['response_bytes_observed']=len(body)
                if r.status!=200:
                    try:
                        error=json.loads(body).get('error',{})
                        record['error_type']=str(error.get('type',''))[:100];record['error_code']=str(error.get('code',''))[:100]
                    except Exception:record['error_format']='non-json'
    except Exception as e:record['exception_type']=type(e).__name__
    target=ROOT/'evidence'/datetime.datetime.now().strftime('gateway-%Y%m%d-%H%M%S.json');target.write_text(json.dumps(record,indent=2),encoding='utf-8');print(json.dumps(record))
if __name__=='__main__':asyncio.run(main())
