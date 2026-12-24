"""Static inspection of the isolated official installer; never installs or deploys it."""
import datetime
import hashlib
import json
from pathlib import Path,PurePosixPath
import sys
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'work/audit-python-lib'))
import UnityPy


def sha_file(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        while block:=f.read(1024*1024):h.update(block)
    return h.hexdigest()


def main():
    audit=Path((ROOT/'work/native_runtime/windows-release-audit-path.txt').read_text(encoding='utf-8'))
    state=json.loads((audit/'state.json').read_text(encoding='utf-8'))
    download=json.loads((audit/'download.json').read_text(encoding='utf-8'))
    if not download.get('complete'):raise RuntimeError('Official download is incomplete')
    installer=Path(download['destination']);extracted=audit/'extracted'
    if extracted.exists():raise RuntimeError('New extraction target already exists; no overwrite')
    extracted.mkdir()
    feed=json.loads((audit/'releases.win.json').read_text(encoding='utf-8'))
    latest=max((a for a in feed['Assets'] if a['Type']=='Full'),key=lambda a:tuple(map(int,a['Version'].split('.'))))
    report={'at':datetime.datetime.now().isoformat(),'installer':str(installer),
            'installer_bytes':installer.stat().st_size,'installer_sha256':sha_file(installer),
            'latest_feed_version':latest['Version'],'source_feed':'https://downloads.animates.ai/windows/win/releases.win.json',
            'extracted':str(extracted),'files':[]}
    report['installer_equals_original_baseline']=report['installer_sha256']==sha_file(ROOT/'Animates.exe')
    print(json.dumps({'phase':'installer_hash','equals_original':report['installer_equals_original_baseline']}),flush=True)
    with zipfile.ZipFile(installer) as z:
        corrupt=z.testzip()
        if corrupt:raise RuntimeError('ZIP integrity failed: '+corrupt)
        report['zip_crc_all_members_passed']=True
        root=ET.fromstring(z.read('AnimateApp.nuspec'))
        report['package_version']=next(e.text for e in root.iter() if e.tag.endswith('}version'))
        first=min(i.header_offset for i in z.infolist());digest=hashlib.sha256();left=latest['Size']
        with installer.open('rb') as source:
            source.seek(first)
            while left:
                block=source.read(min(left,1024*1024))
                if not block:break
                digest.update(block);left-=len(block)
        report['embedded_package_sha256']=digest.hexdigest()
        report['embedded_package_matches_feed']=left==0 and digest.hexdigest()==latest['SHA256'].lower()
        if not report['embedded_package_matches_feed']:raise RuntimeError('Embedded package does not match official update feed')
        for item in z.infolist():
            name=item.filename
            selected=(name in ('AnimateApp.nuspec','lib/app/sq.version') or
                      name.startswith('lib/app/Animates_Data/StreamingAssets/aa/') and
                      (name.endswith('.bundle') or PurePosixPath(name).name in ('settings.json','catalog.bin','catalog.hash')))
            if not selected:continue
            parts=PurePosixPath(name).parts
            if '..' in parts or PurePosixPath(name).is_absolute():raise RuntimeError('Unsafe archive member')
            target=extracted.joinpath(*parts).resolve()
            if not target.is_relative_to(extracted.resolve()):raise RuntimeError('Extraction escaped audit folder')
            target.parent.mkdir(parents=True,exist_ok=True)
            with z.open(item) as source,target.open('xb') as output:
                while block:=source.read(1024*1024):output.write(block)
            report['files'].append({'name':name,'bytes':item.file_size,'crc':item.CRC,'sha256':sha_file(target)})
    aa=extracted/'lib/app/Animates_Data/StreamingAssets/aa'
    current=ROOT/'work/mod_workspace/Animates_Data/StreamingAssets/aa'
    settings=json.loads((aa/'settings.json').read_text(encoding='utf-8-sig'))
    urls=[x['m_InternalId'] for x in settings['m_CatalogLocations'] if x['m_Keys']==['AddressablesMainContentCatalogRemoteHash']]
    report['resource_catalog_hash_urls']=urls
    report['catalog_equals_current']=(aa/'catalog.bin').read_bytes()==(current/'catalog.bin').read_bytes()
    report['catalog_sha256']=sha_file(aa/'catalog.bin')
    report['remote_catalogs']=[]
    for hash_url in urls:
        bin_url=hash_url.removesuffix('.hash')+'.bin'
        with urllib.request.urlopen(hash_url,timeout=20) as r:remote_hash=r.read(1024).decode('ascii').strip()
        with urllib.request.urlopen(bin_url,timeout=20) as r:data=r.read(1_000_001)
        if len(data)>1_000_000:raise RuntimeError('Unexpected catalog size; not loading large data')
        (audit/'online-catalog.bin').write_bytes(data)
        report['remote_catalogs'].append({'hash_url':hash_url,'catalog_url':bin_url,'hash_value':remote_hash,
            'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'equals_installer':data==(aa/'catalog.bin').read_bytes()})
    missing='1bdf048f-b8c6-4738-b23e-1b48ba732f8f'
    report['nixie_collections']=[];report['nixie_outfit_objects']=[];errors=0
    for bundle in sorted(aa.rglob('*.bundle')):
        env=UnityPy.load(str(bundle))
        for obj in env.objects:
            if obj.type.name!='MonoBehaviour':continue
            try:tree=obj.read_typetree()
            except Exception:errors+=1;continue
            if 'outfitsIds' in tree and 'Nixie' in tree.get('m_Name',''):
                report['nixie_collections'].append({'name':tree['m_Name'],'clothing_ids':tree['outfitsIds'],
                     'hair_ids':tree['hairsIds'],'bundle':bundle.name})
            if 'id' in tree and 'renderDatas' in tree and ('nixie' in bundle.name.lower() or tree['id']==missing):
                name=''
                try:name=obj.assets_file.objects[tree['m_GameObject']['m_PathID']].read_typetree().get('m_Name','')
                except (KeyError,AttributeError,TypeError):pass
                report['nixie_outfit_objects'].append({'id':tree['id'],'name':name,'bundle':bundle.name})
        del env
    report['bundle_count']=sum(x['name'].endswith('.bundle') for x in report['files'])
    report['mono_behaviour_read_errors']=errors
    report['missing_nixie_clothing_id']=missing
    report['missing_nixie_object_found']=any(x['id']==missing for x in report['nixie_outfit_objects'])
    report['protected_files_unchanged']=all((ROOT/p).exists() and sha_file(ROOT/p)==digest for p,digest in state['protected_files'].items())
    report['protected_file_count']=len(state['protected_files'])
    report['installer_executed']=False
    report['current_client_replaced']=False
    (audit/'audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:report[k] for k in ('package_version','latest_feed_version','installer_sha256',
          'installer_equals_original_baseline','embedded_package_matches_feed','catalog_equals_current',
          'bundle_count','missing_nixie_object_found','protected_files_unchanged')},ensure_ascii=False),flush=True)


if __name__=='__main__':main()
