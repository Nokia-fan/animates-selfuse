"""Package and verify this handoff's documentation without changing binaries."""
from pathlib import Path
import hashlib
import json
import re
import zipfile

root = Path('G:/animates')
out = root / 'outputs/20261112'
paths = [
    'AGENTS.md',
    'HANDOFF.md',
    'CHANGELOG.md',
    'reverse/00-report/COMPLETENESS_REVIEW_20261112.md',
    'outputs/20261112/audit.json',
    'outputs/20261112/payload-sha256.json',
    'outputs/20261112/SHA256SUMS.txt',
    'outputs/20261112/ani-audio/inventory.json',
    'reverse/06-rebuild/audit_delivery.py',
    'work/inspect_ani_audio.py',
    'work/package_handoff_docs.py',
]
links = []
for name in paths[:3]:
    source = root / name
    for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)', source.read_text(encoding='utf-8')):
        if '://' in target or target.startswith('#'):
            continue
        path = source.parent / target.split('#', 1)[0]
        assert path.exists(), f'Missing document target: {name}: {target}'
        links.append({'source': name, 'target': target, 'exists': True})

files = {name: (root / name).read_bytes() for name in paths}
manifest = [
    {'path': name, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
    for name, data in files.items()
]
archive = out / 'Animates_handoff_docs_20261112.zip'
with zipfile.ZipFile(archive, 'x', zipfile.ZIP_DEFLATED) as z:
    for name, data in files.items():
        z.writestr(name, data)
    z.writestr('DOCUMENTS_SHA256.json', json.dumps(manifest, ensure_ascii=False, indent=2))

with zipfile.ZipFile(archive) as z:
    assert set(z.namelist()) == set(files) | {'DOCUMENTS_SHA256.json'}
    for name, data in files.items():
        assert z.read(name) == data == (root / name).read_bytes(), name
    assert json.loads(z.read('DOCUMENTS_SHA256.json')) == manifest

result = {
    'date': '2026-11-12',
    'archive': str(archive),
    'archive_bytes': archive.stat().st_size,
    'archive_sha256': hashlib.sha256(archive.read_bytes()).hexdigest(),
    'included_source_files': len(files),
    'all_packaged_files_match_current_sources': True,
    'root_document_local_links': links,
    'all_root_document_local_links_exist': True,
    'binary_files_rebuilt_or_modified_this_document_update': False,
    'scope': 'documentation and archive integrity; no installation or product functional tests',
}
(out / 'handoff-docs-verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))
