"""One own-gateway request, only the saved fixed synthetic RGB fixture and no history."""
import json,sys
import verify_usability as u
def main():
    assert (u.OUT/'screen-frames.json').exists()
    u.v.provision(u.v.desktop_config())
    try:result=u.instrumentation('realvision');supported=True
    except AssertionError:result=json.loads((u.OUT/'instrumentation-realvision.json').read_text(encoding='utf-8'));supported=False
    report={'source_release_sha256':u.qa.META['source_release']['sha256'],'own_configured_model_understands_fixture':supported,'real_provider_used':True,'synthetic_image_only':True,'private_history_sent':False,'runtime':result};(u.OUT/'real-vision.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'fixture_understood':supported,'evidence':str(u.OUT)},ensure_ascii=False))
if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8',errors='replace');main()
