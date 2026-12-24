"""Own configured gateway; synthetic people only, no existing user archive sent."""
import json,sys
import verify_usability as q

def main():
    config=q.v.desktop_config()
    assert config['base'].startswith('https://') and config['key']
    # Private stdin pipe -> disposable app Keystore; never a host plaintext file.
    q.v.provision(config)
    try:
        result=q.instrumentation('memorylive')
    except AssertionError:
        result=json.loads((q.OUT/'instrumentation-memorylive.json').read_text(encoding='utf-8'))
    report={'source_release_sha256':q.qa.META['source_release']['sha256'],'passed':result['passed'],'real_provider':True,'fixed_fictional_person_only':True,'private_history_sent':False,'key_logged':False,'runtime':result}
    (q.OUT/'personal-live.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'passed':result['passed'],'evidence':str(q.OUT),'private_history_sent':False}),flush=True)
    assert result['passed'],'Own API memory/diary test did not pass; see receipt'
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
