"""Fetch exact public Android bundle URLs from the immutable original catalog.

Never sends vendor authentication. All cache, manifests and evidence stay on G:.
UnityPy is provided by the existing apk-reverse Python environment.
"""
from pathlib import Path
import concurrent.futures,datetime,hashlib,json,os,struct,sys,time,urllib.request
import UnityPy
from inspect_mobile_catalog import SOURCE,bundle_strings
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def inventory(path):
    # Byte-backed readers do not leave Windows file handles open across rename.
    env=UnityPy.load(path.read_bytes())
    return [{'name':a.name,'platform':int(a.target_platform),'platform_name':a.target_platform.name,'unity':a.unity_version,'externals':[x.path for x in a.externals]} for a in env.assets]
def main():
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    out=ROOT/'evidence'/('character-resources-'+stamp);out.mkdir()
    cache=PROJECT/'work/download_cache/android-characters-20261115';cache.mkdir(parents=True,exist_ok=True)
    source=SOURCE.read_bytes();rows=bundle_strings(source)
    remote=[r for r in rows if r['url'].startswith('https://')]
    local=[r for r in rows if r['url'].startswith('{UnityEngine.')]
    assert len(remote)==9 and len(local)==6
    old=[{'file':str(p),'sha256':sha(p),'assets':inventory(p)} for p in sorted((PROJECT/'bundles').glob('*.bundle'))]
    assert len(old)==9 and all(a['platform']==19 for r in old for a in r['assets'])
    def fetch(row):
        url=row['url'];assert url.startswith('https://assets.animates.ai/20261027195315/Android/')
        name=url.rsplit('/',1)[1];dest=cache/name;part=cache/(name+'.part')
        # Files are only reused after a prior complete transfer receipt.
        receipt=cache/(name+'.json')
        if receipt.exists():
            r=json.loads(receipt.read_text());assert dest.is_file() and sha(dest)==r['sha256']
            return r
        print(json.dumps({'fetching':name}),flush=True)
        headers={'User-Agent':'Animates-local-resource-validation/1.0','Accept-Encoding':'identity','Range':'bytes=0-1023'}
        with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=20) as response:
            assert response.status==206 and response.geturl()==url
            size=int(response.headers['Content-Range'].split('/')[-1]);assert len(response.read())==1024
        offset=part.stat().st_size if part.exists() else 0
        if offset>size:raise ValueError('Partial file larger than remote')
        chunkdir=cache/(name+'.ranges');chunkdir.mkdir(exist_ok=True)
        def getrange(start):
                end=min(start+1024*1024,size)-1;chunk=chunkdir/str(start)
                if chunk.exists() and chunk.stat().st_size==end-start+1:return chunk
                for retry in range(4):
                    try:
                        rangeheaders={**headers,'Range':f'bytes={start}-{end}'}
                        with urllib.request.urlopen(urllib.request.Request(url,headers=rangeheaders),timeout=20) as response:
                            expected=f'bytes {start}-{end}/{size}'
                            assert response.status==206 and response.headers['Content-Range']==expected
                            data=response.read();assert len(data)==end-start+1
                        break
                    except Exception as e:
                        print(json.dumps({'retry':name,'offset':start,'attempt':retry+1,'error':type(e).__name__}),flush=True)
                        if retry==3:raise
                        time.sleep(1)
                chunk.write_bytes(data);return chunk
        if offset<size:
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ranges:
                chunks=list(ranges.map(getrange,range(offset,size,1024*1024)))
            with part.open('ab') as f:
                for chunk in chunks:f.write(chunk.read_bytes())
        assert part.stat().st_size==size
        with part.open('rb') as f:assert f.read(8)==b'UnityFS\0'
        r={'url':url,'file':str(dest),'bytes':size,'sha256':sha(part),'http_status':206,'authentication_sent':False}
        print(json.dumps({'transfer_complete':name,'bytes':size}),flush=True)
        return r
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:downloads=list(pool.map(fetch,remote))
    # UnityPy environments are inspected serially, separately from HTTP workers.
    for row in downloads:
        dest=Path(row['file']);part=cache/(dest.name+'.part')
        if not dest.exists():
            row['assets']=inventory(part)
            assert row['assets'] and all(a['platform']==13 and a['unity']=='6000.3.18f1' for a in row['assets'])
            part.replace(dest)
            (cache/(dest.name+'.json')).write_text(json.dumps(row,indent=2),encoding='utf-8')
    # Dependency closure: Android bundles + existing Android base shared assets.
    existing=SOURCE.parent/'Android'
    original=[{'file':str(p),'sha256':sha(p),'assets':inventory(p)} for p in sorted(existing.glob('*.bundle'))]
    all_assets={a['name'].lower() for r in original+downloads for a in r['assets']}
    missing=set()
    for r in downloads:
        for a in r['assets']:
            for ref in a['externals']:
                if ref.startswith('archive:/') and ref.rsplit('/',1)[1].lower() not in all_assets:missing.add(ref)
    assert not missing,missing
    patched=bytearray(source);local_prefix=local[0]['nodes'][1]
    changes=[]
    for row in remote:
        node=row['nodes'][0];before=bytes(patched[node+4:node+8])
        struct.pack_into('<I',patched,node+4,local_prefix|0x40000000)
        changes.append({'filename':row['url'].rsplit('/',1)[1],'offset':node+4,'old_hex':before.hex(),'new_hex':bytes(patched[node+4:node+8]).hex()})
    after=bundle_strings(patched)
    assert len(after)==15 and all(r['url'].startswith('{UnityEngine.AddressableAssets.Addressables.RuntimePath}/Android/') for r in after)
    assert len(patched)==len(source) and sum(a!=b for a,b in zip(source,patched))<=9*4
    patched_path=out/'catalog.bin';patched_path.write_bytes(patched)
    record={'date':datetime.datetime.now().isoformat(),'original_catalog':str(SOURCE),'original_catalog_sha256':sha(SOURCE),'original_local_bundles':original,'workspace_supplemental_bundles':old,'downloads':downloads,'missing_external_references':sorted(missing),'catalog_patches':changes,'patched_catalog':str(patched_path),'patched_catalog_sha256':sha(patched_path),'patched_bundle_locations':after,'catalog_update_policy':'disable startup catalog updates in self-use copy only; preserve original catalog and settings','runtime_validation':'pending'}
    (out/'resources.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
    (ROOT/'build/character-resources.json').write_text(json.dumps({'evidence':str(out),'manifest':str(out/'resources.json')},indent=2),encoding='utf-8')
    print(json.dumps({'evidence':str(out),'bundles':len(downloads),'bytes':sum(r['bytes'] for r in downloads),'missing_externals':len(missing)}),flush=True)
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
    assert ROOT.drive.upper()=='G:'
    main()
