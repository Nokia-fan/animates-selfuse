"""Allowlisted documents/evidence only: no config, DB, raw logs or backups."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import subprocess
import urllib.request
import zipfile

root=Path(__file__).resolve().parent.parent
work=root/'work'
out=root/'outputs/20261113/native-rebuild'
out.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
log=work/'native_runtime/tests-20261113.log'
env={**os.environ,'PYTHONIOENCODING':'utf-8'}
with log.open('wb') as stream:
    result=subprocess.run([str(work/'bridge_env/Scripts/python.exe'),'-m','unittest','-v','test_bridge_console','test_native_local','test_model_media'],cwd=work,env=env,stdout=stream,stderr=subprocess.STDOUT)
if result.returncode:raise SystemExit('Tests failed; no delivery package produced')
with urllib.request.urlopen('http://127.0.0.1:18081/health',timeout=5) as response:health=json.load(response)
if health['diagnostics_version']!=5 or health['connected_clients']<1:raise SystemExit('Live modified client not connected; no completion evidence produced')
relative_files=[
    'work/mod_workspace/Animates_Data/Managed/Assembly-CSharp.dll',
    'work/mod_workspace/Animates_Data/Managed/Config.Runtime.dll',
    'work/mod_workspace/Animates_Data/Managed/Animates.LocalWindows.dll',
    'work/mod_workspace/Animates_Data/Managed/io.sentry.unity.runtime.dll',
    'work/mod_workspace/WebUI/local-settings/local-settings.js',
    'work/mod_workspace/WebUI/local-settings/local-settings.css',
    'work/mod_workspace/WebUI/src/renderer/settings/index.html',
    'work/bridge_engine.py','work/bridge_http.py','work/bridge_settings.py','work/bridge_protocol.py','work/model_protocol.py',
    'work/local_store.py','work/patch_window_actions.ps1','work/native-settings/LocalWindowActions.cs','work/start_mod.ps1','work/bridge_runtime.ps1',
]
verification={'built_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':'G:/animates; original Windows client 1.1.2 independent modified copy',
              'test_result':{'count':25,'passed':True,'external_paid_model_calls':False},'live_health':health,
              'verification_scope':['local mocks','exact modified path launch and WebSocket','previous user confirmation of tabs and config loading'],
              'unverified':['window controls in real UI','new live model request','real vision/STT','subtitles','video','QQ/Telegram','computer control','complete vendor egress removal'],
              'files':[{'path':r,'bytes':(root/r).stat().st_size,'sha256':sha(root/r)} for r in relative_files]}
(out/'verification.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2),encoding='utf-8')
(out/'tests.log').write_bytes(log.read_bytes())
# Exact equality of root docs and the copy delivered inside the modified app.
for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:
    if (root/name).read_bytes()!=(work/'mod_workspace/docs'/name).read_bytes():raise SystemExit('App docs stale: '+name)
stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
package=out/('Animates_native_handoff_docs_'+stamp+'.zip')
entries={
    **{'docs/'+name:root/name for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']},
    **{'docs/reverse/00-report/'+name:root/'reverse/00-report'/name for name in ['NATIVE_REBUILD_20261113.md','COMPLETENESS_REVIEW_20261112.md','HANDOFF_HISTORY_20261112.md']},
    'evidence/verification.json':out/'verification.json','evidence/tests.log':out/'tests.log',
}
manifest=''.join(sha(p)+'  '+name+'\n' for name,p in sorted(entries.items()))
with zipfile.ZipFile(package,'x',compression=zipfile.ZIP_DEFLATED) as z:
    for name,p in entries.items():z.write(p,name)
    z.writestr('SHA256SUMS.txt',manifest) # exclude itself
with zipfile.ZipFile(package) as z:
    # Compare against local credentials without printing either side.
    raw=json.loads((work/'bridge_config.json').read_text(encoding='utf-8-sig'))
    secrets=[value.encode() for key,value in raw.items() if key.endswith('_api_key') and isinstance(value,str) and value]
    for name in z.namelist():
        content=z.read(name)
        if any(secret in content for secret in secrets):raise SystemExit('Credential scan failed; archive must not be delivered')
    for name,p in entries.items():
        if z.read(name)!=p.read_bytes():raise SystemExit('Archive mismatch: '+name)
(out/('SHA256SUMS-'+stamp+'.txt')).write_text(sha(package)+'  '+package.name+'\n',encoding='utf-8')
print(json.dumps({'package':str(package),'sha256':sha(package),'tests':25,'bridge_connected':health['connected_clients']},ensure_ascii=False))
