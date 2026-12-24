"""Companion documentation beside the unchanged signed official installer."""
import datetime
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT=Path(__file__).resolve().parent.parent


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    audit=Path((ROOT/'work/native_runtime/windows-release-audit-path.txt').read_text(encoding='utf-8'))
    download=json.loads((audit/'download.json').read_text(encoding='utf-8'))
    result=json.loads((audit/'audit.json').read_text(encoding='utf-8'))
    state=json.loads((audit/'state.json').read_text(encoding='utf-8'))
    installer=Path(download['destination'])
    assert download['complete'] and result['zip_crc_all_members_passed'] and result['embedded_package_matches_feed']
    assert sha(installer)==download['sha256']==result['installer_sha256']
    unchanged=all(sha(ROOT/rel)==digest for rel,digest in state['protected_files'].items())
    if not unchanged:raise RuntimeError('Protected working-copy file changed; do not claim unchanged')
    docs=['AGENTS.md','HANDOFF.md','CHANGELOG.md',*[f'reverse/00-report/{name}' for name in (
        'WINDOWS_LATEST_RESOURCE_AUDIT_20261115.md','OFFICIAL_RESOURCE_PIPELINE_20261115.md',
        'WARDROBE_IMPLEMENTATION_20261115.md','OUTFIT_AUDIT_20261115.md')]]
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    stage=audit/('companion-docs-'+stamp);stage.mkdir(exist_ok=False)
    for rel in docs:
        source=ROOT/rel;copy=ROOT/'work/mod_workspace/docs'/rel;copy.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,copy)
        target=stage/'docs'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
        assert source.read_bytes()==copy.read_bytes()==target.read_bytes()
    verification=stage/'verification';verification.mkdir()
    for name in ['download.json','audit.json','signature.json','releases.win.json','baseline-feed-comparison.json']:
        shutil.copy2(audit/name,verification/name)
    (verification/'protected-files-sha256.json').write_text(json.dumps(state['protected_files'],ensure_ascii=False,indent=2),encoding='utf-8')
    (stage/'README.md').write_text('''# 官方Windows包配套核查文档

日期：2026-11-15（Asia/Ulaanbaatar）。相邻Animates-official.exe为官方原样下载、未执行的安装包，Animation Inc签名Valid，当前公开win通道1.1.2。它不是已经改造的自用版；本轮只独立解包比对，不需要运行安装来查看结果。

结论：整个安装包与项目原始Animates.exe的SHA-256相同，内嵌完整nupkg与官方发布清单SHA一致，全部ZIP成员CRC通过。catalog没有新的目录，Nixie第二套仍无可加载服装对象，本次不能补齐。现用改造版25个受保护文件哈希未变。

主报告docs/reverse/00-report/WINDOWS_LATEST_RESOURCE_AUDIT_20261115.md；规则、现状和变更见docs/AGENTS.md、HANDOFF.md、CHANGELOG.md。verification为公开发布/签名/资源目录与安全比对元数据，无密钥、用户会话正文、业务配置或数据库。未收录HANDOFF全部历史链接报告，可在原G:/animates项目查阅。

官方文件SHA-256见download.json及相邻.exe.sha256.txt。manifest.sha256.json校验本ZIP内文件且排除自身；ZIP SHA-256另附。文档源/副本/包内逐字节验证，原EXE与历史自用发布包未修改。
''',encoding='utf-8')
    manifest={p.relative_to(stage).as_posix():sha(p) for p in sorted(stage.rglob('*')) if p.is_file()}
    (stage/'manifest.sha256.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    archive=installer.parent/('Animates-official-1.1.2-audit-docs-'+stamp+'.zip')
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(stage.rglob('*')):
            if p.is_file():z.write(p,p.relative_to(stage).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for rel in docs:assert z.read('docs/'+rel)==(ROOT/rel).read_bytes()==(ROOT/'work/mod_workspace/docs'/rel).read_bytes()
        for rel,digest in manifest.items():assert hashlib.sha256(z.read(rel)).hexdigest()==digest
    archive.with_suffix('.zip.sha256.txt').write_text(sha(archive)+'  '+archive.name+'\n',encoding='utf-8')
    receipt={'archive':str(archive),'sha256':sha(archive),'docs_equal':True,'manifest_excludes_self':True,
             'zip_crc_and_hashes_verified':True,'protected_files_unchanged':unchanged,
             'protected_file_count':len(state['protected_files']),'official_installer_unchanged':sha(installer)==download['sha256']}
    (audit/'delivery.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(receipt,ensure_ascii=False))


if __name__=='__main__':main()
