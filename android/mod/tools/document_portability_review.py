"""Static/documentation review receipt; never executes the app or reads credentials."""
from pathlib import Path
import datetime,hashlib,json,shutil,zipfile,xml.etree.ElementTree as ET,sys
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1]
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def main():
    evidence=ROOT/'evidence/desktop-mobile-review-20261115';evidence.mkdir(exist_ok=False)
    features=json.loads((PROJECT/'work/client_features.json').read_text(encoding='utf-8-sig'))
    latest=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'))
    source_unchanged=all(sha(ROOT/name)==digest for name,digest in latest['source_sha256'].items())
    apk_unchanged=sha(Path(latest['apk']))==latest['sha256'];assert source_unchanged and apk_unchanged
    desktop_reports=['COMPLETENESS_REVIEW_20261112.md','MEMORY_DIARY_RUNTIME_REVIEW_20261115.md','MEMORY_DIARY_VISION_POLICY_20261114.md','FOLLOWUP_DEBUG_20261114.md','WARDROBE_IMPLEMENTATION_20261115.md']
    mobile_reports=['MOBILE_DESKTOP_PORTABILITY_20261115.md','MOBILE_SELF_USE_SPEC_20261114.md','ANDROID_SELF_USE_PHASE1_20261115.md','MOBILE_TOOLCHAIN_READINESS_20261115.md','LDPLAYER14_RUNTIME_VALIDATION_20261115.md','STATUS.md','README.md']
    source_files=[PROJECT/'HANDOFF.md',PROJECT/'CHANGELOG.md',PROJECT/'work/client_features.json',ROOT/'build/universal/AndroidManifest.xml',*sorted((ROOT/'src').rglob('*.java'))]
    source_files += [PROJECT/'reverse/00-report'/name for name in desktop_reports]
    source_files += [PROJECT/'work'/name for name in ['model_protocol.py','context_budget.py','speech_buffer.py','followup.py','local_reflection.py','conversation_archive.py']]
    original=PROJECT/'apk-reverse/03-java-source/with-res/sources'
    source_files += [original/name for name in ['inc/animation/sdk/internal/unity/NativeBridge.java','inc/animation/foundation/audioengine/internal/AudioEngineNative.java','qu/a.java','fv/d.java','fv/e.java','inc/animation/foundation/mediaprojection/ScreenCaptureService.java','inc/animation/features/conversation/runtime/android/ConversationService.java']]
    manifest=ET.parse(ROOT/'build/universal/AndroidManifest.xml').getroot();ns='{http://schemas.android.com/apk/res/android}';app=manifest.find('application')
    facts={'observation_kind':'static source inspection, not new runtime acceptance','history_limit_messages':60,'history_limit_normal_complete_turns':30,'current_api_parser':'choices.delta/message.content only; no tool_calls declared/assembled','current_system_prompt':'generic hard-coded self-use companion; no per-character editor yet','declared_permissions':[x.get(ns+'name') for x in manifest.findall('uses-permission')],'registered_services':len(app.findall('service')),'activity_pip_declared':any(x.get(ns+'supportsPictureInPicture')=='true' for x in app.findall('activity')),'hair_color_scope':'No public hair-color setter in inspected NativeBridge/fv.d/e; deeper IL2CPP/native availability not established'}
    prior=['characters-20261115-111704/results.json','release-20261115-112420/results.json','release-api-20261115-112548/results.json']
    report={'date':datetime.datetime.now().isoformat(),'scope':'documentation and static investigation only','product_source_and_apk_unchanged':True,'apk_sha256':latest['sha256'],'desktop_feature_count':len(features['features']),'desktop_features_recorded':[{'title':f['title'],'status':f['status']} for f in features['features']],'static_mobile_findings':facts,'source_sha256':{str(p.relative_to(PROJECT)):sha(p) for p in source_files},'prior_runtime_receipts_sha256':{n:sha(ROOT/'evidence'/n) for n in prior},'official_sources':['https://developer.android.com/media/grow/media-projection','https://developer.android.com/develop/background-work/services/fgs/service-types','https://developer.android.com/develop/ui/compose/notifications/notification-permission','https://developer.android.com/develop/background-work/background-tasks/persistent/getting-started/define-work'],'no_model_calls_or_permissions_changed':True,'no_new_downloads_or_runtime_tests':True}
    receipt=evidence/'review.json';receipt.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    out=PROJECT/'outputs/20261115/android-desktop-review'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S');out.mkdir(parents=True)
    files={}
    for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:
        p=PROJECT/name;files['docs/'+name]=p
        for d in [ROOT/'docs',PROJECT/'work/mod_workspace/docs']:d.mkdir(exist_ok=True);shutil.copy2(p,d/name)
    for name in mobile_reports:
        p=PROJECT/'apk-reverse'/name;files['docs/apk-reverse/'+name]=p
        for d in [ROOT/'docs/apk-reverse',PROJECT/'work/mod_workspace/docs/android']:d.mkdir(parents=True,exist_ok=True);shutil.copy2(p,d/name)
        if name not in ['STATUS.md','README.md']:shutil.copy2(p,PROJECT/'work/mod_workspace/docs'/name)
    for name in desktop_reports:files['docs/reverse/00-report/'+name]=PROJECT/'reverse/00-report'/name
    files['verification/review.json']=receipt
    files['docs/work/client_features.json']=PROJECT/'work/client_features.json'
    files['tools/document_portability_review.py']=Path(__file__).resolve()
    readme=out/'README.md';readme.write_text('# EXE与手机版能力对照文档\n\n2026-11-15。只读复核与规划，无新APK或新完成功能。当前手机仍为第一阶段两角色/自有文字API预览。\n\n先读docs/apk-reverse/MOBILE_DESKTOP_PORTABILITY_20261115.md。docs含根三文档、手机规格与必要桌面依据；verification仅含安全哈希和静态观察，不含配置、密钥、数据库、用户正文或原始日志。\n\n不覆盖既有11-15第一阶段程序/文档ZIP；本包为后续调查配套资料。\n',encoding='utf-8');files['README.md']=readme
    hashes={n:sha(p) for n,p in files.items()};archive=out/'Animates-mobile-desktop-review-docs.zip'
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,p in files.items():z.write(p,name)
        z.writestr('SHA256SUMS.json',json.dumps(hashes,ensure_ascii=False,indent=2))
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for name,digest in hashes.items():assert hashlib.sha256(z.read(name)).hexdigest()==digest
        for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:assert z.read('docs/'+name)==(PROJECT/name).read_bytes()
    delivery={'date':datetime.datetime.now().isoformat(),'kind':'docs only','archive':archive.name,'sha256':sha(archive),'bytes':archive.stat().st_size,'root_docs_match':True,'product_unchanged':source_unchanged and apk_unchanged,'contents':len(files)}
    (out/'delivery.json').write_text(json.dumps(delivery,ensure_ascii=False,indent=2),encoding='utf-8');(out/'SHA256SUMS.txt').write_text('\n'.join(f'{sha(p)}  {p.name}' for p in [archive,readme,out/'delivery.json'])+'\n',encoding='utf-8')
    print(json.dumps({'output':str(out),'sha256':delivery['sha256'],'checks_passed':True,'features_reviewed':len(features['features'])}))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
