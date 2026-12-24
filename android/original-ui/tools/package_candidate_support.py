"""Versioned candidate source/docs bundle; excludes credentials and signing material."""
from pathlib import Path
import datetime,hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1]
def digest(data):return hashlib.sha256(data).hexdigest()
def main():
    build=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'));apk=Path(build['apk']);assert digest(apk.read_bytes())==build['sha256']
    for key in ['src_sha256','engine_sources_sha256']:
        for name,expected in build[key].items():assert digest((ROOT/name).read_bytes())==expected,'Source changed after build: '+name
    members={}
    def add(name,path):assert name not in members;members[name]=path.read_bytes()
    for folder in ['src','engine/src','stubs','tools','tests','resources','dependencies']:
        for path in (ROOT/folder).rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts and path.suffix not in ['.pyc','.p12'] and not path.name.startswith(('checkpoint_','implement_')):add('source/'+path.relative_to(ROOT).as_posix(),path)
    add('source/engine/origin.json',ROOT/'engine/origin.json')
    for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:add('docs/'+name,PROJECT/name)
    add('docs/CONTINUE_20261116.md',ROOT/'CONTINUE_20261116.md');add('docs/MOBILE_ORIGINAL_UI_RESTORE_20261116.md',PROJECT/'apk-reverse/MOBILE_ORIGINAL_UI_RESTORE_20261116.md')
    add('docs/USAGE_CANDIDATE.md',ROOT/'USAGE_CANDIDATE.md')
    add('docs/MOBILE_CORE_BLACKBOX_20261116.md',PROJECT/'apk-reverse/MOBILE_CORE_BLACKBOX_20261116.md')
    add('docs/MOBILE_SPEECH_FLOW_20261116.md',PROJECT/'apk-reverse/MOBILE_SPEECH_FLOW_20261116.md')
    add('docs/EXE_SPEECH_FLOW_EXPERIMENTS_20261116.md',PROJECT/'reverse/00-report/SPEECH_FLOW_EXPERIMENTS_20261116.md')
    add('validation/speech-reserve-unit-20261116/results.json',ROOT/'evidence/speech-reserve-unit-20261116/results.json')
    for name in ['build.json','native-payload.json','ui-assets.json']:
        path=apk.parent/name
        if path.exists():add('build/'+name,path)
    for row in json.loads((apk.parent/'ui-assets.json').read_text(encoding='utf-8')):add('source-assets/'+row['path'],Path(row['origin']))
    for prefix in ['incomplete-recovery-20261116-184626','diary-functional-20261116-184800','mobile-routes-20261116-185429','native-ui-20261116-190233','appearance-native-20261116-190528','appearance-ui-20261116-190609']:
        path=ROOT/'evidence'/prefix/'results.json';add('validation/'+prefix+'/results.json',path)
    for prefix in ['local-data-20261116-194042','orientation-20261116-194747','original-screen-20261116-194211','speech-import-20261116-194344','native-ui-20261116-194521','selector-native-20261116-195110','background-reply-20261116-200213','own-api-20261116-202404','streaming-native-20261116-200355','streaming-native-20261116-202113','streaming-native-20261116-202921','native-speech-20261116-203103','streaming-native-20261116-204406','streaming-native-20261116-204639','streaming-native-20261116-205243']:
        path=ROOT/'evidence'/prefix/'results.json';add('validation/'+prefix+'/results.json',path)
    for pattern in ['continuous-voice-*','streaming-native-*','native-speech-*']:
        path=sorted((ROOT/'evidence').glob(pattern+'/results.json'))[-1]
        name='validation/'+path.parent.name+'/results.json'
        if name not in members:add(name,path)
    add('validation/vad/results.txt',ROOT/'evidence/vad-20261116-2040/results.txt')
    for pattern in ['business-blackbox-*','voice-blackbox-*','role-blackbox-*','core-install-*','core-blackbox-suite-*','core-provider-speech-*','background-reply-*','continuous-voice-*']:
        path=sorted((ROOT/'evidence').glob(pattern+'/results.json'))[-1]
        name='validation/'+path.parent.name+'/results.json'
        if name not in members:add(name,path)
    for prefix in ['business-blackbox-20261116-211616','business-blackbox-20261116-212605','business-blackbox-20261116-213043','native-ui-20261116-211136','voice-blackbox-20261116-220252','role-blackbox-20261116-215412','core-install-20261116-220802','voice-blackbox-20261116-221301','business-blackbox-20261116-214406','voice-blackbox-20261116-214928']:
        path=ROOT/'evidence'/prefix/'results.json';add('validation/'+prefix+'/results.json',path)
    for path in (ROOT/'evidence').glob('*/results.json'):
        row=json.loads(path.read_text(encoding='utf-8'))
        if row.get('source_sha256',row.get('source_apk_sha256'))==build['sha256']:
            name='validation/'+path.parent.name+'/results.json'
            if name not in members:add(name,path)
    text=f'''# 原界面自用候选 {build['version_code']} 配套源码与文档

候选APK：{apk.name}
SHA-256：{build['sha256']}
构建记录：build/build.json。正式版本仍为v9；本包不是全功能验收声明。

按 validation 中每份记录的 source_sha256 判断验证覆盖版本，历史通过不自动覆盖最新候选。当前限制和下一步见 docs/HANDOFF.md 顶部。

源码使用原APK的Compose/SDK二进制、原Android资源和已恢复本机引擎。需现有G盘工作区、protected v11基线APK、原解包资源、JDK/Android SDK/apktool/smali以及本机签名材料，不能只凭此ZIP脱离原APK独立从零构建。运行 source/tools/build_offline_probe.py --native；具体工作区输入路径见脚本和build/native-payload.json。所有新增依赖/缓存/临时目录使用G盘。

dependencies包含自用语音Java依赖及许可；原组件许可证仍在APK原设置页。engine/origin.json仅为复制时来源，当前源码以build中的逐文件哈希为准。source-assets为选择页静态图及目录，不是恢复的介绍视频。没有API凭据、Keystore、签名密钥或真实个人资料；运行配置仅由本机私有配置导入Android Keystore。
'''
    members['README.md']=text.encode();keys=[]
    def secrets(value):
        if isinstance(value,dict):
            for k,v in value.items():
                if k.lower() in ['key','api_key','apikey'] and isinstance(v,str) and len(v)>12:keys.append(v.encode())
                elif isinstance(v,(dict,list)):secrets(v)
        elif isinstance(value,list):
            for v in value:secrets(v)
    for path in [PROJECT/'work/bridge_config.json',PROJECT/'work/android_mod/private/aliyun-speech-20261116.json']:
        if path.exists():secrets(json.loads(path.read_text(encoding='utf-8-sig')))
    for name,data in members.items():assert '/private/' not in name and all(k not in data for k in keys),'Private material in bundle'
    hashes={name:digest(data) for name,data in members.items()};members['SHA256.json']=json.dumps(hashes,indent=2).encode()
    out=ROOT/'outputs'/('support-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));out.mkdir();target=out/('Animates-original-ui-'+str(build['version_code'])+'-candidate-support.zip')
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
        for name,data in members.items():z.writestr(name,data)
    with zipfile.ZipFile(target) as z:
        for name,expected in hashes.items():assert digest(z.read(name))==expected
        for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:assert z.read('docs/'+name)==(PROJECT/name).read_bytes()
    receipt={'zip':str(target),'sha256':digest(target.read_bytes()),'bytes':target.stat().st_size,'members':len(members),'source_apk_sha256':build['sha256'],'candidate_only':True,'checksum_excludes_itself':True};(out/'package.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt))
if __name__=='__main__':main()
