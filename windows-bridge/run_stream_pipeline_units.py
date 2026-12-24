import datetime,json,sys,unittest
from pathlib import Path
W=Path(__file__).resolve().parent;sys.path.insert(0,str(W))
names=['test_stream_pipeline','test_continuous_voice','test_speech_prefetch_tail','test_speech_buffer','test_bailian_speech']
suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in names)
r=unittest.TextTestRunner(verbosity=0).run(suite)
report={'passed':r.wasSuccessful(),'tests':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'modules':names,'scope':'local isolated/protocol tests; no real API calls'}
p=W/'native_runtime'/('stream-unit-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.json');p.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
(W/'native_runtime/stream-unit-path.txt').write_text(str(p),encoding='utf-8');print(json.dumps(report));sys.exit(0 if report['passed'] else 1)
