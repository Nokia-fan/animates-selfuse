"""Immutable candidate snapshot. Never labels compilation as device acceptance."""
import datetime,hashlib,json,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1]
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1048576),b''):h.update(chunk)
    return h.hexdigest()
def main():
    build=read(ROOT/'build/latest.json');assert build['version_code']==697411 and not build['debuggable'];out=Path(build['apk']).parent;archive=out/'v11-candidate-support.zip';assert not archive.exists()
    assert sha(Path(build['apk']))==build['sha256']
    for name,value in build['source_sha256'].items():assert sha(ROOT/name)==value
    mapping={'docs/'+name:PROJECT/name for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']}
    for path in (PROJECT/'apk-reverse').glob('*.md'):mapping['docs/apk-reverse/'+path.name]=path
    for prefix in ['src','assets','tools','tests','fixtures']:
        for path in (ROOT/prefix).rglob('*'):
            if path.is_file() and path.suffix in ['.java','.json','.py','.ps1','.wav']:mapping[prefix+'/'+path.relative_to(ROOT/prefix).as_posix()]=path
    prior=ROOT/'evidence/acceptance-20261115-181252';meta=read(ROOT/'build/validation-latest.json');current=Path(meta['output']);assert meta['source_release']['sha256']==build['sha256']
    for label,directory in [('prior-v10',prior),('candidate-v11',current)]:
        for path in directory.glob('*.json'):mapping['verification/'+label+'/'+path.name]=path
        for path in (directory/'attempts').glob('*.json'):mapping['verification/'+label+'/attempts/'+path.name]=path
    if (prior/'personal-policy.png').exists():mapping['verification/prior-v10/personal-policy.png']=prior/'personal-policy.png'
    mapping['verification/candidate-build.json']=out/'build.json';mapping['docs/work/android_mod/CONTINUE_20261115.md']=ROOT/'CONTINUE_20261115.md'
    for name in ['Use-AndroidToolchain.ps1','apktool.ps1','toolchain.json']:mapping['toolchain/'+name]=ROOT.parent/'android_toolchain'/name
    readme=out/'README.candidate.md';readme.write_text('''# v11候选，未部署/未完成设备回归

正式手机仍v9。v10独立QA曾通过迁移/许可/工具/任务/真实Activity链；实际自有模型返回空可靠资料后触发非空摘要校验失败。v11修复空检查保留旧摘要，已构建签名，设备回归因模拟器退出/ADB缺失未完成。请勿把本候选当已验收正式包或直接覆盖日常数据。

详情docs/apk-reverse/MOBILE_PERSONAL_CANDIDATE_20261115.md。根三文档、源码/测试/构建工具、合成资源及限定回执随附；不含密钥/真实配置/用户数据库/签名私钥/原始日志。构建依赖现有G盘原始四split、Android资源/patched catalog、private签名及JDK/SDK/Apktool，本源码ZIP不含完整Unity工程。自动任务和分享默认关；真实TTS/STT接口/真人听感尚未验。

先在独立QA中v9→v11迁移与verify_personal.py、verify_personal_live.py等通过，才可按finalize_acceptance.py及deliver_personal.py流程更新正式包。所有新增工具/缓存/临时G盘，原包/桌面/历史交付保留。内外SHA清单均排除自身。
''',encoding='utf-8');mapping['README.md']=readme
    secret=read(PROJECT/'work/bridge_config.json')['llm_api_key'].encode()
    for name,path in mapping.items():assert '/private/' not in name and path.suffix not in ['.db','.p12'];assert not secret or secret not in path.read_bytes()
    manifest={name:sha(path) for name,path in mapping.items()}
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as zipped:
        for name,path in mapping.items():zipped.write(path,name)
        zipped.writestr('SHA256SUMS.json',json.dumps(manifest,indent=2))
    with zipfile.ZipFile(archive) as zipped:
        assert zipped.testzip() is None and all(hashlib.sha256(zipped.read(name)).hexdigest()==value for name,value in manifest.items())
        assert all(zipped.read('docs/'+name)==(PROJECT/name).read_bytes() for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md'])
    receipt={'date':datetime.datetime.now().isoformat(),'apk_sha256':build['sha256'],'support':archive.name,'support_sha256':sha(archive),'root_docs_match_at_packaging':True,'private_data_excluded':True,'release_updated':False,'v11_device_regression_passed':False,'formal_version':697409}
    delivery=out/'candidate-delivery.json';delivery.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');(out/'SHA256SUMS.candidate.txt').write_text('\n'.join(f'{sha(path)}  {path.name}' for path in [Path(build['apk']),archive,out/'build.json',readme,delivery])+'\n',encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
