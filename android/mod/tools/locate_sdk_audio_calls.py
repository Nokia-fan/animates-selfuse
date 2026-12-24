"""Read-only DEX cross-reference; print method names only, never string payloads."""
from pathlib import Path
import json,struct,zipfile
ROOT=Path(__file__).resolve().parents[1]
def inspect(b):
    u16=lambda off:struct.unpack_from('<H',b,off)[0]
    u32=lambda off:struct.unpack_from('<I',b,off)[0]
    def leb(off):
        value=0;shift=0
        while True:
            c=b[off];off+=1;value|=(c&127)<<shift
            if c<128:return value,off
            shift+=7
    strings=[]
    for i in range(u32(0x38)):
        off=u32(u32(0x3c)+4*i);_,off=leb(off);end=b.index(0,off);strings.append(b[off:end].decode('utf-8',errors='replace'))
    types=[strings[u32(u32(0x44)+4*i)] for i in range(u32(0x40))]
    methods=[(types[u16(u32(0x5c)+8*i)],strings[u32(u32(0x5c)+8*i+4)]) for i in range(u32(0x58))]
    fields=[(types[u16(u32(0x54)+8*i)],types[u16(u32(0x54)+8*i+2)],strings[u32(u32(0x54)+8*i+4)]) for i in range(u32(0x50))]
    audio_fields={i for i,(cls,typ,name) in enumerate(fields) if cls in ('Lbv/k;','Lbv/g0;','Lzr/a;') and typ=='[B'}
    targets={i for i,(c,n) in enumerate(methods) if c=='Linc/animation/sdk/internal/unity/NativeBridge;' and n in ['appendInferenceSpeech','completeInferenceSpeech','changeCloth','changeHair']}
    rows=[]
    for i in range(u32(0x60)):
        off=u32(u32(0x64)+32*i+24)
        if not off:continue
        counts=[]
        for j in range(4):v,off=leb(off);counts.append(v)
        for j in range(counts[0]+counts[1]):_,off=leb(off);_,off=leb(off)
        for count in counts[2:]:
            index=0
            for j in range(count):
                delta,off=leb(off);index+=delta;_,off=leb(off);code,off=leb(off)
                if not code:continue
                c,n=methods[index]
                if n=='onInferenceAudioReady' and c!='Linc/animation/sdk/internal/unity/NativeBridge;':rows.append({'callback':c+'->'+n})
                end=code+16+2*u32(code+12)
                for at in range(code+16,end-4,2):
                    if b[at] in (0x6e,0x6f,0x70,0x71,0x72,0x74,0x75,0x76,0x77,0x78) and u16(at+2) in targets:rows.append({'caller':c+'->'+n,'target':methods[u16(at+2)][1]})
                    if b[at]==0x54 and u16(at+2) in audio_fields:rows.append({'audio_field_reader':c+'->'+n})
    return rows
if __name__=='__main__':
    with zipfile.ZipFile(ROOT/'baseline/inc.animation.animate.apk') as z:
        for name in ['classes.dex','classes2.dex','classes3.dex']:print(json.dumps({'dex':name,'matches':inspect(z.read(name))}))
