"""Synthetic jitter + extracted SnowLuma signature only; no account/service use."""
import asyncio
from datetime import datetime
import hashlib
import hmac
import json
from pathlib import Path
import re
import subprocess
import tempfile
from test_speech_buffer import AsyncTests

ROOT=Path(__file__).resolve().parent


async def main():
    case=AsyncTests()
    records=[]
    for buffer_ms,stall in [(0,.34),(450,.34),(100,.6)]:
        result=await case.run_stream(buffer_ms,stall)
        records.append({'buffer_ms':buffer_ms,'model_pause_ms':round(stall*1000),'turn':result})
    snow=Path('G:/Codex/2026-11-09/qq-stability/SnowLuma-v2.4.2')
    entry=snow/'index.mjs'
    source=entry.read_text(encoding='utf-8')
    function=re.search(r'async function computeHmacSha1\(secret, payload\) \{.*?\n\}',source,re.S)
    if not function:raise RuntimeError('SnowLuma signature implementation not found')
    with tempfile.TemporaryDirectory(dir=ROOT/'download_tmp') as folder:
        script=Path(folder)/'signature-only.mjs'
        script.write_text(function[0]+"\nconsole.log(await computeHmacSha1('synthetic-test-secret', '{\"post_type\":\"message\"}'));",encoding='utf-8')
        actual=subprocess.check_output([str(snow/'node.exe'),str(script)],text=True).strip()
    expected='sha1='+hmac.new(b'synthetic-test-secret',b'{"post_type":"message"}',hashlib.sha1).hexdigest()
    assert actual==expected
    compatibility={'version':json.loads((snow/'package.json').read_text(encoding='utf-8'))['version'],
        'entry_sha256':hashlib.sha256(entry.read_bytes()).hexdigest(),
        'send_private_msg_present':'name: "send_private_msg"' in source,
        'http_header_uses_client_access_token':'headers["X-Signature"] = await computeHmacSha1(config.accessToken, payload)' in source,
        'signature_fixture_matches':True,'real_qq_login_or_send':False,
        'scope':'Static local implementation + extracted pure HMAC function; full event/send adapter covered by localhost OneBot tests. No real account acceptance.'}
    output={'date':datetime.now().isoformat(timespec='seconds'),
        'method':'Synthetic LLM text + synthetic 200ms PCM per sentence + real localhost WebSocket, not provider or speaker timing.',
        'jitter_runs':records,'snowluma':compatibility}
    dest=ROOT.parent/'outputs/20261113/character-recovery'/('speech-buffer-verification-'+datetime.now().strftime('%Y%m%d-%H%M%S')+'.json')
    dest.write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
    print(str(dest))
    print(json.dumps({'jitter':[{k:v for k,v in x['turn'].items() if k in ('first_audio_ms','playback_buffer_wait_ms','audio_gap_ms','audio_gap_count')} for x in records],'snowluma':compatibility},ensure_ascii=False))


if __name__=='__main__':asyncio.run(main())
