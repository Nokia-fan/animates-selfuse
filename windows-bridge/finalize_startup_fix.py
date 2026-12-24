"""Create a credential-free evidence snapshot and paired documentation archive."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import urllib.request
import wave
import zipfile

ROOT = Path('G:/animates')
OUT = ROOT / 'outputs/20261112/startup-fix'
OUT.mkdir(parents=True, exist_ok=True)

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

with urllib.request.urlopen('http://127.0.0.1:18081/health', timeout=10) as response:
    health = json.load(response)
assert health['diagnostics_version'] == 2 and health['audio_decoder'] == 'miniaudio'
assert health['connected_clients'] >= 1
state = json.loads((ROOT / 'work/mod_runtime/runtime-state.json').read_text(encoding='utf-8-sig'))
assert state['client_path'].lower() == str(ROOT / 'work/mod_workspace/Animates.exe').lower().replace('/', '\\')
assert health['pid'] == state['bridge_pid'] and health['instance'] == state['bridge_instance']
baseline = json.loads((ROOT / 'outputs/20261112/payload-sha256.json').read_text(encoding='utf-8-sig'))
baseline_map = {row['path']: row['sha256'] for row in baseline}
original_checks = []
modified_hashes = {}
for filename in ('Assembly-CSharp.dll', 'Config.Runtime.dll'):
    relative = 'lib/app/Animates_Data/Managed/' + filename
    actual = sha(ROOT / 'work/extracted' / relative)
    assert actual == baseline_map[relative]
    original_checks.append({'path': 'work/extracted/' + relative, 'sha256': actual, 'matches_baseline': True})
    modified_hashes[filename] = sha(ROOT / 'work/mod_workspace/Animates_Data/Managed' / filename)
with wave.open(str(ROOT / 'work/mod_runtime/tts-smoke.wav'), 'rb') as wav:
    tts = {'channels': wav.getnchannels(), 'sample_rate': wav.getframerate(),
           'sample_width_bytes': wav.getsampwidth(), 'frames': wav.getnframes(),
           'pcm_bytes': wav.getnframes() * wav.getnchannels() * wav.getsampwidth()}
assert tts == {'channels': 1, 'sample_rate': 24000, 'sample_width_bytes': 2, 'frames': 44928, 'pcm_bytes': 89856}
tests = (ROOT / 'work/mod_runtime/protocol-tests.log').read_text(encoding='utf-8-sig')
assert 'Ran 5 tests' in tests and re.search(r'\bOK\b', tests)
launcher = (ROOT / 'work/mod_runtime/one-click-launcher-test.log').read_text(encoding='utf-8-sig')
assert 'Boot and bridge connection verified.' in launcher
assert 'Get-FileHash :' not in launcher
evidence = {
    'date': '2026-11-12',
    'active_client': {'path': state['client_path'], 'pid': state['client_pid']},
    'bridge': {key: health[key] for key in ('service', 'diagnostics_version', 'audio_decoder', 'pid', 'model', 'port', 'connected_clients', 'supports', 'last_turn')},
    'modified_dll_sha256': modified_hashes,
    'original_dll_baseline_checks': original_checks,
    'protocol_tests': {'passed': 5, 'failed': 0, 'uses_mock_llm_and_tts': True},
    'actual_tts_smoke': tts,
    'one_click_cmd_test': {'exit_code': 0, 'reused_existing_client': True, 'boot_and_bridge_ready': True},
    'user_observations': {'character_visible': True, 'text_input_visible_after_context_menu': True,
                          'reply_voice_audible': True, 'subtitle_visible': False},
    'unverified_or_missing': ['subtitle display', 'visual lip/body synchronization', 'microphone STT',
                              'complete server-side barge-in', 'full stop/cold-start cycle', 'installer acceptance'],
    'sensitive_inputs_excluded': True,
}
(OUT / 'verification.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding='utf-8')

source_names = [
    'AGENTS.md', 'HANDOFF.md', 'CHANGELOG.md',
    'reverse/00-report/STARTUP_VERIFICATION_20261112.md',
    'reverse/00-report/COMPLETENESS_REVIEW_20261112.md',
    'reverse/00-report/DIRECT_API_PLAN_REVIEW_20261112.md',
    'outputs/20261112/audit.json', 'outputs/20261112/payload-sha256.json',
    'outputs/20261112/SHA256SUMS.txt', 'outputs/20261112/ani-audio/inventory.json',
    'outputs/20261112/startup-fix/verification.json',
    'work/bridge_server.py', 'work/bridge-requirements.txt', 'work/start_mod.ps1',
    'work/stop_mod.ps1', 'work/patch_dlls.ps1', 'work/test_bridge_protocol.py',
    'work/mod_runtime/protocol-tests.log', 'work/mod_runtime/one-click-launcher-test.log',
    '启动Animates自用版.cmd',
]
assert not any('bridge_config.json' in name or 'backup' in name for name in source_names)
payload = {name: (ROOT / name).read_bytes() for name in source_names}
for name in source_names[:3] + ['reverse/00-report/STARTUP_VERIFICATION_20261112.md']:
    for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)', payload[name].decode('utf-8-sig')):
        if '://' not in target:
            assert (ROOT / name).parent.joinpath(target).resolve().exists(), (name, target)

docs = ROOT / 'work/mod_workspace/docs'
for name, content in payload.items():
    destination = docs / name
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(content)
    assert destination.read_bytes() == content
manifest = [{'path': name, 'bytes': len(content), 'sha256': hashlib.sha256(content).hexdigest()} for name, content in payload.items()]
archive = OUT / 'Animates_handoff_docs.zip'
with zipfile.ZipFile(archive, 'x', zipfile.ZIP_DEFLATED) as z:
    for name, content in payload.items():
        z.writestr(name, content)
    z.writestr('DOCUMENTS_SHA256.json', json.dumps(manifest, ensure_ascii=False, indent=2))
with zipfile.ZipFile(archive) as z:
    for name, content in payload.items():
        assert z.read(name) == content == (ROOT / name).read_bytes()
    assert z.testzip() is None
summary = {'archive': str(archive), 'sha256': sha(archive), 'files': len(payload),
           'source_documents_match': True, 'copied_workspace_docs_match': True,
           'contains_api_config_or_keys': False}
(OUT / 'documents-verification.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(summary, ensure_ascii=False, indent=2))
