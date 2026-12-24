"""Pinned official Maven artifacts, publisher SHA-1 plus recorded SHA-256, G drive only."""
from pathlib import Path
import hashlib,json,re,shutil,sys,urllib.request,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1];CACHE=PROJECT/'work/download_cache/android_original_ui';DEST=ROOT/'dependencies'
def fetch(url):
    request=urllib.request.Request(url,headers={'User-Agent':'AnimatesSelfUseBuild/20261116'})
    with urllib.request.urlopen(request,timeout=40) as response:return response.read()
def main():
    CACHE.mkdir(parents=True,exist_ok=True);DEST.mkdir(exist_ok=True);base='https://repo.maven.apache.org/maven2/';ws='org/java-websocket/Java-WebSocket/1.6.0/Java-WebSocket-1.6.0';pom=fetch(base+ws+'.pom');(CACHE/'Java-WebSocket-1.6.0.pom').write_bytes(pom);xml=ET.fromstring(pom);ns={'m':'http://maven.apache.org/POM/4.0.0'};properties={x.tag.split('}')[-1]:x.text for x in xml.find('m:properties',ns)}
    dep=next(d for d in xml.findall('m:dependencies/m:dependency',ns) if d.findtext('m:artifactId',namespaces=ns)=='slf4j-api');version=dep.findtext('m:version',namespaces=ns)
    if version is None:
        managed=next(d for d in xml.findall('m:dependencyManagement/m:dependencies/m:dependency',ns) if d.findtext('m:artifactId',namespaces=ns)=='slf4j-api');version=managed.findtext('m:version',namespaces=ns)
    if version.startswith('${'):version=properties[version[2:-1]]
    assert re.fullmatch(r'[0-9.]+',version)
    modules=[('org.java-websocket','Java-WebSocket','1.6.0'),('org.slf4j','slf4j-api',version),('org.slf4j','slf4j-nop',version)];records=[]
    for group,name,v in modules:
        rel=group.replace('.','/')+'/'+name+'/'+v+'/'+name+'-'+v+'.jar';url=base+rel;path=CACHE/(name+'-'+v+'.jar');expected=fetch(url+'.sha1').decode().strip().split()[0]
        if path.exists():data=path.read_bytes()
        else:data=fetch(url);path.write_bytes(data)
        assert hashlib.sha1(data).hexdigest()==expected,'Publisher checksum mismatch';shutil.copy2(path,DEST/path.name);records.append({'group':group,'artifact':name,'version':v,'url':url,'file':str(DEST/path.name),'bytes':len(data),'publisher_sha1_verified':True,'sha256':hashlib.sha256(data).hexdigest()})
    license=fetch('https://raw.githubusercontent.com/TooTallNate/Java-WebSocket/v1.6.0/LICENSE');(DEST/'Java-WebSocket-LICENSE.txt').write_bytes(license)
    record={'date':'2026-11-16','artifacts':records,'not_yet_runtime_acceptance':True};(DEST/'manifest.json').write_text(json.dumps(record,indent=2),encoding='utf-8');print(json.dumps(record))
if __name__=='__main__':main()
