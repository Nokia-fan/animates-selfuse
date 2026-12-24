"""Publish an allowlisted evidence/doc archive, not an installer or user data."""
from pathlib import Path
import datetime
import hashlib
import json
import urllib.request
import zipfile
root=Path(__file__).resolve().parent.parent
out=root/'outputs/20261113/character-recovery'
out.mkdir(parents=True,exist_ok=True)
def digest(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
with urllib.request.urlopen('http://127.0.0.1:18081/health',timeout=5) as r:health=json.load(r)
if health.get('service')!='animates-local-bridge' or health.get('connected_clients',0)<1:raise SystemExit('Client connection not verified')
tests=root/'work/native_runtime/tests-recovery-20261113.log'
test_text=tests.read_text(encoding='utf-8',errors='replace')
if 'Ran 48 tests' not in test_text or not test_text.rstrip().endswith('OK'):raise SystemExit('Expected latest regression evidence missing')
files=[*sorted((root/'work/mod_workspace/Animates_Data/StreamingAssets/aa/StandaloneWindows64').glob('*.bundle'))]
for name in ['Assembly-CSharp.dll','Animates.LocalWindows.dll','Performance.Runtime.dll','Config.Runtime.dll','io.sentry.unity.runtime.dll']:
    files.append(root/'work/mod_workspace/Animates_Data/Managed'/name)
for name in ['local-settings.js','local-settings.css','local-input.js']:
    files.append(root/'work/mod_workspace/WebUI/local-settings'/name)
files.extend(root/'work'/name for name in ['continuous_voice.py','local_reflection.py','local_store.py','windows_stt.ps1','windows_stt_live.cs','windows_live_stt.py','bridge_engine.py','bridge_http.py','bridge_settings.py','bridge_protocol.py','model_protocol.py','native-settings/LocalActivity.cs','native-settings/LocalRuntime.cs','native-settings/LocalWindowActions.cs','patch_window_actions.ps1','deploy_native_settings.py','start_mod.ps1','bridge_runtime.ps1','stop_mod.ps1'])
verification={'generated_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':'original Windows client 1.1.2, independent modified copy',
              'unit_tests':{'count':48,'passed':True,'mock_model_providers':True},'live_health':health,
              'user_verified':['original native tabs/config','character scale/settings maximize','actual character model switching','text replies','native corner drag','role/view tab visible','typing and response-wait animations','PTT interim captions visible (accuracy limited)'],
              'pending_user_verification':['individual view mode changes','native continuous switch -> captions -> reply','native diary/memory generation entry and output quality'],
              'files':[{'path':str(p.relative_to(root)).replace('\\','/'),'bytes':p.stat().st_size,'sha256':digest(p)} for p in files],
              'not_a_complete_installer':True,'dependencies':['existing original modified client payload','local bridge venv and its base Python','Windows installed zh-CN recognizer','network own LLM and Edge-TTS'],
              'unimplemented':['QQ/Telegram','web search','computer control','real vision/video','full-duplex conversational interruption','original vendor memorizer recovery','diary illustrations','vector retrieval and memory consolidation']}
(out/'verification.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2),encoding='utf-8')
entries={}
for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:
    source=root/name
    if source.read_bytes()!=(root/'work/mod_workspace/docs'/name).read_bytes():raise SystemExit('App docs stale: '+name)
    entries['docs/'+name]=source
for name in ['MODEL_MEMORY_AUDIT_20261113.md','VOICE_FEEDBACK_20261113.md','RECOVERY_REVIEW_20261113.md','INTERACTION_STATE_20261113.md','NATIVE_REBUILD_20261113.md','COMPLETENESS_REVIEW_20261112.md']:
    entries['docs/reverse/00-report/'+name]=root/'reverse/00-report'/name
for name in ['inventory.json','staged-bundles.json','recovery-check.json','windows-stt-smoke.json','windows-live-smoke.json','continuous-smoke.json','il-checks.json','animation-capabilities.json','activity-contract.json','microphone-metadata.json','verification.json']:
    entries['evidence/'+name]=out/name
entries['evidence/tests.log']=tests
stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
package=out/('Animates_recovery_handoff_docs_'+stamp+'.zip')
manifest=''.join(digest(path)+'  '+name+'\n' for name,path in sorted(entries.items()))
with zipfile.ZipFile(package,'x',compression=zipfile.ZIP_DEFLATED) as z:
    for name,path in entries.items():z.write(path,name)
    z.writestr('SHA256SUMS.txt',manifest)
secrets=[v.encode('utf-8') for k,v in json.loads((root/'work/bridge_config.json').read_text(encoding='utf-8-sig')).items() if k.endswith('_api_key') and isinstance(v,str) and v]
with zipfile.ZipFile(package) as z:
    for name in z.namelist():
        data=z.read(name)
        if any(key in data for key in secrets):raise SystemExit('Credential scan failed; do not deliver')
        if name in entries and data!=entries[name].read_bytes():raise SystemExit('Archive mismatch: '+name)
(out/('SHA256SUMS-'+stamp+'.txt')).write_text(digest(package)+'  '+package.name+'\n',encoding='utf-8')
print(json.dumps({'package':str(package),'sha256':digest(package),'scene_count':8,'tests':48,'bridge_clients':health['connected_clients']},ensure_ascii=True))
