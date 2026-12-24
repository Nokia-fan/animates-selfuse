"""Idempotent settings integration and selected vendor-initialization removal."""
from pathlib import Path
import hashlib
import json
import re
import shutil

ROOT = Path(__file__).parent
WEB = ROOT / 'mod_workspace/WebUI'
BACKUP = ROOT / 'native-rebuild-backup-20261112/webui'
BACKUP.mkdir(parents=True, exist_ok=True)
report = []
settings = WEB / 'src/renderer/settings/index.html'
destination = WEB / 'local-settings'
destination.mkdir(parents=True, exist_ok=True)
for source in (ROOT / 'native-settings').glob('local-*.js'):
    shutil.copy2(source, destination / source.name)
for source in (ROOT / 'native-settings').glob('local-settings.css'):
    shutil.copy2(source, destination / source.name)
html = settings.read_text(encoding='utf-8-sig')
if '/local-settings/local-settings.js' not in html:
    backup = BACKUP / 'settings-index.html'
    if not backup.exists():
        backup.write_bytes(settings.read_bytes())
    html = html.replace('</head>', '<link rel="stylesheet" href="/local-settings/local-settings.css">\n</head>')
    html = html.replace('</body>', '<script src="/local-settings/local-settings.js"></script>\n</body>')
    settings.write_text(html, encoding='utf-8')
for filename in ('local-settings.js','local-settings.css'):
    digest=hashlib.sha256((destination/filename).read_bytes()).hexdigest()[:12]
    html=re.sub(r'/local-settings/'+re.escape(filename)+r'(?:\?v=[a-f0-9]+)?','/local-settings/'+filename+'?v='+digest,html)
settings.write_text(html,encoding='utf-8')
report.append({'change': 'versioned native settings bottom tabs installed', 'path': str(settings)})
input_page = WEB / 'src/renderer/input/index.html'
if input_page.exists():
    source = input_page.read_text(encoding='utf-8-sig')
    if '/local-settings/local-input.js' not in source:
        backup = BACKUP / 'input-index.html'
        if not backup.exists(): backup.write_bytes(input_page.read_bytes())
        source=source.replace('</body>','<script src="/local-settings/local-input.js"></script>\n</body>')
    digest=hashlib.sha256((destination/'local-input.js').read_bytes()).hexdigest()[:12]
    source=re.sub(r'/local-settings/local-input\.js(?:\?v=[a-f0-9]+)?','/local-settings/local-input.js?v='+digest,source)
    input_page.write_text(source,encoding='utf-8')
    report.append({'change':'status feedback inside original input window'})
# Producer boundary: initAnalytics explicitly no-ops if the build key is empty.
# Only clear literal PostHog build keys in runtime JS, never generic key patterns.
pattern = re.compile(r'([\"\'])phc_[A-Za-z0-9_]+\1')
for path in (WEB / 'assets').glob('*.js'):
    text = path.read_text(encoding='utf-8')
    updated, count = pattern.subn(lambda match: match.group(1) * 2, text)
    if count:
        backup = BACKUP / path.name
        if not backup.exists():
            backup.write_bytes(path.read_bytes())
        path.write_text(updated, encoding='utf-8')
        report.append({'change': 'disable frontend analytics build key', 'file': path.name, 'count': count})
aa = ROOT / 'mod_workspace/Animates_Data/StreamingAssets/aa/settings.json'
data = json.loads(aa.read_text(encoding='utf-8-sig'))
backup = BACKUP / 'addressables-settings.json'
if not backup.exists():
    backup.write_bytes(aa.read_bytes())
data['m_DisableCatalogUpdateOnStart'] = True
aa.write_text(json.dumps(data, separators=(',', ':')), encoding='utf-8')
report.append({'change': 'disable startup remote catalog update; remote scene bundles still require migration'})
(ROOT / 'native_runtime').mkdir(exist_ok=True)
(ROOT / 'native_runtime/webui-patch-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(report, ensure_ascii=False, indent=2))
