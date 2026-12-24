"""Read-only outfit inventory of deployed bundles. Uses existing audit Python."""
import datetime
import gc
import hashlib
import json
from pathlib import Path
import sys
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'work/audit-python-lib'))
import UnityPy


def main():
    folder = ROOT/'work/mod_workspace/Animates_Data/StreamingAssets/aa/StandaloneWindows64'
    collections = []
    prefabs = []
    files = []
    outfit_objects = []
    for path in sorted(folder.glob('*.bundle')):
        if 'monoscripts' in path.name:
            continue
        env = UnityPy.load(str(path))
        errors = 0
        for name in env.container:
            if any(k in name.lower() for k in ('/outfits/', '/hair/', '/hairs/', 'bg_halloween')):
                prefabs.append({'bundle': path.name, 'path': name})
        for obj in env.objects:
            if obj.type.name != 'MonoBehaviour':
                continue
            try:
                tree = obj.read_typetree()
            except Exception:
                errors += 1
                continue
            if 'outfitsIds' in tree and 'hairsIds' in tree:
                collections.append({'bundle': path.name, 'path_id': obj.path_id,
                    'name': tree.get('m_Name', ''),
                    'clothing_ids': tree['outfitsIds'], 'hair_ids': tree['hairsIds'],
                    'clothing_asset_refs': tree['outfits'], 'hair_asset_refs': tree['hairs']})
            if 'id' in tree and 'renderDatas' in tree and 'hideHairRequired' in tree:
                go = tree.get('m_GameObject', {})
                name = ''
                try:
                    game_object = obj.assets_file.objects[go['m_PathID']].read_typetree()
                    name = game_object.get('m_Name', '')
                except (KeyError, AttributeError, TypeError):
                    pass
                outfit_objects.append({'bundle': path.name, 'path_id': obj.path_id,
                                       'id': tree['id'], 'game_object': name})
        files.append({'file': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                      'mono_behaviour_read_errors': errors})
        del env
        gc.collect()
    actual_ids = {o['id'] for o in outfit_objects}
    for item in collections:
        item['clothing_count'] = len(item['clothing_ids'])
        item['hair_count'] = len(item['hair_ids'])
        item['missing_local_object_ids'] = [i for i in item['clothing_ids']+item['hair_ids'] if i not in actual_ids]
    live = {}
    try:
        with urllib.request.urlopen('http://127.0.0.1:18081/api/characters', timeout=3) as response:
            data = json.load(response)
        live = {'reachable': True, 'characters': [
            {'title': c.get('title'), 'has_theme': 'theme' in c, 'fields': sorted(c)} for c in data['characters']]}
    except Exception as exc:
        live = {'reachable': False, 'error_type': type(exc).__name__}
    stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    out = ROOT/'outputs/20261115/outfit-audit'/stamp
    out.mkdir(parents=True, exist_ok=False)
    report = {'scope': 'static collections and local prefab objects, not rendered outfit switching',
              'collections': collections, 'outfit_objects': outfit_objects,
              'prefab_containers': prefabs, 'bundles': files, 'live_catalog': live}
    (out/'inventory.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({'evidence': str(out/'inventory.json'), 'collections': [
        {k: c[k] for k in ('name', 'clothing_count', 'hair_count', 'missing_local_object_ids')}
        for c in collections], 'live_catalog': live,
        'read_errors': sum(x['mono_behaviour_read_errors'] for x in files)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
