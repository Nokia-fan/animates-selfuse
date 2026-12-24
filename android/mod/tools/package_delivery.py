"""Bundle current docs/new sources and safe receipts, never credentials or baselines."""
from pathlib import Path
import datetime,hashlib,json,shutil,zipfile,sys
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    latest=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'));apk=Path(latest['apk']);out=apk.parent
    if latest['debuggable'] or sha(apk)!=latest['sha256']:raise RuntimeError('Release artifact mismatch')
    failure_notes={'initial_debug_install':'Incremental install rejected; automatic streamed fallback succeeded. Later installs use --no-incremental.','initial_history_test':'Nonexistent history file was misparsed as XML. Test harness fixed; five synthetic checks passed.','first_gateway_attempt':{'http_status':503,'reply_completed':False,'test_wait_timed_out':True},'release_automation_first_attempt':'Concurrent UI dumps caused already registered accessibility error. Retried sequentially using unique dump filenames.','release_network_first_attempt':'HTTP failure observed; exact status not retained. Not classified as a successful reply.','release_final_network':'Separate release-api-20261115-112548/results.json passed.','build_script_fixes':['GBK stdout encoding failure','apksigner EOF when same one-line password file read twice; now reuse keystore password by default'],'sdk_cli23':'Bootstrap download left G-drive android_user/bin/android-cli.part; version probe unknown is not accepted as success.'}
    (ROOT/'evidence/failure-notes.json').write_text(json.dumps(failure_notes,ensure_ascii=False,indent=2),encoding='utf-8')
    reports=['ANDROID_SELF_USE_PHASE1_20261115.md','MOBILE_TOOLCHAIN_READINESS_20261115.md','MOBILE_SELF_USE_SPEC_20261114.md','LDPLAYER14_RUNTIME_VALIDATION_20261115.md','STATUS.md','README.md']
    docs=ROOT/'docs';docs.mkdir(exist_ok=True)
    mapping={}
    for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:
        src=PROJECT/name;dst=docs/name;shutil.copy2(src,dst);shutil.copy2(src,PROJECT/'work/mod_workspace/docs'/name);mapping['docs/'+name]=src
    for name in reports:
        src=PROJECT/'apk-reverse'/name;dst=docs/'apk-reverse'/name;dst.parent.mkdir(exist_ok=True);shutil.copy2(src,dst);mapping['docs/apk-reverse/'+name]=src
        shared=PROJECT/'work/mod_workspace/docs';(shared/'android').mkdir(exist_ok=True);shutil.copy2(src,shared/'android'/name)
        if name not in ['README.md','STATUS.md']:shutil.copy2(src,shared/name)
    readme='''# Animates Android 自用预览 · 2026-11-15

第一阶段可运行预览，与原版并存。已取消本地入口的厂商登录/充值门槛，Yuki/Nixie实际渲染、自有API文字流式收发及冷重启恢复已测。语音/麦克风/口型音频、小窗、屏幕/视觉、通知和完整原界面尚未接好；其他六角色未验收。

## 使用

雷电里打开“Animates 自用预览”。当前模拟器已本机加密保存自有API；APK中没有真实Key，新装设备请在“API设置”填写地址/模型/Key，选择对应思考协议后保存。发送消息才请求；停止会取消未完成回复。可按角色保存/清空本机对话。现有对话均为本轮合成测试输入。

Android11+、ARM64环境；本轮仅实测雷电14/Android14+Houdini，真机未验。更新用同一自用签名，保留应用数据；清除数据/卸载会删除配置/历史。当前API出现过503及另一次HTTP失败，最终真实收发成功；失败正常显示，不跳厂商登录/充值页。

## 构建和资料

先点源 G:\\animates\\work\\android_toolchain\\Use-AndroidToolchain.ps1，再运行 G盘已有Python work/bridge_env/Scripts/python.exe work/android_mod/tools/build.py --release。工具/SDK/下载/缓存/TEMP都在G盘。直接编译工具已通过；CLI23管理器首次引导未完成，不依赖它构建。原四split基线需另保留，签名私钥只在本机private目录，不随此包交付。

本ZIP含根三文档、当前专题、新增源码/构建验证脚本和安全检查回执；不含Key、配置、签名私钥、用户数据库或原始日志。历史Windows报告引用请到项目原目录查看。详细状态以docs/apk-reverse/ANDROID_SELF_USE_PHASE1_20261115.md为准。
'''
    (out/'README.md').write_text(readme,encoding='utf-8')
    safe_results=['runtime-20261115-111218/results.json','runtime-20261115-111545/results.json','characters-20261115-111704/results.json','release-20261115-112420/results.json','release-api-20261115-112548/results.json','toolchain-20261115-112616/results.json','failure-notes.json']
    for p in sorted((ROOT/'src').rglob('*.java')):mapping['src/'+p.relative_to(ROOT/'src').as_posix()]=p
    for p in sorted((ROOT/'tools').glob('*.py')):mapping['tools/'+p.name]=p
    for name in ['Use-AndroidToolchain.ps1','apktool.ps1','toolchain.json']:mapping['toolchain/'+name]=ROOT.parent/'android_toolchain'/name
    for name in safe_results:mapping['verification/'+name]=ROOT/'evidence'/name
    mapping['verification/build.json']=out/'build.json';mapping['README.md']=out/'README.md'
    config=json.loads((PROJECT/'work/bridge_config.json').read_text(encoding='utf-8-sig'));secret=config['llm_api_key'].encode()
    for arc,p in mapping.items():
        if secret and secret in p.read_bytes():raise RuntimeError('Secret found in public support content')
        if 'private/' in arc or p.suffix in ['.p12','.key']:raise RuntimeError('Private content in bundle')
    manifest={name:sha(p) for name,p in mapping.items()}
    support=out/'Animates-android-selfuse-phase1-support.zip'
    if support.exists():raise RuntimeError('Refusing to overwrite a historical support package')
    with zipfile.ZipFile(support,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,p in mapping.items():z.write(p,name)
        z.writestr('SHA256SUMS.json',json.dumps(manifest,ensure_ascii=False,indent=2))
    with zipfile.ZipFile(support) as z:
        assert z.testzip() is None
        for name,digest in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==digest
        for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:assert z.read('docs/'+name)==(PROJECT/name).read_bytes()
    delivery={'date':datetime.datetime.now().isoformat(),'apk':{'name':apk.name,'bytes':apk.stat().st_size,'sha256':sha(apk),'debuggable':False},'support':{'name':support.name,'bytes':support.stat().st_size,'sha256':sha(support)},'readme_sha256':sha(out/'README.md'),'support_files':len(mapping),'root_document_source_match':True,'secrets_excluded':True,'source_environment':'G drive only','limitations':['mobile speech/STT/TTS/audio mouth animation not integrated','PiP/screen/notifications incomplete','only Yuki/Nixie runtime checked','original complete Compose UI not restored','gateway intermittent HTTP failures','SDK CLI23 first bootstrap incomplete']}
    (out/'delivery.json').write_text(json.dumps(delivery,ensure_ascii=False,indent=2),encoding='utf-8')
    checks=[f'{sha(p)}  {p.name}' for p in [apk,support,out/'README.md',out/'build.json',out/'delivery.json']]
    (out/'SHA256SUMS.txt').write_text('\n'.join(checks)+'\n',encoding='utf-8')
    print(json.dumps({'output':str(out),'support_sha256':delivery['support']['sha256'],'files':len(mapping),'docs_match':True}))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
