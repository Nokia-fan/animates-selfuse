"""Store older QA APKs as a lossless delta against a retained, verified signed APK."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import zipfile


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def spans(path):
    with zipfile.ZipFile(path) as z, path.open('rb') as f:
        for member in sorted(z.infolist(), key=lambda item: item.header_offset):
            if member.compress_size < 1024:
                continue
            f.seek(member.header_offset + 26)
            name, extra = struct.unpack('<HH', f.read(4))
            yield member.filename, f.tell()+name+extra, member.compress_size


def transfer(source, size, sink):
    while size:
        block = source.read(min(size, 1024*1024))
        if not block:
            raise EOFError('truncated APK data')
        sink(block)
        size -= len(block)


def fingerprint(f, start, size):
    f.seek(start)
    h = hashlib.sha256()
    transfer(f, size, h.update)
    return h.digest()


def restore(delta, base, destination):
    with zipfile.ZipFile(delta) as z, base.open('rb') as src:
        layout = json.loads(z.read('layout.json'))
        if digest(base) != layout['baseSha256']:
            raise ValueError('Incorrect base APK')
        with z.open('literals') as literals, destination.open('xb') as dst:
            try:
                for offset, length in layout['segments']:
                    if offset is not None:
                        src.seek(offset)
                    transfer(literals if offset is None else src, length, dst.write)
                if literals.read(1):
                    raise ValueError('Unexpected trailing bytes')
                dst.flush()
                if digest(destination) != layout['sha256']:
                    raise ValueError('Reconstructed APK checksum mismatch')
            except BaseException:
                dst.close()
                destination.unlink()
                raise


def pack(record, base_record):
    old, base = (json.loads(p.read_text('utf-8-sig')) for p in (record, base_record))
    path, base_path = Path(old['apk']), Path(base['apk'])
    if (old['package'] != base['package'] or not old['package'].endswith('.validation')
            or not 697496 <= old['version_code'] <= 697511 or base['version_code'] != 697515
            or path.parent.resolve() != record.parent.resolve() or digest(path) != old['sha256']
            or digest(base_path) != base['sha256']):
        raise ValueError('Unexpected validation APK')
    delta = path.with_suffix('.qa-delta.zip')
    segments = []
    with base_path.open('rb') as src:
        references = {name:(start, size, fingerprint(src,start,size)) for name,start,size in spans(base_path)}
    with path.open('rb') as src, zipfile.ZipFile(delta, 'x', compression=zipfile.ZIP_DEFLATED) as z:
        with z.open('literals','w') as dst:
            pos = 0
            for name,start,size in spans(path):
                ref = references.get(name)
                if not ref or ref[1] != size or fingerprint(src,start,size) != ref[2]:
                    continue
                if start > pos:
                    segments.append([None,start-pos])
                    src.seek(pos)
                    transfer(src,start-pos,dst.write)
                segments.append([ref[0],size])
                pos = start+size
            tail = path.stat().st_size-pos
            segments.append([None,tail])
            src.seek(pos)
            transfer(src,tail,dst.write)
        z.writestr('layout.json',json.dumps(dict(sha256=old['sha256'],baseSha256=base['sha256'],
                                                  segments=segments)))
    restored = path.with_suffix('.roundtrip.tmp')
    restore(delta,base_path,restored)
    restored.unlink()
    return dict(version=old['version_code'],archive=str(delta),archiveSha256=digest(delta),
                targetSha256=old['sha256'],originalBytes=path.stat().st_size,deltaBytes=delta.stat().st_size)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='action',required=True)
    packer=sub.add_parser('pack')
    packer.add_argument('record',type=Path)
    packer.add_argument('base_record',type=Path)
    unpacker=sub.add_parser('restore')
    for key in ('delta','base','destination'):
        unpacker.add_argument(key,type=Path)
    args=p.parse_args()
    if args.action=='pack':
        print(json.dumps(pack(args.record,args.base_record)))
    else:
        restore(args.delta,args.base,args.destination)
