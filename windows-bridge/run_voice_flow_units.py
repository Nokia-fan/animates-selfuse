import sys,unittest,json,datetime
from pathlib import Path
sys.path.insert(0,'work')
names=['test_continuous_voice','test_speech_prefetch_tail','test_speech_buffer','test_bailian_speech']
suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in names)
result=unittest.TextTestRunner(verbosity=1).run(suite)
report={'passed':result.wasSuccessful(),'tests':result.testsRun,'modules':names,'failure_count':len(result.failures),'error_count':len(result.errors),'scope':'local unit/in-process provider protocol tests, no real upstream calls'}
p=Path('work/native_runtime')/('voice-flow-unit-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.json');p.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');Path('work/native_runtime/voice-flow-unit-path.txt').write_text(str(p),encoding='utf-8');print(json.dumps(report));sys.exit(0 if report['passed'] else 1)
