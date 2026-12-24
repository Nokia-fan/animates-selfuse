from pathlib import Path
import sys
import json
from collections import Counter

sys.path.insert(0, 'G:/animates/work/audit-python-lib')
import UnityPy

out = Path('G:/animates/outputs/20261112/ani-audio')
out.mkdir(parents=True, exist_ok=True)
report = []
for path in sorted(Path('G:/animates/bundles').glob('ani_*.bundle')):
    env = UnityPy.load(str(path))
    counts = Counter(o.type.name for o in env.objects)
    item = {'bundle': path.name, 'types': dict(counts), 'audio': []}
    for obj in env.objects:
        if obj.type.name != 'AudioClip':
            continue
        data = obj.read()
        clip = {'name': data.m_Name,
                'length_seconds': getattr(data, 'm_Length', None),
                'channels': getattr(data, 'm_Channels', None),
                'frequency': getattr(data, 'm_Frequency', None),
                'exported': []}
        try:
            for index, (name, content) in enumerate(data.samples.items()):
                name = Path(name).name
                dest = out / f'{path.name[:10]}_{obj.path_id}_{index}_{name}'
                dest.write_bytes(content)
                clip['exported'].append({'file': str(dest), 'bytes': len(content), 'header': content[:16].hex()})
        except Exception as exc:
            clip['export_error'] = str(exc)
        item['audio'].append(clip)
    report.append(item)
(out / 'inventory.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(report, ensure_ascii=False, indent=2))
