"""Read only the binary catalog string chains used by this Addressables 2.9.1 build.

Format source: recovered BinaryStorageBuffer.Reader.ReadDynamicString and
ReadStringInternal. No guessed resource URL or catalog offset is used.
"""
from pathlib import Path
import json,struct
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT.parents[1]/'apk-reverse/04-unity-assets/input/assets/aa/catalog.bin'
def u32(data,offset):
    if not 0<=offset<=len(data)-4:raise ValueError('Catalog offset')
    return struct.unpack_from('<I',data,offset)[0]
def plain(data,value):
    if value==0xffffffff:return None
    offset=value&0x3fffffff
    size=u32(data,offset-4)
    if size>2048 or offset+size>len(data):raise ValueError('Catalog string length')
    result=bytes(data[offset:offset+size]).decode('utf-16-le' if value&0x80000000 else 'ascii')
    if any(ord(c)<32 for c in result):raise ValueError('Catalog string content')
    return result
def chain(data,value):
    if not value&0x40000000:return plain(data,value),[]
    parts=[];nodes=[];seen=set()
    while value!=0xffffffff:
        offset=value&0x3fffffff
        if offset in seen or len(nodes)>32:raise ValueError('Catalog string cycle')
        seen.add(offset);nodes.append(offset)
        parts.append(plain(data,u32(data,offset)));value=u32(data,offset+4)
    return '/'.join(reversed(parts)),nodes
def bundle_strings(data):
    rows={}
    for off in range(len(data)-3):
        value=u32(data,off)
        if value==0xffffffff or not value&0x40000000:continue
        try:text,nodes=chain(data,value)
        except (ValueError,UnicodeError,struct.error):continue
        if text and text.endswith('.bundle') and (text.startswith('https://') or text.startswith('{UnityEngine.')):
            rows.setdefault(text,{'url':text,'head':value,'nodes':nodes,'references':[]})['references'].append(off)
    return list(rows.values())
if __name__=='__main__':print(json.dumps(bundle_strings(SOURCE.read_bytes()),indent=2))
