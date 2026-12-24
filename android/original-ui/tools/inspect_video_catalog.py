"""Extract only public presentation fields from a locally supplied original catalog.

No login, token handling, network request, or application-data modification.
Signed/query-bearing URLs are kept out of the generated shareable report.
"""
import argparse, hashlib, json
from pathlib import Path
from urllib.parse import urlsplit

ROLES = {'Yuki','Ani','Valentine','Mika','Jareth','Nixie','Bot','Raccoon'}

def inspect(data):
    rows = data if isinstance(data, list) else data.get('characters')
    if not isinstance(rows, list):
        raise ValueError('Expected original characters list')
    result = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError('Invalid character record')
        role = row.get('assetId') or row.get('id')
        if role not in ROLES:
            continue
        media = row.get('media') or {}
        if not isinstance(media, dict):
            raise ValueError('Invalid media record')
        entry = {'assetId': role, 'media': {}}
        for key in ('introVideo','introImage','portrait','avatar','music'):
            value = media.get(key)
            if not isinstance(value,str) or not value:
                entry['media'][key] = {'available': False}
                continue
            url = urlsplit(value)
            valid = url.scheme in ('https','http') and bool(url.hostname)
            safe = valid and not (url.username or url.password or url.query or url.fragment)
            entry['media'][key] = {'available': valid, 'shareable_url': value if safe else None,
                                   'private_url_omitted': valid and not safe}
        result.append(entry)
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalog',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.catalog.stat().st_size>8*1024*1024:
        raise ValueError('Catalog exceeds 8 MiB limit')
    raw=args.catalog.read_bytes()
    result={'source_sha256':hashlib.sha256(raw).hexdigest(),
            'characters':inspect(json.loads(raw.decode('utf-8-sig'))),
            'network_requests':0,'videos_downloaded':0}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('x',encoding='utf-8') as out:
        json.dump(result,out,ensure_ascii=False,indent=2)
    print('Catalog inspected; no network requests or credential output.')

if __name__=='__main__':main()
