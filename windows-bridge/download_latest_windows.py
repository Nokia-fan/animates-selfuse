"""Download official mutable Windows installer into a unique G: audit directory."""
import datetime
import hashlib
import json
from pathlib import Path
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor,as_completed
import threading

ROOT=Path(__file__).resolve().parent.parent
URL='https://downloads.animates.ai/windows/win/Animates.exe'


def main():
    audit=Path((ROOT/'work/native_runtime/windows-release-audit-path.txt').read_text(encoding='utf-8'))
    state=json.loads((audit/'state.json').read_text(encoding='utf-8'))
    folder=Path(state['download']).resolve()
    if folder.drive.upper()!='G:' or not folder.is_relative_to(ROOT/'work/download_cache'):
        raise RuntimeError('Download path must remain in project G: cache')
    target=folder/'Animates-official.exe'
    part=target.with_suffix('.exe.part')
    if target.exists():raise RuntimeError('Audit download already complete; no overwrite')
    if part.exists():
        resume_ranges(audit,folder,target,part)
        return
    started=time.monotonic();digest=hashlib.sha256();size=0;next_report=0
    req=urllib.request.Request(URL,headers={'User-Agent':'Mozilla/5.0','Range':'bytes=0-'})
    with urllib.request.urlopen(req,timeout=45) as response:
        if response.status not in (200,206):raise RuntimeError('Unexpected download status')
        content_type=response.headers.get('Content-Type','')
        if 'octet-stream' not in content_type:raise RuntimeError('Expected installer, received '+content_type)
        length=int(response.headers.get('Content-Length','0'))
        content_range=response.headers.get('Content-Range','')
        if response.status==206 and not content_range.startswith('bytes 0-'):raise RuntimeError('Unexpected partial range')
        metadata={'url':URL,'requested_at':datetime.datetime.now().isoformat(),'http_status':response.status,
                  'content_type':content_type,'expected_bytes':length,'content_range':content_range,
                  'last_modified':response.headers.get('Last-Modified'),'etag':response.headers.get('ETag'),
                  'destination':str(target),'complete':False}
        (audit/'download.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')
        with part.open('xb') as output:
            while True:
                block=response.read(1024*1024)
                if not block:break
                if size==0 and not block.startswith(b'MZ'):raise RuntimeError('Response is not a Windows PE')
                output.write(block);digest.update(block);size+=len(block)
                if time.monotonic()>=next_report:
                    progress={'bytes':size,'total':length,'percent':round(size*100/length,1) if length else None}
                    (audit/'download-progress.json').write_text(json.dumps(progress),encoding='utf-8')
                    print(json.dumps(progress),flush=True);next_report=time.monotonic()+10
        if length and size!=length:raise RuntimeError('Incomplete installer download')
    part.rename(target)
    metadata.update(complete=True,bytes=size,sha256=digest.hexdigest(),seconds=round(time.monotonic()-started,2))
    (audit/'download.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(metadata,ensure_ascii=False),flush=True)


def resume_ranges(audit,folder,target,part):
    """Resume our own prefix with four identity-checked HTTP range streams."""
    metadata=json.loads((audit/'download.json').read_text(encoding='utf-8'))
    total=metadata['expected_bytes'];prefix=part.stat().st_size
    if metadata['url']!=URL or prefix<=0 or prefix>=total:raise RuntimeError('Unexpected saved prefix')
    ranges=[(i,min(i+16*1024*1024,total)-1) for i in range(prefix,total,16*1024*1024)]
    lock=threading.Lock();progress=prefix;last=0;started=time.monotonic()
    def fetch(bounds):
        nonlocal progress,last
        start,end=bounds;path=folder/('range-'+str(start)+'-'+str(end)+'.part')
        if path.exists():raise RuntimeError('Range output already exists; not overwriting')
        headers={'User-Agent':'Mozilla/5.0','Range':f'bytes={start}-{end}'}
        if metadata.get('etag'):headers['If-Range']=metadata['etag']
        with urllib.request.urlopen(urllib.request.Request(URL,headers=headers),timeout=60) as response:
            expected=f'bytes {start}-{end}/{total}'
            if response.status!=206 or response.headers.get('Content-Range')!=expected:raise RuntimeError('Range identity mismatch')
            if response.headers.get('ETag')!=metadata.get('etag'):raise RuntimeError('Official release changed during download')
            size=0
            with path.open('xb') as output:
                while True:
                    block=response.read(256*1024)
                    if not block:break
                    output.write(block);size+=len(block)
                    with lock:
                        progress+=len(block)
                        if time.monotonic()-last>=10:
                            item={'bytes':progress,'total':total,'percent':round(progress*100/total,1),'connections':4}
                            (audit/'download-progress.json').write_text(json.dumps(item),encoding='utf-8')
                            print(json.dumps(item),flush=True);last=time.monotonic()
            if size!=end-start+1:raise RuntimeError('Incomplete range')
        return start,path
    parts={}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for done in as_completed([pool.submit(fetch,b) for b in ranges]):
            start,path=done.result();parts[start]=path
    digest=hashlib.sha256();assembled=target.with_suffix('.exe.assembled');size=0
    with assembled.open('xb') as output:
        for source in [part,*[parts[start] for start in sorted(parts)]]:
            with source.open('rb') as content:
                while block:=content.read(1024*1024):output.write(block);digest.update(block);size+=len(block)
    if size!=total:raise RuntimeError('Combined size mismatch')
    assembled.rename(target)
    metadata.update(complete=True,bytes=size,sha256=digest.hexdigest(),resume_seconds=round(time.monotonic()-started,2),
                    strategy='original prefix plus four HTTP range connections, checked ETag and offsets',
                    original_prefix_bytes=prefix,range_count=len(ranges))
    (audit/'download.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(metadata,ensure_ascii=False),flush=True)


if __name__=='__main__':main()
