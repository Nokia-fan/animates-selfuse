"""Package static memory/diary/context findings; no API or private-data access."""
from pathlib import Path
import datetime,hashlib,json,re,shutil,zipfile,sys
ROOT=Path(__file__).resolve().parents[1];PROJECT=ROOT.parents[1];BASE=PROJECT/'apk-reverse/03-java-source'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def main():
    evidence=ROOT/'evidence/memory-diary-context-20261115';evidence.mkdir(exist_ok=False)
    names=['bq/e1.java','bq/g1.java','bq/a0.java','bq/b0.java','bq/d0.java','bq/w.java','bq/f0.java','bq/h0.java','lr/l.java','mr/l1.java','sr/o.java','sr/n.java','sr/w.java','sr/e.java','gq/a.java','gq/d.java','gq/g.java','gq/j.java','gq/m.java','dq/k.java','gx/t.java','zp/j.java','zp/n.java','kr/z0.java','inc/animation/datasource/database/AppDatabase_Impl.java','vp/a.java']
    sources=[BASE/'with-res/sources'/n for n in names]+[BASE/'smali/classes'/n for n in ['sr/w.smali','mr/t0.smali','ap/g.smali','jb/e.smali']]
    sources += [ROOT/'src/local/animates/selfuse'/n for n in ['SelfUseActivity.java','ApiClient.java','ClientConfig.java']]
    latest=json.loads((ROOT/'build/latest.json').read_text(encoding='utf-8'));assert all(sha(ROOT/n)==h for n,h in latest['source_sha256'].items());assert sha(Path(latest['apk']))==latest['sha256']
    fields={n:re.findall(r'\.l\("([^"]+)", (?:true|false)\)',(BASE/'with-res/sources'/n).read_text(encoding='utf-8')) for n in ['bq/e1.java','bq/b0.java','bq/h0.java','gq/a.java','gq/d.java','gq/g.java','gq/j.java','gq/m.java','zp/j.java','zp/n.java']}
    receipt={'date':datetime.datetime.now().isoformat(),'kind':'static source and smali review, no new runtime test','source_sha256':{str(p.relative_to(PROJECT)):sha(p) for p in sources},'dto_serialized_fields':fields,'observations':{'memory_ui_scope':'OnboardingCard facts/summary -> tagged-fact display -> editable confirmation; not proven general long-term memory management','outgoing_confirmation':'onboarding.bio_confirm: stepId, edited, facts','timer_ms':15000,'timer_purpose':'dismiss UI card, not extraction cadence','diary_routes':[{'method':'GET','path':'/api/relay/{character}/diary/v2','query':['before','limit']},{'method':'GET','path':'/api/relay/{character}/diary/summary','query':['tz']},{'method':'POST','path':'/api/relay/{character}/diary/read','body_fields':['ids']}],'original_diary_body_edit':'not established','original_model_context':'remote session contract, current input only in inspected send-text data','room_business_tables_in_inspected_schema':['telegram_bots'],'selfuse_defaults':{'context_turns':6,'context_text_bytes':24000,'saved_messages_per_character':60,'saved_complete_turns':30},'unknowns':['server extraction triggers/prompts/storage/retrieval','diary generation timing/threshold/model','model history budget/compaction/memory injection','cross-session retention and reconnect guarantees']},'no_private_data_or_credentials_read':True,'no_requests_or_permissions_changed':True,'existing_product_hashes_unchanged':True,'apk_sha256':latest['sha256']}
    review=evidence/'review.json';review.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
    out=PROJECT/'outputs/20261115/mobile-memory-context'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S');out.mkdir(parents=True)
    files={}
    for name in ['AGENTS.md','HANDOFF.md','CHANGELOG.md']:
        p=PROJECT/name;files['docs/'+name]=p
        for d in [ROOT/'docs',PROJECT/'work/mod_workspace/docs']:d.mkdir(exist_ok=True);shutil.copy2(p,d/name)
    for name in ['MOBILE_MEMORY_DIARY_CONTEXT_20261115.md','MOBILE_DESKTOP_PORTABILITY_20261115.md','MOBILE_SELF_USE_SPEC_20261114.md','ANDROID_SELF_USE_PHASE1_20261115.md','MOBILE_TOOLCHAIN_READINESS_20261115.md','STATUS.md','README.md']:
        p=PROJECT/'apk-reverse'/name;files['docs/apk-reverse/'+name]=p
        for d in [ROOT/'docs/apk-reverse',PROJECT/'work/mod_workspace/docs/android']:d.mkdir(parents=True,exist_ok=True);shutil.copy2(p,d/name)
        if name not in ['STATUS.md','README.md']:shutil.copy2(p,PROJECT/'work/mod_workspace/docs'/name)
    files['verification/review.json']=review;files['tools/document_memory_context_review.py']=Path(__file__).resolve()
    readme=out/'README.md';readme.write_text('# 原手机版记忆、日记与上下文调查\n\n2026-11-15，静态Java/smali/DTO/Room schema复核，无新APK、账户请求或运行验收。\n\n先读docs/apk-reverse/MOBILE_MEMORY_DIARY_CONTEXT_20261115.md。记忆编辑明确来自引导事实卡；日记确认查询与已读，生成/上下文/长期记忆算法在服务端仍未知。\n\n含根三文档与必要手机报告、安全源哈希，不含配置、密钥、用户正文、数据库或原始日志。包内SHA256SUMS.json排除自身；旧APK和先前交接包不变。\n',encoding='utf-8');files['README.md']=readme
    hashes={n:sha(p) for n,p in files.items()};archive=out/'Animates-mobile-memory-context-docs.zip'
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,p in files.items():z.write(p,n)
        z.writestr('SHA256SUMS.json',json.dumps(hashes,ensure_ascii=False,indent=2))
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for n,h in hashes.items():assert hashlib.sha256(z.read(n)).hexdigest()==h
        assert all(z.read('docs/'+n)==(PROJECT/n).read_bytes() for n in ['AGENTS.md','HANDOFF.md','CHANGELOG.md'])
    delivery={'date':datetime.datetime.now().isoformat(),'kind':'documentation only','archive':archive.name,'sha256':sha(archive),'bytes':archive.stat().st_size,'root_docs_match':True,'original_release_unchanged':True,'source_files_reviewed':len(sources)}
    meta=out/'delivery.json';meta.write_text(json.dumps(delivery,ensure_ascii=False,indent=2),encoding='utf-8');(out/'SHA256SUMS.txt').write_text('\n'.join(f'{sha(p)}  {p.name}' for p in [archive,readme,meta])+'\n',encoding='utf-8')
    print(json.dumps({'output':str(out),'source_files':len(sources),'checks_passed':True,'sha256':delivery['sha256']}))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
